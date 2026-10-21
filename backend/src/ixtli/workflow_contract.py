"""Closed, deterministic workflow contract. No inference or transport."""
import hashlib
import json
from dataclasses import asdict, dataclass
from time import time
from .catalog import CATALOG

WORKFLOW = 'guided_review'
VERSION = 'guided-synthetic-v2'


@dataclass(frozen=True)
class Limits:
    steps: int = 12
    tools: int = 6
    providers: int = 4
    seconds: int = 60
    tokens: int = 8192
    cost_micro_usd: int = 50000  # USD 0.05, simulated; no floating-point accounting.


LIMITS = Limits()


def plan_for(asset):
    plan = [op for op, entry in CATALOG.items() if asset in entry['assets']]
    if not plan:
        raise ValueError('Recurso fuera del workflow')
    return plan


def contract():
    from . import inference
    return {'operation': WORKFLOW, 'version': VERSION, 'mode': 'PASSIVE_PROD',
            'limits': asdict(LIMITS), 'inference': inference.VERSION, 'synthetic_only': True,
            'provider_reservation': {'tokens': inference.TOKEN_RESERVATION,
                'cost_micro_usd': inference.COST_RESERVATION}, 'real_provider_enabled': False}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'))


def plan_digest(asset, scenario, plan):
    return hashlib.sha256(canonical({'asset': asset, 'scenario': scenario,
        'plan': plan, 'contract': contract()}).encode()).hexdigest()


def validate_plan(asset, scenario, plan, digest):
    if scenario not in ('positive', 'negative', 'ambiguous') or plan != plan_for(asset):
        raise ValueError('Plan fuera del contrato')
    if digest != plan_digest(asset, scenario, plan):
        raise ValueError('Plan fuera del contrato')


def migrate(db):
    """Called inside storage's migration transaction; no executescript/implicit commit."""
    statements = '''
    CREATE TABLE workflow_runs(
      job_id TEXT PRIMARY KEY REFERENCES jobs(id), idempotency_key TEXT NOT NULL UNIQUE,
      request_digest TEXT NOT NULL, plan TEXT NOT NULL, plan_digest TEXT NOT NULL,
      version TEXT NOT NULL, phase TEXT NOT NULL, reason TEXT,
      created_at REAL NOT NULL, deadline REAL NOT NULL, last_seen_at REAL NOT NULL,
      steps_reserved INTEGER NOT NULL DEFAULT 0 CHECK(steps_reserved>=0),
      tools_reserved INTEGER NOT NULL DEFAULT 0 CHECK(tools_reserved>=0),
      providers_reserved INTEGER NOT NULL DEFAULT 0 CHECK(providers_reserved>=0),
      tokens_reserved INTEGER NOT NULL DEFAULT 0 CHECK(tokens_reserved>=0),
      cost_reserved INTEGER NOT NULL DEFAULT 0 CHECK(cost_reserved>=0));
    CREATE TABLE workflow_steps(
      run_id TEXT NOT NULL REFERENCES workflow_runs(job_id), ordinal INTEGER NOT NULL CHECK(ordinal>=0),
      operation TEXT NOT NULL, state TEXT NOT NULL, claim_attempt INTEGER,
      result TEXT, expires_at REAL, started_at REAL, completed_at REAL,
      PRIMARY KEY(run_id,ordinal));
    CREATE TABLE workflow_reservations(
      run_id TEXT NOT NULL REFERENCES workflow_runs(job_id), reservation_key TEXT NOT NULL,
      kind TEXT NOT NULL CHECK(kind IN ('tool','provider')), ordinal INTEGER NOT NULL,
      claim_attempt INTEGER NOT NULL, tokens INTEGER NOT NULL CHECK(tokens>=0),
      cost_micro_usd INTEGER NOT NULL CHECK(cost_micro_usd>=0),
      state TEXT NOT NULL CHECK(state IN ('RESERVED','CONSUMED')),
      PRIMARY KEY(run_id,reservation_key));
    INSERT INTO migrations VALUES(5);
    '''
    for statement in statements.split(';'):
        if statement.strip():
            db.execute(statement)


def reserve(db, run_id, reservation_key, kind, ordinal, claim_attempt, *, tokens, cost_micro_usd):
    """Must hold BEGIN IMMEDIATE. Charges attempts, including abandoned reservations.

    A replay of the same reservation must match its full fingerprint. No refund
    on crash; another claim uses a new key and pays again. Provider support is
    accounting only: the Phase 5 planner never emits a provider call.
    """
    if (kind not in ('tool', 'provider') or any(type(v) is not int or v < 0 for v in
            (ordinal, claim_attempt, tokens, cost_micro_usd)) or claim_attempt == 0):
        raise ValueError('Reserva fuera del contrato')
    if kind == 'tool' and (tokens or cost_micro_usd):
        raise ValueError('Coste de herramienta desconocido')
    now = time()
    run = db.execute('SELECT * FROM workflow_runs WHERE job_id=?', (run_id,)).fetchone()
    job = db.execute('SELECT * FROM jobs WHERE id=?', (run_id,)).fetchone()
    if (not run or not job or job['state'] != 'RUNNING' or job['attempts'] != claim_attempt
            or job['lease_until'] is None or job['lease_until'] <= now
            or run['deadline'] <= now or run['last_seen_at'] > now):
        raise ValueError('Reserva fuera de ejecución vigente')
    validate_plan(job['asset'], job['scenario'], json.loads(run['plan']), run['plan_digest'])
    if ordinal >= len(json.loads(run['plan'])):
        raise ValueError('Paso fuera del plan')
    old = db.execute('SELECT * FROM workflow_reservations WHERE run_id=? AND reservation_key=?', (run_id, reservation_key)).fetchone()
    if old:
        if (old['kind'], old['ordinal'], old['claim_attempt'], old['tokens'], old['cost_micro_usd']) != (kind, ordinal, claim_attempt, tokens, cost_micro_usd):
            raise ValueError('Reserva incompatible')
        return False
    run = db.execute('SELECT * FROM workflow_runs WHERE job_id=?', (run_id,)).fetchone()
    increments = {'steps_reserved': 1, 'tools_reserved': int(kind == 'tool'),
        'providers_reserved': int(kind == 'provider'), 'tokens_reserved': tokens, 'cost_reserved': cost_micro_usd}
    ceilings = {'steps_reserved': LIMITS.steps, 'tools_reserved': LIMITS.tools,
        'providers_reserved': LIMITS.providers, 'tokens_reserved': LIMITS.tokens, 'cost_reserved': LIMITS.cost_micro_usd}
    if any(run[field] + amount > ceilings[field] for field, amount in increments.items()):
        raise ValueError('Presupuesto agotado')
    db.execute('''INSERT INTO workflow_reservations VALUES(?,?,?,?,?,?,?,?)''',
        (run_id, reservation_key, kind, ordinal, claim_attempt, tokens, cost_micro_usd, 'RESERVED'))
    db.execute('''UPDATE workflow_runs SET steps_reserved=steps_reserved+1,
        tools_reserved=tools_reserved+?,providers_reserved=providers_reserved+?,
        tokens_reserved=tokens_reserved+?,cost_reserved=cost_reserved+? WHERE job_id=?''',
        (int(kind == 'tool'), int(kind == 'provider'), tokens, cost_micro_usd, run_id))
    return True
