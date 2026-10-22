import json
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from time import time, monotonic, sleep

DB = os.environ.get("IXTLI_DATABASE_PATH", "/data/ixtli.sqlite3")

@contextmanager
def connect():
    Path(DB).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB, timeout=15)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA busy_timeout=15000")
    try:
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()

def initialize():
    deadline = monotonic() + 15
    while True:
        try:
            _initialize()
            return
        except sqlite3.OperationalError as error:
            # journal_mode can raise BUSY immediately during simultaneous first startup.
            if (getattr(error, 'sqlite_errorcode', None) not in
                    (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED) or monotonic() >= deadline):
                raise
            sleep(0.1)

def _initialize():
    with connect() as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.executescript("""
        BEGIN IMMEDIATE;
        CREATE TABLE IF NOT EXISTS migrations(version INTEGER PRIMARY KEY);
        INSERT OR IGNORE INTO migrations VALUES(1);
        CREATE TABLE IF NOT EXISTS authorizations(
          id TEXT PRIMARY KEY, asset TEXT NOT NULL, mode TEXT NOT NULL,
          actor TEXT NOT NULL, approved_at REAL NOT NULL, expires_at REAL NOT NULL,
          config_hash TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS approvals(
          id TEXT PRIMARY KEY, authorization_id TEXT NOT NULL REFERENCES authorizations(id),
          kind TEXT NOT NULL CHECK(kind='EXECUTION'), actor TEXT NOT NULL,
          approved_at REAL NOT NULL, asset TEXT NOT NULL, mode TEXT NOT NULL,
          config_hash TEXT NOT NULL, UNIQUE(authorization_id,kind));
        -- v1 already stored explicit consent; preserve its original actor/date/hash.
        -- Backfill only once, never recreate deleted approvals on every startup.
        INSERT INTO approvals(id,authorization_id,kind,actor,approved_at,asset,mode,config_hash)
          SELECT id,id,'EXECUTION',actor,approved_at,asset,mode,config_hash
          FROM authorizations WHERE NOT EXISTS(SELECT 1 FROM migrations WHERE version=2);
        INSERT OR IGNORE INTO migrations VALUES(2);
        CREATE TABLE IF NOT EXISTS jobs(
          id TEXT PRIMARY KEY, authorization_id TEXT REFERENCES authorizations(id),
          asset TEXT NOT NULL, operation TEXT NOT NULL, mode TEXT NOT NULL,
          config_hash TEXT NOT NULL, state TEXT NOT NULL, created_at REAL NOT NULL,
          lease_until REAL, attempts INTEGER NOT NULL DEFAULT 0, result TEXT);
        CREATE TABLE IF NOT EXISTS events(
          id INTEGER PRIMARY KEY AUTOINCREMENT, job_id TEXT REFERENCES jobs(id),
          created_at REAL NOT NULL, kind TEXT NOT NULL, message TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS evidence(
          job_id TEXT PRIMARY KEY REFERENCES jobs(id), source TEXT NOT NULL,
          observed_at TEXT NOT NULL, payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS heartbeats(name TEXT PRIMARY KEY, updated_at REAL NOT NULL);
        CREATE INDEX IF NOT EXISTS jobs_dispatch ON jobs(state,created_at);
        CREATE INDEX IF NOT EXISTS events_job ON events(job_id,id);
        COMMIT;
        """)
        db.execute('BEGIN IMMEDIATE')
        if not db.execute('SELECT 1 FROM migrations WHERE version=3').fetchone():
            statements = """
            ALTER TABLE approvals RENAME TO approvals_v2;
            CREATE TABLE approvals(
              id TEXT PRIMARY KEY, authorization_id TEXT NOT NULL REFERENCES authorizations(id),
              kind TEXT NOT NULL CHECK(kind IN ('EXECUTION','LAB_EXECUTION')), actor TEXT NOT NULL,
              approved_at REAL NOT NULL, asset TEXT NOT NULL, mode TEXT NOT NULL,
              config_hash TEXT NOT NULL, UNIQUE(authorization_id,kind));
            INSERT INTO approvals SELECT * FROM approvals_v2;
            DROP TABLE approvals_v2;
            ALTER TABLE evidence ADD COLUMN expires_at REAL;
            ALTER TABLE evidence ADD COLUMN dedup_hmac TEXT;
            ALTER TABLE evidence ADD COLUMN hmac_key_id TEXT;
            INSERT INTO migrations VALUES(3);
            """
            for statement in statements.split(';'):
                if statement.strip():
                    db.execute(statement)
            # v1/v2 stored only the known synthetic fixture. Mark legacy retention;
            # avoid pretending it already had HMAC/provenance validation.
            db.execute('UPDATE evidence SET expires_at=? WHERE expires_at IS NULL', (time()+7*86400,))
            # Legacy fixtures have no HMAC; keep that limitation explicit.
            for row in db.execute('SELECT job_id,payload FROM evidence').fetchall():
                legacy = {'synthetic': True, 'source': 'synthetic-fixture-v1',
                          'redaction_policy': 'legacy-synthetic-allowlist',
                          'finding': 'SeÃ±al sintÃ©tica de certificado', 'validity': 'UNKNOWN'}
                payload = json.dumps(legacy)
                db.execute('UPDATE evidence SET payload=? WHERE job_id=?', (payload,row[0]))
                db.execute('UPDATE jobs SET result=? WHERE id=?', (payload,row[0]))
        if not db.execute('SELECT 1 FROM migrations WHERE version=4').fetchone():
            db.execute("ALTER TABLE jobs ADD COLUMN scenario TEXT NOT NULL DEFAULT 'positive'")
            db.execute('INSERT INTO migrations VALUES(4)')
        if not db.execute('SELECT 1 FROM migrations WHERE version=5').fetchone():
            from .workflow_contract import migrate
            migrate(db)
        if not db.execute('SELECT 1 FROM migrations WHERE version=6').fetchone():
            from .inference import migrate
            migrate(db)

        if not db.execute('SELECT 1 FROM migrations WHERE version=7').fetchone():
            from .assessment_store import migrate
            migrate(db)

def event(db, job_id, kind, message):
    from .evidence import redact
    db.execute("INSERT INTO events(job_id,created_at,kind,message) VALUES(?,?,?,?)",
               (job_id, time(), kind, redact(message)))

def authorization(db, ident):
    return db.execute("""SELECT a.*, p.id AS approval_id, p.kind AS approval_kind,
      p.asset AS approval_asset, p.mode AS approval_mode,
      p.config_hash AS approval_config_hash FROM authorizations a
      LEFT JOIN approvals p ON p.authorization_id=a.id AND p.kind=CASE WHEN a.mode='LAB_VERIFY' THEN 'LAB_EXECUTION' ELSE 'EXECUTION' END
      WHERE a.id=?""", (ident,)).fetchone()

def jobs():
    with connect() as db:
        from .evidence import purge
        purge(db)
        return [dict(r) for r in db.execute("SELECT * FROM jobs ORDER BY created_at DESC LIMIT 100")]

def events():
    with connect() as db:
        return [dict(r) for r in db.execute("SELECT * FROM events ORDER BY id DESC LIMIT 100")]
