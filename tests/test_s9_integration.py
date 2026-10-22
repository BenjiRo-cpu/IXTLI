import hashlib
import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from time import time

import pytest
from ixtli import assessment_store as s, catalog, evidence, policy, storage, worker
from test_s9_persistence import client
from test_s8_orchestration import authorize, queue, stored


def enqueue(client, operation='email_posture', asset='demo.example.test', scenario='positive'):
    auth = authorize(client, asset, guided=operation=='guided_review')
    body = {'authorization_id':auth['id'],'asset':asset,'operation':operation,'scenario':scenario}
    if operation=='guided_review': body['idempotency_key']='s9-integration-unique-key'
    response = client.post('/api/jobs',json=body)
    assert response.status_code==201, response.text
    return response.json()['id'], body


def get(client, ident):
    response = client.get(f'/api/jobs/{ident}/assessment')
    assert response.status_code == 200
    return response.json()


@pytest.mark.parametrize('operation',catalog.OPERATIONS)
@pytest.mark.parametrize('scenario,conclusion',[('positive','FOUND'),('negative','NO_SIGNAL'),('ambiguous','UNKNOWN')])
def test_all_individual_capabilities(client,operation,scenario,conclusion):
    asset=catalog.CATALOG[operation]['assets'][0]
    ident,_=enqueue(client,operation,asset,scenario)
    assert get(client,ident)['reason']=='NOT_RECORDED'
    worker.process_one()
    result=get(client,ident)
    assert result['availability']=='AVAILABLE',result
    value=result['assessment']['assessment']
    assert len(value['findings'])==1 and value['findings'][0]['conclusion']==conclusion
    ref=value['findings'][0]['references'][0]
    assert ref['observation_index'] is None and ref['ordinal'] is None and ref['kind']=='INDIVIDUAL'
    assert value['current_posture']=='UNKNOWN' and value['business_criticality'] is None
    assert result['assessment']['summary']['recommendations']==[]
    assert all(value['findings'][0]['components'][k] is None for k in ('confidence','severity','exposure','technical_priority'))
    with storage.connect() as db:
        before=dict(db.execute('SELECT * FROM assessments').fetchone())
        assert not any(token in before['payload'] for token in ('IXTLI_SYNTHETIC_KEY_', 'example-only','projection_hmac','dedup_hmac'))
    storage.initialize()
    assert get(client,ident)==result
    with storage.connect() as db: assert dict(db.execute('SELECT * FROM assessments').fetchone())==before


@pytest.mark.parametrize('asset',catalog.ASSETS)
@pytest.mark.parametrize('scenario',['positive','negative','ambiguous'])
def test_all_guided_resources(client,asset,scenario):
    ident,body=enqueue(client,'guided_review',asset,scenario)
    worker.process_one()
    out=get(client,ident)
    assert out['availability']=='AVAILABLE',out
    from ixtli.workflow_contract import plan_for
    findings=out['assessment']['assessment']['findings']
    assert [f['references'][0]['operation'] for f in findings]==plan_for(asset)
    assert [f['references'][0]['ordinal'] for f in findings]==list(range(len(findings)))
    assert all(f['references'][0]['kind']=='GUIDED' for f in findings)
    assert client.post('/api/jobs',json=body).json()['id']==ident
    worker.process_one()
    with storage.connect() as db: assert db.execute('SELECT COUNT(*) FROM assessments').fetchone()[0]==1


def test_descriptor_in_consent_but_lab_unchanged(client):
    descriptor=client.get('/api/health').json()['assessment']
    assert descriptor==s.descriptor()
    assert not any(descriptor[k] for k in ('confidence_enabled','numeric_rubric_enabled','final_validated'))
    old=hashlib.sha256(json.dumps({'asset':policy.ASSET,'operations':[policy.OPERATION,*catalog.OPERATIONS],
        'mode':policy.MODE,'fixture_version':3,'catalog_version':catalog.CATALOG_VERSION,
        'contracts':catalog.authorization_catalog()},sort_keys=True).encode()).hexdigest()
    ident,body=enqueue(client)
    with storage.connect() as db:
        db.execute('UPDATE authorizations SET config_hash=?',(old,))
        db.execute('UPDATE approvals SET config_hash=?',(old,))
    assert client.post('/api/jobs',json=body).status_code==403
    worker.process_one()
    assert stored(ident)['state']=='BLOCKED'
    assert policy.config_hash('LAB_VERIFY')==hashlib.sha256(b'lab.example.test|LAB_VERIFY|fixture_lab|/lab/fixture.sock|v1').hexdigest()


@pytest.mark.parametrize('operation',['email_posture','guided_review'])
@pytest.mark.parametrize('action',['cancel','revoke','lease','fence','deadline'])
def test_no_derived_commit_after_guard_changes(client,monkeypatch,operation,action):
    ident,_=enqueue(client,operation)
    original=s.persist
    def intercepted(db,job,now=None):
        original(db,job,now)
        if action=='cancel': db.execute("UPDATE jobs SET state='CANCELLED' WHERE id=?",(ident,))
        if action=='revoke': db.execute('UPDATE authorizations SET expires_at=0')
        if action=='lease': db.execute('UPDATE jobs SET lease_until=0')
        if action=='fence': db.execute('UPDATE jobs SET attempts=attempts+1')
        if action=='deadline':
            if operation=='guided_review': db.execute('UPDATE workflow_runs SET deadline=0')
            else: db.execute('UPDATE jobs SET lease_until=0')
    monkeypatch.setattr(s,'persist',intercepted)
    worker.process_one()
    assert stored(ident)['state']!='COMPLETED'
    with storage.connect() as db:
        assert not db.execute('SELECT * FROM assessments').fetchall()
        if operation!='guided_review': assert not db.execute('SELECT * FROM evidence').fetchall()


