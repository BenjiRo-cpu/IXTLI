"""Persistent offline workflow; simulated proposals require external validation."""
import hashlib
import json
import math
from time import time, monotonic

from . import adapters, evidence, inference, storage, workflow_contract as contract


def enqueue(db, ident, job):
    plan = contract.plan_for(job['asset'])
    digest = contract.plan_digest(job['asset'], job['scenario'], plan)
    request_digest = hashlib.sha256(contract.canonical({
        key: job[key] for key in ('authorization_id', 'asset', 'operation', 'mode', 'scenario', 'config_hash')
    } | {'plan_digest': digest}).encode()).hexdigest()
    # Opaque protocol token only: never retain caller-supplied text in the ledger.
    idempotency = hashlib.sha256(job['idempotency_key'].encode()).hexdigest()
    prior = db.execute('SELECT job_id,request_digest FROM workflow_runs WHERE idempotency_key=?', (idempotency,)).fetchone()
    if prior:
        if prior['request_digest'] != request_digest:
            raise ValueError('Idempotencia incompatible con la solicitud')
        state = db.execute('SELECT state FROM jobs WHERE id=?', (prior['job_id'],)).fetchone()[0]
        return {'id': prior['job_id'], 'state': state, 'replayed': True}
    now = time()
    db.execute('''INSERT INTO jobs(id,authorization_id,asset,operation,mode,config_hash,state,created_at,scenario)
        VALUES(?,?,?,?,?,?,'QUEUED',?,?)''', (ident, job['authorization_id'], job['asset'], job['operation'], job['mode'], job['config_hash'], now, job['scenario']))
    db.execute('''INSERT INTO workflow_runs(job_id,idempotency_key,request_digest,plan,plan_digest,version,phase,created_at,deadline,last_seen_at)
        VALUES(?,?,?,?,?,?,'OBSERVE',?,?,?)''', (ident, idempotency, request_digest, contract.canonical(plan), digest, contract.VERSION, now, now + contract.LIMITS.seconds, now))
    db.executemany("INSERT INTO workflow_steps(run_id,ordinal,operation,state) VALUES(?,?,?,'PLANNED')",
        [(ident, index, operation) for index, operation in enumerate(plan)])
    storage.event(db, ident, 'QUEUED', 'Revisión guiada sintética preparada')
    return {'id': ident, 'state': 'QUEUED', 'replayed': False}


def phase(db, ident, value):
    if value not in ('OBSERVE', 'PLAN', 'VALIDATE', 'EXECUTE', 'EVALUATE', 'FINALIZE'):
        raise ValueError('Transición fuera del contrato')
    db.execute('UPDATE workflow_runs SET phase=? WHERE job_id=?', (value, ident))
    storage.event(db, ident, 'WORKFLOW_' + value, 'Transición de revisión guiada sintética')


def finish(db, ident, state, reason):
    db.execute('UPDATE jobs SET state=?,lease_until=NULL WHERE id=?', (state, ident))
    db.execute('UPDATE workflow_runs SET phase=?,reason=? WHERE job_id=?', (state, reason, ident))
    db.execute("UPDATE workflow_steps SET state=? WHERE run_id=? AND state IN ('PLANNED','RUNNING')", (state, ident))
    storage.event(db, ident, 'DENIED' if state == 'BLOCKED' else 'FAILED',
        'La revisión guiada no pudo continuar dentro de sus permisos, contrato o límites')


