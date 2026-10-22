import json
from dataclasses import replace
from time import time

import pytest
from ixtli import storage, workflow_contract as w


@pytest.fixture
def database(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, 'DB', str(tmp_path/'workflow.sqlite3'))
    storage.initialize()


def seed(ident='run'):
    now=time(); asset='demo.example.test'; plan=w.plan_for(asset)
    with storage.connect() as db:
        db.execute("INSERT INTO jobs(id,asset,operation,mode,config_hash,state,created_at,lease_until,attempts) VALUES(?,?,?,?,?,'RUNNING',?,?,1)",
            (ident,asset,w.WORKFLOW,'PASSIVE_PROD','synthetic',now,now+30))
        db.execute('''INSERT INTO workflow_runs(job_id,idempotency_key,request_digest,plan,plan_digest,version,phase,created_at,deadline,last_seen_at)
            VALUES(?,?,?,?,?,?, 'OBSERVE',?,?,?)''', (ident,ident,'synthetic',json.dumps(plan),w.plan_digest(asset,'positive',plan),w.VERSION,now,now+60,now))


@pytest.mark.parametrize('asset,count', [('demo.example.test',4),('api.demo.example.test',4),('192.0.2.10',3),('repo:synthetic/demo',2),('identity:synthetic/persona-01',1)])
def test_closed_exact_plans(asset,count):
    plan=w.plan_for(asset); assert len(plan)==count
    digest=w.plan_digest(asset,'positive',plan)
    w.validate_plan(asset,'positive',plan,digest)
    with pytest.raises(ValueError): w.validate_plan(asset,'positive',plan+['shell'],digest)
    with pytest.raises(ValueError): w.validate_plan(asset,'negative',plan,digest)


@pytest.mark.parametrize('asset',['lab.example.test','other.example.test','repo:synthetic/other','identity:synthetic/persona-02'])
def test_unregistered_resources_cannot_be_planned(asset):
    with pytest.raises(ValueError): w.plan_for(asset)


def test_v5_migration_is_transactional_and_preserves_v4(database,monkeypatch):
    with storage.connect() as db:
        for table in ('assessments','inference_decisions','workflow_reservations','workflow_steps','workflow_runs'): db.execute('DROP TABLE '+table)
        db.execute('DELETE FROM migrations WHERE version>=5')
        db.execute("INSERT INTO jobs(id,asset,operation,mode,config_hash,state,created_at,result) VALUES('historic','demo.example.test','fixture_certificate','PASSIVE_PROD','old','COMPLETED',1,'historic safe result')")
        before=[tuple(r) for r in db.execute('SELECT * FROM jobs')]
    original=w.migrate
    def interrupted(db): original(db); raise RuntimeError('synthetic migration interruption')
    monkeypatch.setattr(w,'migrate',interrupted)
    with pytest.raises(RuntimeError): storage.initialize()
    with storage.connect() as db:
        assert not db.execute("SELECT name FROM sqlite_master WHERE name LIKE 'workflow_%'").fetchall()
        assert [r[0] for r in db.execute('SELECT version FROM migrations')]==[1,2,3,4]
        assert [tuple(r) for r in db.execute('SELECT * FROM jobs')]==before
    monkeypatch.setattr(w,'migrate',original); storage.initialize(); storage.initialize()
    with storage.connect() as db:
        assert [r[0] for r in db.execute('SELECT version FROM migrations')]==[1,2,3,4,5,6,7]
        assert [tuple(r) for r in db.execute('SELECT * FROM jobs')]==before
        assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
        assert not db.execute('PRAGMA foreign_key_check').fetchall()


@pytest.mark.parametrize('limit,kind,tokens,cost', [('steps','tool',0,0),('tools','tool',0,0),('providers','provider',0,0),('tokens','provider',1,0),('cost_micro_usd','provider',0,1)])
def test_each_limit_fails_closed_atomically(database,monkeypatch,limit,kind,tokens,cost):
    monkeypatch.setattr(w,'LIMITS',replace(w.LIMITS,**{limit:0})); seed()
    with pytest.raises(ValueError,match='Presupuesto agotado'):
        with storage.connect() as db:
            db.execute('BEGIN IMMEDIATE'); w.reserve(db,'run','reservation',kind,0,1,tokens=tokens,cost_micro_usd=cost)
    with storage.connect() as db:
        assert db.execute('SELECT count(*) FROM workflow_reservations').fetchone()[0]==0
        assert db.execute('SELECT steps_reserved FROM workflow_runs').fetchone()[0]==0


def test_duplicate_reservation_cannot_spend_twice_or_change_estimate(database):
    seed()
    with storage.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        assert w.reserve(db,'run','one','provider',0,1,tokens=100,cost_micro_usd=200)
        assert not w.reserve(db,'run','one','provider',0,1,tokens=100,cost_micro_usd=200)
        with pytest.raises(ValueError): w.reserve(db,'run','one','provider',0,1,tokens=101,cost_micro_usd=200)
        row=db.execute('SELECT * FROM workflow_runs').fetchone()
        assert (row['steps_reserved'],row['providers_reserved'],row['tokens_reserved'],row['cost_reserved'])==(1,1,100,200)


@pytest.mark.parametrize('tokens,cost', [(None,0),(0,None),(True,0),(-1,0),(0,-1),(1.5,0),(0,float('inf'))])
def test_unknown_or_invalid_estimates_never_reserve(database,tokens,cost):
    seed()
    with storage.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        with pytest.raises(ValueError): w.reserve(db,'run','bad','provider',0,1,tokens=tokens,cost_micro_usd=cost)
        assert db.execute('SELECT count(*) FROM workflow_reservations').fetchone()[0]==0


@pytest.mark.parametrize('change', ["UPDATE jobs SET state='CANCELLED'",'UPDATE jobs SET attempts=2','UPDATE jobs SET lease_until=0','UPDATE workflow_runs SET deadline=0','UPDATE workflow_runs SET last_seen_at=9999999999'])
def test_inactive_claim_or_clock_regression_cannot_reserve(database,change):
    seed()
    with storage.connect() as db:
        db.execute('BEGIN IMMEDIATE'); db.execute(change)
        with pytest.raises(ValueError): w.reserve(db,'run','bad','tool',0,1,tokens=0,cost_micro_usd=0)


def test_reservations_at_exact_token_and_cost_boundary(database):
    seed()
    with storage.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        for index in range(2):
            w.reserve(db,'run',str(index),'provider',0,1,tokens=4096,cost_micro_usd=25000)
        for tokens,cost in [(1,0),(0,1)]:
            with pytest.raises(ValueError): w.reserve(db,'run','overflow','provider',0,1,tokens=tokens,cost_micro_usd=cost)
        row=db.execute('SELECT * FROM workflow_runs').fetchone()
        assert row['tokens_reserved']==8192 and row['cost_reserved']==50000


def test_concurrent_reservations_cannot_overdraw(database):
    from concurrent.futures import ThreadPoolExecutor
    seed()
    def attempt(index):
        try:
            with storage.connect() as db:
                db.execute('BEGIN IMMEDIATE')
                return w.reserve(db,'run',str(index),'tool',0,1,tokens=0,cost_micro_usd=0)
        except ValueError: return False
    with ThreadPoolExecutor(8) as pool: assert sum(pool.map(attempt,range(10)))==6
    with storage.connect() as db:
        assert db.execute('SELECT tools_reserved FROM workflow_runs').fetchone()[0]==6
        assert db.execute('SELECT count(*) FROM workflow_reservations').fetchone()[0]==6