@pytest.mark.parametrize('operation',['email_posture','guided_review'])
def test_pure_derivation_failure_preserves_valid_evidence(client,monkeypatch,operation):
    ident,_=enqueue(client,operation)
    def fail(*_): raise RuntimeError('private-derivation-canary')
    monkeypatch.setattr(s,'build',fail)
    worker.process_one()
    assert stored(ident)['state']=='COMPLETED'
    assert get(client,ident)['reason']=='DERIVATION_UNAVAILABLE'
    with storage.connect() as db:
        dump='\n'.join(db.iterdump())
        assert 'private-derivation-canary' not in dump
        if operation!='guided_review': assert db.execute('SELECT COUNT(*) FROM evidence').fetchone()[0]==1
        else: assert db.execute("SELECT COUNT(*) FROM workflow_steps WHERE result IS NOT NULL").fetchone()[0]==4


@pytest.mark.parametrize('operation',['email_posture','guided_review'])
def test_sqlite_failure_rolls_back_completion_then_recovers(client,monkeypatch,operation):
    ident,_=enqueue(client,operation)
    with storage.connect() as db:
        db.execute("CREATE TRIGGER reject_assessment BEFORE INSERT ON assessments BEGIN SELECT RAISE(ABORT,'synthetic database interruption'); END")
    with pytest.raises(sqlite3.DatabaseError): worker.process_one()
    assert stored(ident)['state']=='RUNNING'
    with storage.connect() as db:
        assert not db.execute('SELECT * FROM assessments').fetchall()
        db.execute('DROP TRIGGER reject_assessment')
        db.execute('UPDATE jobs SET lease_until=0')
    worker.process_one()
    assert stored(ident)['state']=='COMPLETED'
    assert get(client,ident)['availability']=='AVAILABLE'
    with storage.connect() as db: assert db.execute('SELECT COUNT(*) FROM assessments').fetchone()[0]==1


def test_two_workers_commit_one_derivative(client):
    ident,_=enqueue(client)
    with ThreadPoolExecutor(2) as pool: list(pool.map(lambda _:worker.process_one(),range(2)))
    assert get(client,ident)['availability']=='AVAILABLE'
    with storage.connect() as db: assert db.execute('SELECT COUNT(*) FROM assessments').fetchone()[0]==1


def test_get_is_read_only_and_never_rebuilds(client,monkeypatch):
    ident,_=enqueue(client); worker.process_one()
    monkeypatch.setattr(s,'build',lambda *_:pytest.fail('GET must not derive'))
    monkeypatch.setattr(s,'rank_assessment',lambda *_:pytest.fail('GET must not rank'))
    with storage.connect() as db:
        db.execute('PRAGMA query_only=ON')
        changes=db.total_changes
        assert s.read(db,ident)['availability']=='AVAILABLE'
        assert db.total_changes==changes
    with storage.connect() as db: db.execute('DELETE FROM assessments')
    assert get(client,ident)['reason']=='NOT_RECORDED'
    with storage.connect() as db: assert db.execute('SELECT COUNT(*) FROM assessments').fetchone()[0]==0
    assert client.get('/api/jobs/missing/assessment').status_code==404
    assert client.get('/api/jobs/'+'a'*65+'/assessment').status_code==404


def test_legacy_and_lab_are_not_applicable(client,monkeypatch):
    ident,_=enqueue(client,'fixture_certificate')
    worker.process_one()
    assert get(client,ident)['reason']=='OPERATION_NOT_SUPPORTED'
    monkeypatch.setenv('IXTLI_LAB_ENABLED','1')
    auth=client.post('/api/authorizations',json={'actor':'Synthetic','accepted':True,'asset':'lab.example.test',
        'mode':'LAB_VERIFY','laboratory_accepted':True}).json()
    response=client.post('/api/jobs',json={'authorization_id':auth['id'],'asset':'lab.example.test','mode':'LAB_VERIFY','operation':'fixture_lab'})
    assert response.status_code==201
    assert get(client,response.json()['id'])['availability']=='NOT_APPLICABLE'
    with storage.connect() as db: assert db.execute('SELECT COUNT(*) FROM assessments').fetchone()[0]==0


def test_worker_purges_evidence_and_derived_in_same_transaction(client):
    ident,_=enqueue(client); worker.process_one()
    with storage.connect() as db:
        expiry=db.execute('SELECT expires_at FROM assessments').fetchone()[0]
        evidence.purge(db,expiry+1)
        assert db.execute('SELECT payload FROM assessments').fetchone()[0] is None
        assert db.execute('SELECT result FROM jobs').fetchone()[0] is None
        assert db.execute('SELECT COUNT(*) FROM evidence').fetchone()[0]==0


@pytest.mark.parametrize('column',['reference_at','expires_at','created_at'])
def test_malformed_row_metadata_is_neutral(client,column):
    ident,_=enqueue(client); worker.process_one()
    with storage.connect() as db: db.execute('UPDATE assessments SET '+column+"='invalid'")
    assert get(client,ident)['reason']=='RECORD_UNVERIFIABLE'