def guard(db, ident, attempt, monotonic_deadline):
    """Call only inside BEGIN IMMEDIATE; the current fencing token owns writes."""
    from .policy import denial
    now = time()
    job = db.execute('SELECT * FROM jobs WHERE id=?', (ident,)).fetchone()
    if (not job or job['state'] != 'RUNNING' or job['attempts'] != attempt
            or job['lease_until'] is None or job['lease_until'] <= now):
        return None
    if denial(job, storage.authorization(db, job['authorization_id'])):
        finish(db, ident, 'BLOCKED', 'PERMISSION')
        return None
    run = db.execute('SELECT * FROM workflow_runs WHERE job_id=?', (ident,)).fetchone()
    try:
        if not run or run['version'] != contract.VERSION or run['phase'] not in ('OBSERVE','PLAN','VALIDATE','EXECUTE','EVALUATE') or run['reason'] is not None:
            raise ValueError('Contrato ausente')
        plan = json.loads(run['plan'])
        contract.validate_plan(job['asset'], job['scenario'], plan, run['plan_digest'])
        steps = db.execute('SELECT * FROM workflow_steps WHERE run_id=? ORDER BY ordinal', (ident,)).fetchall()
        if ([(r['ordinal'], r['operation']) for r in steps] != list(enumerate(plan))
                or any(r['state'] not in ('PLANNED', 'RUNNING', 'COMPLETED') for r in steps)):
            raise ValueError('Pasos incompatibles')
        if (not all(type(run[f]) in (int, float) and math.isfinite(run[f]) for f in ('created_at','deadline','last_seen_at'))
                or run['created_at'] != job['created_at'] or run['deadline'] > run['created_at'] + contract.LIMITS.seconds
                or run['last_seen_at'] < run['created_at']):
            raise ValueError('Reloj fuera del contrato')
    except (ValueError, TypeError, KeyError, OverflowError):
        finish(db, ident, 'FAILED', 'CONTRACT')
        return None
    if now < run['last_seen_at'] or now >= run['deadline'] or monotonic() >= monotonic_deadline:
        finish(db, ident, 'FAILED', 'TIME_LIMIT_OR_CLOCK')
        return None
    db.execute('UPDATE workflow_runs SET last_seen_at=? WHERE job_id=?', (now, ident))
    db.execute('UPDATE jobs SET lease_until=? WHERE id=?', (now+30, ident))
    db.execute("INSERT INTO heartbeats VALUES('worker',?) ON CONFLICT(name) DO UPDATE SET updated_at=excluded.updated_at", (now,))
    return dict(job), dict(run), plan


def inference_context(db, job, ordinal):
    """Revalidate evidence before projecting only ordinal, operation and status."""
    observations = []
    rows = db.execute('SELECT * FROM workflow_steps WHERE run_id=? AND ordinal<=? ORDER BY ordinal',
        (job['id'], ordinal)).fetchall()
    if len(rows) != ordinal + 1:
        raise ValueError('EVIDENCE_CONTRACT')
    for row in rows:
        if row['state'] != 'COMPLETED' or not row['result'] or row['expires_at'] <= time():
            raise ValueError('EVIDENCE_CONTRACT')
        result = json.loads(row['result'])
        verified = evidence.normalize(result, dict(job) | {'operation': row['operation']},
            now=adapters.timestamp(result['ingested_at']))
        if verified['dedup_hmac'] != result['dedup_hmac']:
            raise ValueError('EVIDENCE_CONTRACT')
        observations.append({'reference': f"step:{row['ordinal']}", 'operation': row['operation'],
            'status': verified['adapter_result']['status']})
    return inference.checked_context({'asset': job['asset'], 'plan': contract.plan_for(job['asset']),
        'observations': observations}).model_dump()


