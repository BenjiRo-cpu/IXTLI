"""S9 derived records. Never infer scores, copy provider bodies or recalculate on GET."""
import hashlib
import hmac
import json
import math
import os
import re
from datetime import datetime, timezone
from time import time

from . import evidence
from .assessment_contracts import Assessment, Finding, Reference, INTERPRETATIONS, finding_id
from .catalog import CAPABILITY_CONTRACTS
from .confidence import TRUSTED_PROFILE
from .priority import rank_assessment
from .workflow_contract import WORKFLOW, plan_for

VERSION = 'assessment-persistence-v1'
READ_VERSION = 'assessment-read-v1'
DOMAIN = b'IXTLI:assessment-persistence-v1\x00'


def descriptor():
    return {'version': VERSION, 'assessment_version': 'assessment-synthetic-v1',
            'method_version': 'priority-synthetic-v1', 'rubric_version': 'rubric-requirements-v1',
            'prepared_confidence_sha256': TRUSTED_PROFILE, 'confidence_enabled': False,
            'numeric_rubric_enabled': False, 'final_validated': False}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def iso(value):
    return datetime.fromtimestamp(value, timezone.utc).isoformat()


def retention():
    days = int(os.environ.get('IXTLI_SYNTHETIC_RETENTION_DAYS', '7'))
    if not 1 <= days <= 30:
        raise ValueError('RetenciÃƒÆ’Ã‚Â³n invÃƒÆ’Ã‚Â¡lida')
    return days * 86400


def migrate(db):
    # Caller owns the migration transaction; no executescript/commit here.
    db.execute("""CREATE TABLE assessments(
        job_id TEXT PRIMARY KEY REFERENCES jobs(id) ON DELETE CASCADE,
        version TEXT NOT NULL, policy_hash TEXT NOT NULL,
        reference_at REAL NOT NULL, expires_at REAL NOT NULL,
        state TEXT NOT NULL CHECK(state IN ('CALCULABLE','INSUFFICIENT_INFORMATION','NOT_APPLICABLE','UNAVAILABLE')),
        payload TEXT, input_digest TEXT NOT NULL, payload_hmac TEXT, hmac_key_id TEXT NOT NULL,
        created_at REAL NOT NULL,
        CHECK((payload IS NULL AND payload_hmac IS NULL) OR (payload IS NOT NULL AND payload_hmac IS NOT NULL)))""")
    db.execute('CREATE INDEX assessments_expiry ON assessments(expires_at)')
    db.execute('INSERT INTO migrations VALUES(7)')


def supported(job):
    return job['mode'] == 'PASSIVE_PROD' and job['operation'] in (*CAPABILITY_CONTRACTS, WORKFLOW)


def source_rows(db, job):
    if job['operation'] == WORKFLOW:
        return [dict(r) for r in db.execute('SELECT * FROM workflow_steps WHERE run_id=? ORDER BY ordinal', (job['id'],))]
    return [dict(r) for r in db.execute('SELECT * FROM evidence WHERE job_id=?', (job['id'],))]


