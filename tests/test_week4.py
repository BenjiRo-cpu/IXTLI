import json
from time import time
import pytest
from fastapi.testclient import TestClient
from ixtli import evidence, storage, worker, lab
from ixtli.api import app
from ixtli.policy import config_hash

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, 'DB', str(tmp_path/'s4.sqlite3'))
    with TestClient(app) as c:
        yield c

def authorize(c, mode='PASSIVE_PROD', **kwargs):
    body = {'actor':'Synthetic operator','accepted':True}
    if mode == 'LAB_VERIFY':
        body.update(mode=mode, asset=lab.ASSET, laboratory_accepted=True)
    return c.post('/api/authorizations', json=body|kwargs)

def queue(c, a, mode='PASSIVE_PROD'):
    body = {'authorization_id':a}
    if mode == 'LAB_VERIFY':
        body.update(mode=mode,asset=lab.ASSET,operation='fixture_lab')
    return c.post('/api/jobs',json=body)

def raw(job):
    return {'asset':job['asset'], 'source':'isolated-lab-v1','observed_at':'2026-09-01T00:00:00Z','synthetic':True}

def test_lab_disabled_and_explicit_consent(client, monkeypatch):
    assert authorize(client,'LAB_VERIFY').status_code == 403
    monkeypatch.setenv('IXTLI_LAB_ENABLED','1')
    assert authorize(client,'LAB_VERIFY',laboratory_accepted=False).status_code == 403
    assert authorize(client,'LAB_VERIFY',asset='demo.example.test').status_code == 403
    passive=authorize(client).json()['id']
    assert queue(client,passive,'LAB_VERIFY').status_code == 403

def test_lab_independent_execution_and_no_mode_switch(client, monkeypatch):
    monkeypatch.setenv('IXTLI_LAB_ENABLED','1')
    a=authorize(client,'LAB_VERIFY').json()['id']
    assert queue(client,a).status_code == 403
    r=queue(client,a,'LAB_VERIFY')
    assert r.status_code == 201
    monkeypatch.setattr(lab,'collect',raw)
    worker.process_one()
    result=next(j for j in client.get('/api/jobs').json() if j['id']==r.json()['id'])
    assert result['state']=='COMPLETED'
    assert json.loads(result['result'])['mode']=='LAB_VERIFY'
    with storage.connect() as db:
        assert db.execute('SELECT kind FROM approvals WHERE authorization_id=?',(a,)).fetchone()[0]=='LAB_EXECUTION'

def test_lab_approval_removed_after_queue(client, monkeypatch):
    monkeypatch.setenv('IXTLI_LAB_ENABLED','1')
    a=authorize(client,'LAB_VERIFY').json()['id']
    queue(client,a,'LAB_VERIFY')
    with storage.connect() as db:
        db.execute('DELETE FROM approvals WHERE authorization_id=?',(a,))
    monkeypatch.setattr(lab,'collect',lambda _:pytest.fail('should not execute'))
    worker.process_one()
    assert client.get('/api/jobs').json()[0]['state']=='BLOCKED'

@pytest.mark.parametrize('asset',['child.demo.example.test','192.0.2.1','https://github.com/example/repo'])
def test_no_inherited_assets(client,asset):
    a=authorize(client).json()['id']
    assert client.post('/api/jobs',json={'authorization_id':a,'asset':asset}).status_code==403

def test_allowlist_redaction_all_storage_and_errors(client,monkeypatch):
    canary='synthetic-canary-48195'
    a=authorize(client,actor='token='+canary).json()['id']
    queue(client,a)
    original=worker.synthetic_fixture
    monkeypatch.setattr(worker,'synthetic_fixture', lambda j: original(j)|{'password':canary,'finding':'token='+canary,'raw':canary})
    worker.process_one()
    bad=client.post('/api/jobs',json={'token':canary})
    assert bad.status_code==422 and canary not in bad.text
    with storage.connect() as db:
        assert canary not in '\n'.join(db.iterdump())
    assert canary not in client.get('/api/jobs').text+client.get('/api/events').text

def test_hmac_dedup_scope_and_rotation(tmp_path,monkeypatch):
    j={'asset':'demo.example.test','mode':'PASSIVE_PROD'}
    r=raw(j)
    a=evidence.normalize(r,j,now=time())
    b=evidence.normalize(r,j,now=time()+1)
    assert a['dedup_hmac']==b['dedup_hmac']
    c=evidence.normalize(r,j|{'mode':'LAB_VERIFY'})
    assert c['dedup_hmac']!=a['dedup_hmac']
    p=tmp_path/'rotated'; p.write_bytes(b'x'*32)
    monkeypatch.setenv('IXTLI_HMAC_KEY_FILE',str(p))
    d=evidence.normalize(r,j)
    assert d['hmac_key_id']!=a['hmac_key_id'] and d['dedup_hmac']!=a['dedup_hmac']