def infer_step(job, attempt, deadline, ordinal):
    ident = job['id']
    with storage.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        if not guard(db, ident, attempt, deadline):
            return False
        try:
            context = inference_context(db, job, ordinal)
        except Exception:
            finish(db, ident, 'FAILED', 'EVIDENCE_CONTRACT')
            return False
        context_digest = inference.digest(context)
        prior = db.execute('SELECT * FROM inference_decisions WHERE run_id=? AND ordinal=?', (ident, ordinal)).fetchone()
        try:
            if prior:
                reserved = db.execute('SELECT * FROM workflow_reservations WHERE run_id=? AND reservation_key=?',
                    (ident, prior['reservation_key'])).fetchone()
                if (prior['context_digest'] != context_digest or not reserved or reserved['state'] != 'CONSUMED'
                        or reserved['kind'] != 'provider' or reserved['ordinal'] != ordinal
                        or reserved['claim_attempt'] != prior['claim_attempt'] or prior['claim_attempt'] > attempt
                        or reserved['tokens'] != inference.TOKEN_RESERVATION
                        or reserved['cost_micro_usd'] != inference.COST_RESERVATION):
                    raise ValueError('INFERENCE_LEDGER')
                inference.validate_response(json.loads(prior['response']), context)
                return True  # Persisted, validated decision: never invoke again.
            provider = inference.provider()
            reservation = f'provider:{ordinal}:claim:{attempt}'
            fresh = contract.reserve(db, ident, reservation, 'provider', ordinal, attempt,
                tokens=inference.TOKEN_RESERVATION, cost_micro_usd=inference.COST_RESERVATION)
            if not fresh:
                return False
            phase(db, ident, 'PLAN')
        except ValueError:
            finish(db, ident, 'FAILED', 'INFERENCE_BUDGET_OR_CONTRACT')
            return False
    try:
        # Transaction is closed during inference; cancellation remains available.
        response = inference.validate_response(provider.infer(json.loads(inference.canonical(context))), context)
    except Exception:
        with storage.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            if guard(db, ident, attempt, deadline):
                finish(db, ident, 'FAILED', 'INFERENCE_RESPONSE')
        return False
    with storage.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        if not guard(db, ident, attempt, deadline):
            return False
        try:
            # Evidence or context changed during the call: no promotion of its proposal.
            if inference.digest(inference_context(db, job, ordinal)) != context_digest:
                raise ValueError('INFERENCE_CONTEXT')
            inference.validate_response(response, context)
        except Exception:
            finish(db, ident, 'FAILED', 'INFERENCE_CONTEXT')
            return False
        db.execute('INSERT INTO inference_decisions VALUES(?,?,?,?,?,?)',
            (ident, ordinal, context_digest, inference.canonical(response), reservation, attempt))
        db.execute("UPDATE workflow_reservations SET state='CONSUMED' WHERE run_id=? AND reservation_key=?",
            (ident, reservation))
        phase(db, ident, 'VALIDATE')
    return True


