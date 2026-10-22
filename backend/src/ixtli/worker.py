import json
import signal
import time
from pathlib import Path

from . import storage, evidence, lab, adapters
from .policy import denial
from .workflow_contract import WORKFLOW

running = True

def stop(*_):
    global running
    running = False

def synthetic_fixture(job):
    # No DNS, HTTP, TLS or external inference.
    return {"asset": job["asset"], "source": "synthetic-fixture-v1",
            "observed_at": "2026-09-01T00:00:00Z",
            "finding": "Certificado sintético próximo a expirar", "synthetic": True}

def process_one():
    with storage.connect() as db:
        db.execute("BEGIN IMMEDIATE")
        evidence.purge(db)
        now = time.time()
        db.execute("INSERT INTO heartbeats VALUES('worker',?) ON CONFLICT(name) DO UPDATE SET updated_at=excluded.updated_at", (now,))
        row = db.execute("""SELECT * FROM jobs WHERE state='QUEUED'
          OR (state='RUNNING' AND lease_until < ?) ORDER BY created_at LIMIT 1""", (now,)).fetchone()
        if row is None:
            return False
        job = dict(row)
        if job["attempts"] >= 3:
            db.execute("UPDATE jobs SET state='FAILED',lease_until=NULL WHERE id=?", (job["id"],))
            if job['operation'] == WORKFLOW:
                db.execute("UPDATE workflow_runs SET phase='FAILED',reason='RECOVERY_LIMIT' WHERE job_id=?", (job['id'],))
                db.execute("UPDATE workflow_steps SET state='FAILED' WHERE run_id=? AND state IN ('PLANNED','RUNNING')", (job['id'],))
            storage.event(db, job["id"], "FAILED", "Límite de recuperación alcanzado")
            return True
        auth = storage.authorization(db, job["authorization_id"])
        reason = denial(job, auth)
        if reason:
            db.execute("UPDATE jobs SET state='BLOCKED',lease_until=NULL WHERE id=?", (job["id"],))
            if job['operation'] == WORKFLOW:
                db.execute("UPDATE workflow_runs SET phase='BLOCKED',reason='PERMISSION' WHERE job_id=?", (job['id'],))
                db.execute("UPDATE workflow_steps SET state='BLOCKED' WHERE run_id=? AND state IN ('PLANNED','RUNNING')", (job['id'],))
            storage.event(db, job["id"], "DENIED", reason)
            return True
        db.execute("UPDATE jobs SET state='RUNNING',lease_until=?,attempts=attempts+1 WHERE id=?", (now+30,job["id"]))
        storage.event(db, job["id"], "CLAIMED", "Worker reclamó exclusivamente el trabajo")
        claim_attempt = job["attempts"] + 1
    if job['operation'] == WORKFLOW:
        from .orchestration import process_claim
        return process_claim(job, claim_attempt)
    # Adaptador offline: no realiza DNS, HTTP, TLS ni inferencia externa.
    try:
        raw = (lab.collect(job) if job['mode'] == 'LAB_VERIFY' else
               adapters.collect(job) if job['operation'] in adapters.OPERATIONS else synthetic_fixture(job))
        fixture = evidence.normalize(raw, job)
    except Exception:
        # External exception strings may contain credentials or raw responses.
        with storage.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            changed = db.execute("UPDATE jobs SET state='FAILED',lease_until=NULL WHERE id=? AND state='RUNNING' AND attempts=? AND lease_until>?", (job['id'],claim_attempt,time.time())).rowcount
            if changed:
                storage.event(db,job['id'],'FAILED','Evidencia no disponible o contrato inválido')
        return True
    with storage.connect() as db:
        db.execute("BEGIN IMMEDIATE")
        current = db.execute("SELECT * FROM jobs WHERE id=?", (job["id"],)).fetchone()
        auth = storage.authorization(db, job["authorization_id"])
        reason = denial(current, auth)
        # attempts is a fencing token: an expired claimant cannot commit after recovery.
        if (current["state"] != "RUNNING" or current["attempts"] != claim_attempt
                or current["lease_until"] <= time.time()):
            return True
        if reason:
            db.execute("UPDATE jobs SET state='BLOCKED',lease_until=NULL WHERE id=?", (job["id"],))
            storage.event(db, job["id"], "DENIED", reason)
        else:
            duplicate = db.execute('SELECT job_id FROM evidence WHERE dedup_hmac=? AND hmac_key_id=? ORDER BY rowid LIMIT 1', (fixture['dedup_hmac'],fixture['hmac_key_id'])).fetchone()
            fixture['duplicate_of'] = duplicate[0] if duplicate else None
            db.execute("INSERT OR IGNORE INTO evidence(job_id,source,observed_at,payload,expires_at,dedup_hmac,hmac_key_id) VALUES(?,?,?,?,?,?,?)",
                       (job["id"], fixture["source"], fixture["observed_at"], json.dumps(fixture),fixture['expires_at'],fixture['dedup_hmac'],fixture['hmac_key_id']))
            from .assessment_store import persist
            persist(db, current)
            # Derivation is deterministic but can still cross a permission/lease deadline.
            latest = db.execute('SELECT * FROM jobs WHERE id=?', (job['id'],)).fetchone()
            reason = denial(latest, storage.authorization(db, job['authorization_id']))
            if (latest['state'] != 'RUNNING' or latest['attempts'] != claim_attempt
                    or latest['lease_until'] is None or latest['lease_until'] <= time.time() or reason):
                db.execute('DELETE FROM assessments WHERE job_id=?', (job['id'],))
                db.execute('DELETE FROM evidence WHERE job_id=?', (job['id'],))
                if reason and latest['state'] == 'RUNNING' and latest['attempts'] == claim_attempt:
                    db.execute("UPDATE jobs SET state='BLOCKED',lease_until=NULL WHERE id=?", (job['id'],))
                    storage.event(db, job['id'], 'DENIED', reason)
                return True
            db.execute("UPDATE jobs SET state='COMPLETED',lease_until=NULL,result=? WHERE id=?",
                       (json.dumps(fixture), job["id"]))
            storage.event(db, job["id"], "COMPLETED", "Evidencia sintética persistida")
    return True

def main():
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    storage.initialize()
    while running:
        process_one()
        Path("/tmp/ixtli-worker-heartbeat").touch()
        time.sleep(1)

if __name__ == "__main__":
    main()
