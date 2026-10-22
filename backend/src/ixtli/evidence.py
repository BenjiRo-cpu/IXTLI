"""Restricted synthetic evidence contract. No raw-response persistence."""
import hashlib
import hmac
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from time import time

POLICY = "synthetic-allowlist-v1"
SENSITIVE = re.compile(r"(?i)(?:password|passwd|secret|token|api[_-]?key|authorization)\s*[:=]\s*[^\s,;]+|(?:AKIA[A-Z0-9]{16})|(?:gh[pousr]_[A-Za-z0-9_]+)|-----BEGIN[\s\S]*?PRIVATE KEY-----[\s\S]*?-----END[\s\S]*?PRIVATE KEY-----")

def redact(text):
    return SENSITIVE.sub("[REDACTED]", str(text))

def key():
    path = os.environ.get("IXTLI_HMAC_KEY_FILE")
    if not path:
        raise ValueError("Clave HMAC no configurada")
    value = Path(path).read_bytes()
    if len(value) < 32:
        raise ValueError("Clave HMAC inválida")
    return value

def normalize(raw, job, now=None):
    # New metadata sources never reflect invalid provider fields in errors.
    metadata_source = raw.get('source') if isinstance(raw, dict) else None
    if metadata_source in ('owned-identity-export-v1', 'owned-repository-export-v1'):
        try:
            return _normalize(raw, job, now)
        except (ValueError, TypeError, AttributeError, KeyError, OverflowError, OSError):
            message = 'Metadatos de identidad fuera del contrato' if metadata_source == 'owned-identity-export-v1' else 'Datos de repositorio fuera del contrato'
            raise ValueError(message) from None
    return _normalize(raw, job, now)


def _normalize(raw, job, now=None):
    now = time() if now is None else now
    # Only known fixtures are supported: unknown text/fields are never stored.
    if raw.get("synthetic") is not True or raw.get("asset") != job["asset"]:
        raise ValueError("Evidencia fuera del contrato sintético")
    from .catalog import CATALOG, CAPABILITY_CONTRACTS
    # Contract acceptance is independent of job availability: the identity
    # operation remains denied by policy until the integration phase.
    contracts = CATALOG | {op: CAPABILITY_CONTRACTS[op] for op in ('identity_exposure', 'repository_signals')}
    sources = {entry['source'] for entry in contracts.values()}
    if raw.get("source") not in ("synthetic-fixture-v1", "isolated-lab-v1", *sources):
        raise ValueError("Fuente no permitida")
    observed = raw.get("observed_at")
    dt = datetime.fromisoformat(observed.replace("Z", "+00:00"))
    if dt.tzinfo is None or dt.timestamp() > now:
        raise ValueError("Fecha de observación inválida")
    days = int(os.environ.get("IXTLI_SYNTHETIC_RETENTION_DAYS", "7"))
    if not 1 <= days <= 30:
        raise ValueError("Retención sintética inválida")
    clean = {"asset": job["asset"], "mode": job["mode"], "capability": "certificates",
             "source": raw["source"], "observed_at": observed,
             "ingested_at": datetime.fromtimestamp(now, timezone.utc).isoformat(),
             "provenance": "owned-synthetic-fixture", "synthetic": True,
             "redaction_policy": POLICY, "finding": "Señal sintética de certificado",
             "validity": "STALE" if now-dt.timestamp() > 86400*7 else "CURRENT"}
    if raw['source'] in sources:
        from .adapters import Result
        result = Result.model_validate(raw.get('adapter_result'))
        # Canonical dates, never retain arbitrary strings inside metadata fields.
        from .adapters import timestamp
        result.observation_dates=[datetime.fromtimestamp(timestamp(v),timezone.utc).isoformat() for v in result.observation_dates]
        result.certificate_expiries=[datetime.fromtimestamp(timestamp(v),timezone.utc).isoformat() for v in result.certificate_expiries]
        if any(a != job['asset'] for a in result.matched_assets):
            raise ValueError('Resultado amplía el alcance')
        expected = {op:(entry['source'],entry['capability']) for op,entry in contracts.items()}
        if expected.get(job.get('operation')) != (raw['source'],result.capability):
            raise ValueError('Procedencia no corresponde al adaptador')
        if result.details is not None:
            from .passive_contracts import canonical_date, seconds
            if result.details.kind == 'email_posture':
                detail_rows = result.details.checks
            elif result.details.kind == 'identity_exposure':
                from .identity_exposure import validate_projection
                clean['as_of'] = validate_projection(raw, result, job)
                clean['observed_at'] = canonical_date(observed)
                detail_rows = result.details.observations
            elif result.details.kind == 'repository_signals':
                from .repository_signals import validate_projection
                clean['as_of'] = validate_projection(raw, result, job)
                clean['observed_at'] = canonical_date(observed)
                clean['projection_hmac'] = raw['projection_hmac']
                clean['projection_key_id'] = raw['projection_key_id']
                detail_rows = result.details.observations
            else:
                detail_rows = result.details.services
            for row in detail_rows:
                if row.observed_at is not None:
                    if seconds(row.observed_at) > dt.timestamp():
                        raise ValueError('Detalle posterior a exportación')
                    row.observed_at = canonical_date(row.observed_at)
            if any(timestamp(value) > dt.timestamp() for value in result.observation_dates):
                raise ValueError('Observación posterior a exportación')
        if any(timestamp(value) > now for value in result.observation_dates):
            raise ValueError('Observación futura')
        clean['capability']=result.capability
        clean['adapter_result']=result.model_dump()
        digest=raw.get('dataset_digest','')
        if not re.fullmatch('[0-9a-f]{64}',digest):
            raise ValueError('Huella de dataset inválida')
        clean['dataset_digest']=digest
        clean['finding']={'FOUND':'Señal sintética para revisión; postura actual desconocida',
                          'NO_SIGNAL':'Sin señal en el conjunto sintético disponible',
                          'UNKNOWN':'Datos insuficientes, antiguos o contradictorios'}[result.status]
    # Deduplicate only within the same scope/mode/source, excluding ingest time.
    canonical = {k:v for k,v in clean.items() if k not in ("ingested_at", "validity")}
    key_material = key()
    clean["dedup_hmac"] = hmac.new(key_material, json.dumps(canonical, sort_keys=True).encode(), hashlib.sha256).hexdigest()
    clean["hmac_key_id"] = hashlib.sha256(key_material).hexdigest()[:16]
    clean["expires_at"] = now + days*86400
    return clean

def purge(db, now=None):
    now = time() if now is None else now
    rows = db.execute("SELECT job_id FROM evidence WHERE expires_at <= ?", (now,)).fetchall()
    for row in rows:
        db.execute("UPDATE jobs SET result=NULL WHERE id=?", (row[0],))
        db.execute("DELETE FROM evidence WHERE job_id=?", (row[0],))
    expired_runs = db.execute('SELECT DISTINCT run_id FROM workflow_steps WHERE expires_at<=? AND result IS NOT NULL', (now,)).fetchall()
    for row in expired_runs:
        db.execute('UPDATE jobs SET result=NULL WHERE id=?', (row[0],))
    db.execute('UPDATE workflow_steps SET result=NULL WHERE expires_at<=?', (now,))
    from .assessment_store import purge as purge_assessments
    purge_assessments(db, now)
    return len(rows)