def process_claim(job, attempt):
    ident = job['id']
    # Wall-clock deadline survives restart; monotonic clock also bounds this claim.
    started = monotonic()
    with storage.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        deadline = started + contract.LIMITS.seconds
        checked = guard(db, ident, attempt, deadline)
        if not checked:
            return True
        phase(db, ident, 'OBSERVE')
        phase(db, ident, 'PLAN')
        plan = checked[2]
        deadline = started + max(0, min(contract.LIMITS.seconds, checked[1]['deadline']-time()))
    for ordinal, operation in enumerate(plan):
        if ordinal and not infer_step(job, attempt, deadline, ordinal - 1):
            return True
        with storage.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            if not guard(db, ident, attempt, deadline):
                return True
            step = db.execute('SELECT * FROM workflow_steps WHERE run_id=? AND ordinal=?', (ident, ordinal)).fetchone()
            if step['state'] == 'COMPLETED':
                continue  # A recovered claim never repeats committed work.
            phase(db, ident, 'VALIDATE')
            reservation = f'tool:{ordinal}:claim:{attempt}'
            try:
                fresh = contract.reserve(db, ident, reservation, 'tool', ordinal, attempt, tokens=0, cost_micro_usd=0)
            except ValueError:
                finish(db, ident, 'FAILED', 'BUDGET_OR_RESERVATION')
                return True
            if not fresh:
                return True  # Same claimant replay must not invoke a tool twice.
            db.execute("UPDATE workflow_steps SET state='RUNNING',claim_attempt=?,started_at=? WHERE run_id=? AND ordinal=?", (attempt, time(), ident, ordinal))
            phase(db, ident, 'EXECUTE')
        tool_job = dict(job) | {'operation': operation}
        try:
            clean = evidence.normalize(adapters.collect(tool_job), tool_job)
        except Exception:
            # Never persist untrusted exception text or source input.
            with storage.connect() as db:
                db.execute('BEGIN IMMEDIATE')
                if guard(db, ident, attempt, deadline):
                    finish(db, ident, 'FAILED', 'COLLECTOR_CONTRACT')
            return True
        with storage.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            if not guard(db, ident, attempt, deadline):
                return True
            phase(db, ident, 'EVALUATE')
            db.execute("UPDATE workflow_steps SET state='COMPLETED',result=?,expires_at=?,completed_at=? WHERE run_id=? AND ordinal=? AND state='RUNNING' AND claim_attempt=?",
                (json.dumps(clean), clean['expires_at'], time(), ident, ordinal, attempt))
            db.execute("UPDATE workflow_reservations SET state='CONSUMED' WHERE run_id=? AND reservation_key=?", (ident, reservation))
    if not infer_step(job, attempt, deadline, len(plan) - 1):
        return True
    with storage.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        if not guard(db, ident, attempt, deadline):
            return True
        rows = db.execute('SELECT * FROM workflow_steps WHERE run_id=? ORDER BY ordinal', (ident,)).fetchall()
        references = []
        try:
            for row in rows:
                if row['state'] != 'COMPLETED' or not row['result'] or row['expires_at'] <= time():
                    raise ValueError('Evidencia ausente')
                tool_job = dict(job) | {'operation': row['operation']}
                result = json.loads(row['result'])
                verified = evidence.normalize(result, tool_job, now=adapters.timestamp(result['ingested_at']))
                if verified['dedup_hmac'] != result['dedup_hmac']:
                    raise ValueError('Evidencia alterada')
                references.append({'operation': row['operation'], 'status': verified['adapter_result']['status'],
                    'reference': f"{ident}:{row['ordinal']}"})
        except Exception:
            finish(db, ident, 'FAILED', 'EVIDENCE_CONTRACT')
            return True
        statuses = {r['status'] for r in references}
        conclusion = 'FOUND' if 'FOUND' in statuses else 'NO_SIGNAL' if statuses == {'NO_SIGNAL'} else 'UNKNOWN'
        result = {'synthetic': True, 'workflow': contract.WORKFLOW, 'version': contract.VERSION,
            'asset': job['asset'], 'status': conclusion, 'current_posture': 'UNKNOWN',
            'steps': references, 'inference': inference.VERSION}
        from .assessment_store import persist
        persist(db, dict(db.execute('SELECT * FROM jobs WHERE id=?', (ident,)).fetchone()))
        if not guard(db, ident, attempt, deadline):
            db.execute('DELETE FROM assessments WHERE job_id=?', (ident,))
            return True
        phase(db, ident, 'FINALIZE')
        db.execute("UPDATE jobs SET state='COMPLETED',lease_until=NULL,result=? WHERE id=?", (json.dumps(result), ident))
        storage.event(db, ident, 'COMPLETED', 'Revisión guiada sintética finalizada')
    return True


def details(ident):
    with storage.connect() as db:
        evidence.purge(db)
        run = db.execute('SELECT * FROM workflow_runs WHERE job_id=?', (ident,)).fetchone()
        if not run:
            return None
        steps = [dict(r) for r in db.execute('SELECT * FROM workflow_steps WHERE run_id=? ORDER BY ordinal', (ident,))]
        reservations = [dict(r) for r in db.execute('SELECT * FROM workflow_reservations WHERE run_id=? ORDER BY reservation_key', (ident,))]
        # Idempotency tokens and consent/request fingerprints are internal state.
        public = {k: v for k, v in dict(run).items() if k not in ('idempotency_key', 'request_digest')}
        decisions = [dict(r) for r in db.execute('SELECT * FROM inference_decisions WHERE run_id=? ORDER BY ordinal', (ident,))]
        return public | {'steps': steps, 'reservations': reservations, 'decisions': decisions, 'limits': contract.contract()['limits']}