def test_missing_key_fails_without_secret_error(client,monkeypatch):
    a=authorize(client).json()['id']; queue(client,a)
    monkeypatch.delenv('IXTLI_HMAC_KEY_FILE')
    worker.process_one()
    assert client.get('/api/jobs').json()[0]['state']=='FAILED'
    with storage.connect() as db:
        assert db.execute('SELECT COUNT(*) FROM evidence').fetchone()[0]==0

def test_retention_removes_both_payload_copies(client):
    a=authorize(client).json()['id']; queue(client,a); worker.process_one()
    with storage.connect() as db:
        db.execute('UPDATE evidence SET expires_at=?',(time()-1,))
    assert client.get('/api/jobs').json()[0]['result'] is None
    with storage.connect() as db:
        assert db.execute('SELECT COUNT(*) FROM evidence').fetchone()[0]==0
        assert db.execute("SELECT COUNT(*) FROM events WHERE kind='COMPLETED'").fetchone()[0]==1

def test_duplicate_evidence_links_canonical_job(client):
    a=authorize(client).json()['id']
    first=queue(client,a).json()['id']; worker.process_one()
    second=queue(client,a).json()['id']; worker.process_one()
    with storage.connect() as db:
        one=json.loads(db.execute('SELECT payload FROM evidence WHERE job_id=?',(first,)).fetchone()[0])
        two=json.loads(db.execute('SELECT payload FROM evidence WHERE job_id=?',(second,)).fetchone()[0])
        assert one['duplicate_of'] is None and two['duplicate_of']==first
        assert one['dedup_hmac']==two['dedup_hmac']

def test_v2_migration_preserves_consent_and_sanitizes_payload(client):
    a=authorize(client).json()['id']; ident=queue(client,a).json()['id']; worker.process_one()
    with storage.connect() as db:
        approval=dict(db.execute('SELECT * FROM approvals WHERE authorization_id=?',(a,)).fetchone())
        db.execute('DELETE FROM migrations WHERE version=3')
        for column in ('expires_at','dedup_hmac','hmac_key_id'):
            db.execute('ALTER TABLE evidence DROP COLUMN '+column)
        db.execute('UPDATE evidence SET payload=?', ('{"secret":"synthetic-migration-canary"}',))
        db.execute('UPDATE jobs SET result=?', ('synthetic-migration-canary',))
    storage.initialize(); storage.initialize()
    with storage.connect() as db:
        assert dict(db.execute('SELECT * FROM approvals WHERE authorization_id=?',(a,)).fetchone())==approval
        assert 'synthetic-migration-canary' not in '\n'.join(db.iterdump())
        assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
        assert db.execute('PRAGMA foreign_key_check').fetchall()==[]

@pytest.mark.parametrize('change',[{'synthetic':False},{'source':'unknown'},{'observed_at':'2099-01-01T00:00:00Z'},{'asset':'other.example.test'}])
def test_invalid_evidence_contract(change):
    j={'asset':'demo.example.test','mode':'PASSIVE_PROD'}
    with pytest.raises(ValueError):
        evidence.normalize(raw(j)|change,j)

def test_lab_transport_rejects_other_destination(monkeypatch):
    monkeypatch.setenv('IXTLI_LAB_ENABLED','1')
    with pytest.raises(ValueError):
        lab.collect({'mode':'LAB_VERIFY','asset':'elsewhere.example.test','operation':'fixture_lab'})

def test_lab_failure_does_not_fallback(client,monkeypatch):
    monkeypatch.setenv('IXTLI_LAB_ENABLED','1')
    a=authorize(client,'LAB_VERIFY').json()['id']; queue(client,a,'LAB_VERIFY')
    monkeypatch.setattr(lab,'collect', lambda j: (_ for _ in ()).throw(OSError('token=synthetic-canary')))
    monkeypatch.setattr(worker,'synthetic_fixture',lambda _:pytest.fail('fallback forbidden'))
    worker.process_one()
    assert client.get('/api/jobs').json()[0]['state']=='FAILED'
    assert 'synthetic-canary' not in client.get('/api/events').text