def verified_findings(job, rows, now):
    """Verify existing normalized/HMAC envelopes; project only closed F1 fields."""
    from .adapters import timestamp
    plan = plan_for(job['asset']) if job['operation'] == WORKFLOW else [job['operation']]
    if len(rows) != len(plan):
        raise ValueError('Evidencia no disponible')
    findings = []
    for index, (operation, row) in enumerate(zip(plan, rows)):
        guided = job['operation'] == WORKFLOW
        if guided and (row['ordinal'] != index or row['operation'] != operation or row['state'] != 'COMPLETED'):
            raise ValueError('Pasos incompatibles')
        raw = json.loads(row['result'] if guided else row['payload'])
        ingested = timestamp(raw['ingested_at'])
        expiry = raw['expires_at']
        if (type(expiry) not in (float, int) or not math.isfinite(expiry)
                or not job['created_at'] <= ingested <= now < expiry
                or expiry > ingested + retention() + 0.000001 or row['expires_at'] != expiry):
            raise ValueError('Vigencia incompatible')
        verified = evidence.normalize(raw, dict(job) | {'operation': operation}, now=ingested)
        if (not hmac.compare_digest(verified['dedup_hmac'], raw['dedup_hmac'])
                or verified['hmac_key_id'] != raw['hmac_key_id']
                or raw['asset'] != job['asset'] or raw['mode'] != job['mode']
                or raw['provenance'] != 'owned-synthetic-fixture' or raw['redaction_policy'] != evidence.POLICY):
            raise ValueError('Procedencia incompatible')
        if not guided and (row['source'] != verified['source'] or row['observed_at'] != verified['observed_at']
                or row['dedup_hmac'] != raw['dedup_hmac'] or row['hmac_key_id'] != raw['hmac_key_id']):
            raise ValueError('Registro incompatible')
        capability = verified['adapter_result']['capability']
        conclusion = verified['adapter_result']['status']
        code, (_, _, category) = next((code, values) for code, values in INTERPRETATIONS.items()
            if values[:2] == (capability, conclusion))
        # The digest refers only to the safe, normalized, closed evidence projection.
        projection = {k: verified[k] for k in ('asset', 'mode', 'source', 'observed_at', 'provenance',
            'synthetic', 'redaction_policy', 'capability', 'adapter_result', 'dataset_digest')}
        ref = Reference(job_id=job['id'], asset=job['asset'], operation=operation,
            kind='GUIDED' if guided else 'INDIVIDUAL', ordinal=index if guided else None,
            observed_at=verified['observed_at'], expires_at=iso(expiry), input_digest=digest(projection))
        findings.append(Finding(id=finding_id(job['asset'], capability, code, [ref]), asset=job['asset'],
            capability=capability, code=code, conclusion=conclusion, classification=category, references=[ref]))
    return findings


def build(job, rows, now):
    findings = verified_findings(job, rows, now)
    state = 'NOT_APPLICABLE' if all(f.classification == 'INFORMATIONAL' for f in findings) else 'INSUFFICIENT_INFORMATION'
    value = Assessment(job_id=job['id'], asset=job['asset'], operation=job['operation'], reference_at=iso(now),
        state=state, findings=findings)
    summary = rank_assessment(value)  # Intentionally no fabricated F2 confidence projection.
    return {'descriptor': descriptor(), 'assessment': value.model_dump(), 'summary': summary}


def seal(row, material):
    fields = {k: row[k] for k in ('job_id', 'version', 'policy_hash', 'reference_at', 'expires_at',
        'state', 'payload', 'input_digest', 'hmac_key_id', 'created_at')}
    return hmac.new(material, DOMAIN + canonical(fields).encode(), hashlib.sha256).hexdigest()


def persist(db, job, now=None):
    """Caller owns completion transaction and must guard the claim before/after."""
    if not supported(job):
        return
    now = time() if now is None else now
    rows = source_rows(db, job)  # SQLite failures must propagate, never become neutral success.
    limit = now + retention()
    material = evidence.key()
    key_id = hashlib.sha256(material).hexdigest()[:16]
    row = dict(job_id=job['id'], version=VERSION, policy_hash=job['config_hash'], reference_at=now,
        expires_at=limit, state='UNAVAILABLE', payload=None, input_digest=digest([]),
        payload_hmac=None, hmac_key_id=key_id, created_at=now)
    try:
        payload = build(job, rows, now)
        refs = [r for f in payload['assessment']['findings'] for r in f['references']]
        from .passive_contracts import seconds
        row.update(payload=canonical(payload), state=payload['assessment']['state'],
            expires_at=min(limit, *(seconds(r['expires_at']) for r in refs)), input_digest=digest(refs))
        row['payload_hmac'] = seal(row, material)
    except (ValueError, TypeError, AttributeError, KeyError, OverflowError, StopIteration):
        pass  # Fixed neutral record; exception text and input never reach storage/logs.
    db.execute('INSERT INTO assessments(' + ','.join(row) + ') VALUES(' + ','.join('?' for _ in row) + ')', tuple(row.values()))


