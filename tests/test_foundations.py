from concurrent.futures import ThreadPoolExecutor
from time import time
import pytest
from fastapi.testclient import TestClient
from ixtli import storage, worker
from ixtli.api import app
from ixtli.policy import CONFIG_HASH

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DB", str(tmp_path / "ixtli.sqlite3"))
    with TestClient(app) as c:
        yield c

def authorized(client):
    r = client.post("/api/authorizations",json={"actor":"Test operator","accepted":True})
    assert r.status_code == 201
    return r.json()["id"]

def queued(client):
    a = authorized(client)
    r = client.post("/api/jobs",json={"authorization_id":a})
    assert r.status_code == 201
    return r.json()["id"]

def test_denial_audited(client):
    assert client.post("/api/jobs",json={}).status_code == 403
    assert client.get("/api/jobs").json() == []
    assert client.get("/api/events").json()[0]["kind"] == "DENIED"

@pytest.mark.parametrize("change", [{"asset":"other.example.test"},{"mode":"LAB_VERIFY"},{"operation":"shell"}])
def test_scope_and_catalog(client,change):
    assert client.post("/api/jobs",json={"authorization_id":authorized(client)}|change).status_code==403

def test_expired_and_changed_approval(client):
    a = authorized(client)
    with storage.connect() as db:
        db.execute("UPDATE authorizations SET expires_at=? WHERE id=?",(time()-1,a))
    assert client.post("/api/jobs",json={"authorization_id":a}).status_code==403
    a = authorized(client)
    with storage.connect() as db:
        db.execute("UPDATE authorizations SET config_hash='changed' WHERE id=?",(a,))
    assert client.post("/api/jobs",json={"authorization_id":a}).status_code==403

def test_approval_required(client):
    assert client.post("/api/authorizations",json={"actor":"x","accepted":False}).status_code==422
    assert client.post("/api/authorizations",json={"actor":" ","accepted":True}).status_code==422

def test_exclusive_and_persistent(client):
    ident = queued(client)
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(lambda _:worker.process_one(),range(4)))
    jobs=client.get("/api/jobs").json()
    assert jobs[0]["state"]=="COMPLETED"
    assert jobs[0]["attempts"]==1
    storage.initialize()
    with storage.connect() as db:
        assert db.execute("SELECT COUNT(*) FROM evidence WHERE job_id=?",(ident,)).fetchone()[0]==1
        assert db.execute("SELECT COUNT(*) FROM events WHERE kind='COMPLETED'").fetchone()[0]==1

def test_cancel(client):
    ident=queued(client)
    assert client.post("/api/jobs/"+ident+"/cancel").status_code==200
    assert worker.process_one() is False
    assert client.get("/api/jobs").json()[0]["state"]=="CANCELLED"

def test_worker_rechecks(client):
    ident=queued(client)
    with storage.connect() as db:
        db.execute("UPDATE authorizations SET expires_at=?",(time()-1,))
    worker.process_one()
    assert client.get("/api/jobs").json()[0]["state"]=="BLOCKED"

def test_recover_expired_lease(client):
    ident=queued(client)
    with storage.connect() as db:
        db.execute("UPDATE jobs SET state='RUNNING',lease_until=?,attempts=1 WHERE id=?",(time()-1,ident))
    worker.process_one()
    assert client.get("/api/jobs").json()[0]["state"]=="COMPLETED"

def test_cross_origin(client):
    assert client.post("/api/authorizations",headers={"origin":"https://example.net"},json={"actor":"x","accepted":True}).status_code==403
    assert client.post("/api/jobs",headers={"sec-fetch-site":"cross-site"},json={}).status_code==403
    assert client.get("/api/health", headers={"host":"attacker.example"}).status_code==400

def test_unknown_fields(client):
    assert client.post("/api/jobs",json={"shell":"id"}).status_code==422

def test_stale_worker_cannot_commit(client, monkeypatch):
    ident = queued(client)
    original = worker.synthetic_fixture
    def recover(job):
        with storage.connect() as db:
            db.execute("UPDATE jobs SET lease_until=? WHERE id=?", (time()-1, ident))
        monkeypatch.setattr(worker, "synthetic_fixture", original)
        assert worker.process_one()
        return original(job)
    monkeypatch.setattr(worker, "synthetic_fixture", recover)
    worker.process_one()
    with storage.connect() as db:
        assert db.execute("SELECT attempts FROM jobs WHERE id=?", (ident,)).fetchone()[0] == 2
        assert db.execute("SELECT COUNT(*) FROM events WHERE kind='COMPLETED'").fetchone()[0] == 1

def test_cancel_during_execution(client, monkeypatch):
    ident = queued(client)
    original = worker.synthetic_fixture
    def cancel(job):
        assert client.post('/api/jobs/'+ident+'/cancel').status_code == 200
        return original(job)
    monkeypatch.setattr(worker, "synthetic_fixture", cancel)
    worker.process_one()
    with storage.connect() as db:
        assert db.execute("SELECT COUNT(*) FROM evidence").fetchone()[0] == 0
    assert client.get('/api/jobs').json()[0]['state'] == 'CANCELLED'

def test_concurrent_initialization(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, 'DB', str(tmp_path/'fresh.sqlite3'))
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(lambda _: storage.initialize(), range(4)))
    with storage.connect() as db:
        assert db.execute('SELECT COUNT(*) FROM migrations').fetchone()[0] == 7

def test_approval_expires_during_execution(client, monkeypatch):
    queued(client)
    original = worker.synthetic_fixture
    def expire(job):
        with storage.connect() as db:
            db.execute('UPDATE authorizations SET expires_at=?', (time()-1,))
        return original(job)
    monkeypatch.setattr(worker, 'synthetic_fixture', expire)
    worker.process_one()
    assert client.get('/api/jobs').json()[0]['state'] == 'BLOCKED'
    with storage.connect() as db:
        assert db.execute('SELECT COUNT(*) FROM evidence').fetchone()[0] == 0

def test_approval_entity_and_fail_closed(client):
    response = client.post('/api/authorizations',json={'actor':'Synthetic operator','accepted':True}).json()
    with storage.connect() as db:
        approval = db.execute('SELECT * FROM approvals WHERE id=?', (response['approval_id'],)).fetchone()
        assert approval['authorization_id'] == response['id']
        assert approval['actor'] == 'Synthetic operator'
        assert approval['config_hash'] == CONFIG_HASH
        db.execute('DELETE FROM approvals WHERE id=?', (response['approval_id'],))
    storage.initialize()
    assert client.post('/api/jobs',json={'authorization_id':response['id']}).status_code == 403

def test_v1_migration_preserves_consent(client):
    ident = authorized(client)
    with storage.connect() as db:
        original = dict(db.execute('SELECT * FROM authorizations WHERE id=?',(ident,)).fetchone())
        db.execute('DROP TABLE approvals')
        db.execute('DELETE FROM migrations WHERE version=2')
    storage.initialize()
    storage.initialize()
    with storage.connect() as db:
        approvals = db.execute('SELECT * FROM approvals WHERE authorization_id=?',(ident,)).fetchall()
        assert len(approvals) == 1
        assert approvals[0]['actor'] == original['actor']
        assert approvals[0]['approved_at'] == original['approved_at']
        assert approvals[0]['config_hash'] == original['config_hash']
    assert client.post('/api/jobs',json={'authorization_id':ident}).status_code == 201