def purge(db, now):
    # Includes reference expiry even if the worker later loses the source evidence.
    db.execute("UPDATE assessments SET payload=NULL,payload_hmac=NULL,state='UNAVAILABLE' WHERE expires_at<=? AND payload IS NOT NULL", (now,))


def response(job_id, availability='UNAVAILABLE', reason='NOT_RECORDED', value=None):
    return {'version': READ_VERSION, 'job_id': job_id, 'availability': availability, 'reason': reason, 'assessment': value}


def read(db, ident, now=None):
    """Strictly read-only. Historical absence is never backfilled or recalculated."""
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,64}', ident):
        return None
    job = db.execute('SELECT * FROM jobs WHERE id=?', (ident,)).fetchone()
    if not job:
        return None
    if not supported(job):
        return response(ident, 'NOT_APPLICABLE', 'OPERATION_NOT_SUPPORTED')
    row = db.execute('SELECT * FROM assessments WHERE job_id=?', (ident,)).fetchone()
    if not row:
        return response(ident)
    if job['state'] != 'COMPLETED':
        return response(ident, reason='JOB_NOT_COMPLETED')
    now = time() if now is None else now
    if any(type(row[k]) not in (int, float) or not math.isfinite(row[k]) for k in ('reference_at','expires_at','created_at')):
        return response(ident, reason='RECORD_UNVERIFIABLE')
    if row['expires_at'] <= now:
        return response(ident, reason='EXPIRED')
    if row['payload'] is None:
        return response(ident, reason='DERIVATION_UNAVAILABLE')
    # No current config_hash()/denial(): reading valid history needs no new consent.
    from . import storage
    auth = storage.authorization(db, job['authorization_id'])
    if (not auth or not auth['approval_id'] or auth['approval_kind'] != 'EXECUTION'
            or any(auth[key] != job[target] for key, target in (
                ('asset','asset'),('mode','mode'),('config_hash','config_hash'),
                ('approval_asset','asset'),('approval_mode','mode'),('approval_config_hash','config_hash')))):
        return response(ident, reason='CONSENT_UNAVAILABLE')
    rows = source_rows(db, job)
    try:
        material = evidence.key()
        if (row['version'] != VERSION or row['policy_hash'] != job['config_hash']
                or row['reference_at'] > now or row['reference_at'] != row['created_at']
                or hashlib.sha256(material).hexdigest()[:16] != row['hmac_key_id']
                or not hmac.compare_digest(seal(row, material), row['payload_hmac'])):
            raise ValueError('Sello incompatible')
        payload = json.loads(row['payload'])
        if set(payload) != {'descriptor','assessment','summary'} or payload['descriptor'] != descriptor():
            raise ValueError('Contrato incompatible')
        value = Assessment.model_validate(payload['assessment'])
        refs = [r.model_dump() for f in value.findings for r in f.references]
        if (value.job_id != ident or value.asset != job['asset'] or value.operation != job['operation']
                or value.reference_at != iso(row['reference_at']) or value.state != row['state']
                or digest(refs) != row['input_digest']
                or any(any(v is not None for k, v in f.components.model_dump().items()
                    if k in ('confidence','severity','exposure','technical_priority','business_criticality')) for f in value.findings)):
            raise ValueError('EvaluaciÃƒÆ’Ã‚Â³n incompatible')
        # Validate live references against stored evidence, WITHOUT recomputing an assessment.
        verified = verified_findings(job, rows, now)
        if [f.model_dump() for f in verified] != [f.model_dump() for f in value.findings]:
            raise ValueError('Referencias incompatibles')
        return response(ident, 'AVAILABLE', 'EXPERIMENTAL_NO_NUMERIC_PRIORITY', payload)
    except (ValueError, TypeError, AttributeError, KeyError, OverflowError, StopIteration, OSError):
        return response(ident, reason='RECORD_UNVERIFIABLE')
