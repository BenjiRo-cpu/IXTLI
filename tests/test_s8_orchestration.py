import json
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from time import time

import pytest
from fastapi.testclient import TestClient
from ixtli import adapters, evidence, orchestration as engine, policy, storage, worker, workflow_contract as w
from ixtli.api import app


@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setattr(storage,'DB',str(tmp_path/'integration.sqlite3'))
    with TestClient(app) as c: yield c


def authorize(client,asset='demo.example.test',guided=True):
    body={'actor':'Synthetic workflow acceptance','accepted':True,'asset':asset}
    if guided: body['workflow']=w.WORKFLOW
    response=client.post('/api/authorizations',json=body)
    assert response.status_code==201
    return response.json()


def queue(client,asset='demo.example.test',scenario='positive',key='synthetic-key-1',auth=None):
    auth=auth or authorize(client,asset)
    response=client.post('/api/jobs',json={'authorization_id':auth['id'],'asset':asset,'operation':w.WORKFLOW,'scenario':scenario,'idempotency_key':key})
    assert response.status_code==201, response.text
    return response.json()['id']


def stored(ident):
    with storage.connect() as db: return dict(db.execute('SELECT * FROM jobs WHERE id=?',(ident,)).fetchone())


@pytest.mark.parametrize('asset',['demo.example.test','api.demo.example.test','192.0.2.10','repo:synthetic/demo','identity:synthetic/persona-01'])
@pytest.mark.parametrize('scenario,expected',[('positive','FOUND'),('negative','NO_SIGNAL'),('ambiguous','UNKNOWN')])
def test_guided_review_all_exact_resources_and_scenarios(client,asset,scenario,expected):
    ident=queue(client,asset,scenario)
    assert worker.process_one()
    job=stored(ident)
    assert job['state']=='COMPLETED',client.get(f'/api/jobs/{ident}/workflow').text
    result=json.loads(job['result'])
    assert result['status']==expected and result['current_posture']=='UNKNOWN' and result['inference']=='scripted-context-v1'
    assert [r['operation'] for r in result['steps']]==w.plan_for(asset)
    detail=client.get(f'/api/jobs/{ident}/workflow').json()
    assert detail['phase']=='FINALIZE'
    assert detail['tools_reserved']==detail['providers_reserved']==len(w.plan_for(asset))
    assert detail['steps_reserved']==2*len(w.plan_for(asset))
    assert detail['tokens_reserved']==2048*len(w.plan_for(asset))
    assert detail['cost_reserved']==4096*len(w.plan_for(asset))
    assert len(detail['decisions'])==len(w.plan_for(asset))
    assert all(s['state']=='COMPLETED' and s['result'] for s in detail['steps'])
    assert all(r['state']=='CONSUMED' for r in detail['reservations'])
    assert 'idempotency_key' not in detail
    storage.initialize()
    assert stored(ident)==job
    with storage.connect() as db:
        dump='\n'.join(db.iterdump())
        assert 'IXTLI_SYNTHETIC_KEY_' not in dump and 'example-only' not in dump
        assert not db.execute('PRAGMA foreign_key_check').fetchall()


def test_workflows_are_separate_and_individual_fingerprint_stays_compatible(client):
    h=client.get('/api/health').json()
    assert len(h['capabilities'])==6 and len(h['workflows'])==1
    plain=authorize(client,guided=False); guided=authorize(client)
    assert plain['config_hash']==policy.config_hash('PASSIVE_PROD')!=guided['config_hash']
    for auth,operation,extra in [(plain,w.WORKFLOW,{'idempotency_key':'denied-key'}),(guided,'email_posture',{})]:
        r=client.post('/api/jobs',json={'authorization_id':auth['id'],'operation':operation}|extra)
        assert r.status_code==403
    assert client.post('/api/authorizations',json={'actor':'Synthetic','accepted':True,'mode':'LAB_VERIFY','asset':'lab.example.test','workflow':w.WORKFLOW,'laboratory_accepted':True}).status_code==403


def test_idempotency_reuses_only_identical_valid_request(client):
    auth=authorize(client); ident=queue(client,auth=auth)
    assert queue(client,auth=auth)==ident
    bad={'authorization_id':auth['id'],'operation':w.WORKFLOW,'idempotency_key':'synthetic-key-1','scenario':'negative'}
    assert client.post('/api/jobs',json=bad).status_code==409
    worker.process_one()
    assert queue(client,auth=auth)==ident
    with storage.connect() as db:
        assert db.execute('SELECT count(*) FROM jobs').fetchone()[0]==1
        db.execute('UPDATE authorizations SET expires_at=0')
    assert client.post('/api/jobs',json=bad|{'scenario':'positive'}).status_code==403


@pytest.mark.parametrize('change',[{'asset':'repo:synthetic/demo'},{'mode':'LAB_VERIFY'},{'operation':'shell'},{'asset':'identity:synthetic/persona-02'}])
def test_no_scope_or_operation_inheritance(client,change):
    auth=authorize(client)
    body={'authorization_id':auth['id'],'operation':w.WORKFLOW,'idempotency_key':'synthetic-key-1'}|change
    assert client.post('/api/jobs',json=body).status_code in (403,422)
    assert client.get('/api/jobs').json()==[]


def test_input_has_no_free_tools_plans_or_budgets(client):
    auth=authorize(client)
    for extra in ({'plan':['shell']},{'limits':{'tools':999}},{'arguments':{'url':'https://example.test'}},{'prompt':'synthetic-private-canary'}):
        response=client.post('/api/jobs',json={'authorization_id':auth['id'],'operation':w.WORKFLOW,'idempotency_key':'synthetic-key-1'}|extra)
        assert response.status_code==422 and 'synthetic-private-canary' not in response.text
    assert client.post('/api/jobs',json={'authorization_id':auth['id'],'operation':w.WORKFLOW}).status_code==422
    assert client.get('/api/jobs/missing/workflow').status_code==404


@pytest.mark.parametrize('action',['cancel','revoke','error','lease','deadline'])
def test_changes_during_collection_do_not_commit_or_continue(client,monkeypatch,action):
    ident=queue(client); original=adapters.collect; calls=[]
    def collect(job):
        calls.append(job['operation']); raw=original(job)
        if action=='cancel': assert client.post(f'/api/jobs/{ident}/cancel').status_code==200
        with storage.connect() as db:
            if action=='revoke': db.execute('UPDATE authorizations SET expires_at=0')
            if action=='lease': db.execute('UPDATE jobs SET lease_until=0 WHERE id=?',(ident,))
            if action=='deadline': db.execute('UPDATE workflow_runs SET deadline=0')
        if action=='error': raise ValueError('secret=synthetic-private-canary')
        return raw
    monkeypatch.setattr(adapters,'collect',collect)
    worker.process_one()
    assert stored(ident)['state']=={'cancel':'CANCELLED','revoke':'BLOCKED','error':'FAILED','lease':'RUNNING','deadline':'FAILED'}[action]
    assert len(calls)==1
    with storage.connect() as db:
        assert db.execute('SELECT count(*) FROM workflow_steps WHERE result IS NOT NULL').fetchone()[0]==0
        assert 'synthetic-private-canary' not in '\n'.join(db.iterdump())


def test_two_workers_claim_only_once(client,monkeypatch):
    ident=queue(client); original=adapters.collect; calls=[]
    def collect(job): calls.append(job['operation']); return original(job)
    monkeypatch.setattr(adapters,'collect',collect)
    with ThreadPoolExecutor(2) as pool: assert sorted(pool.map(lambda _:worker.process_one(),range(2)))==[False,True]
    assert stored(ident)['state']=='COMPLETED'
    assert calls==w.plan_for('demo.example.test')


def test_recovery_skips_committed_step_and_charges_abandoned_attempt(client,monkeypatch):
    ident=queue(client); original=adapters.collect; calls=[]
    def crash(job):
        calls.append(job['operation'])
        if len(calls)==2: raise SystemExit('simulated process death')
        return original(job)
    monkeypatch.setattr(adapters,'collect',crash)
    with pytest.raises(SystemExit): worker.process_one()
    with storage.connect() as db:
        assert db.execute("SELECT count(*) FROM workflow_steps WHERE state='COMPLETED'").fetchone()[0]==1
        db.execute('UPDATE jobs SET lease_until=0 WHERE id=?',(ident,))
    monkeypatch.setattr(adapters,'collect',lambda job:(calls.append(job['operation']) or original(job)))
    worker.process_one()
    assert stored(ident)['state']=='COMPLETED'
    assert calls.count('asset_discovery')==1 and calls.count('certificate_evidence')==2
    detail=client.get(f'/api/jobs/{ident}/workflow').json()
    assert detail['tools_reserved']==5
    assert sum(r['state']=='RESERVED' for r in detail['reservations'])==1


def test_stale_claim_cannot_persist_after_recovery(client,monkeypatch):
    ident=queue(client); original=adapters.collect; first=True
    def recover_inside(job):
        nonlocal first
        raw=original(job)
        if first:
            first=False
            with storage.connect() as db: db.execute('UPDATE jobs SET lease_until=0 WHERE id=?',(ident,))
            assert worker.process_one()
        return raw
    monkeypatch.setattr(adapters,'collect',recover_inside)
    worker.process_one()
    assert stored(ident)['state']=='COMPLETED' and stored(ident)['attempts']==2
    detail=client.get(f'/api/jobs/{ident}/workflow').json()
    assert detail['tools_reserved']==5 and all(s['claim_attempt']==2 for s in detail['steps'])
    with storage.connect() as db:
        assert db.execute("SELECT count(*) FROM events WHERE job_id=? AND kind='COMPLETED'",(ident,)).fetchone()[0]==1


@pytest.mark.parametrize('change',["UPDATE workflow_runs SET plan='[\"shell\"]'","UPDATE workflow_runs SET plan_digest='bad'","UPDATE workflow_runs SET version='unknown'","UPDATE workflow_steps SET operation='shell'","UPDATE workflow_runs SET deadline=0","UPDATE workflow_runs SET deadline=deadline+600","UPDATE workflow_runs SET last_seen_at=last_seen_at+600"])
def test_invalid_plan_dates_or_versions_fail_before_dispatch(client,monkeypatch,change):
    ident=queue(client)
    with storage.connect() as db: db.execute(change)
    monkeypatch.setattr(adapters,'collect',lambda _:pytest.fail('invalid workflow dispatched'))
    worker.process_one()
    assert stored(ident)['state']=='FAILED'


def test_tool_limit_stops_before_additional_call(client,monkeypatch):
    monkeypatch.setattr(w,'LIMITS',replace(w.LIMITS,tools=1))
    ident=queue(client); worker.process_one()
    assert stored(ident)['state']=='FAILED'
    detail=client.get(f'/api/jobs/{ident}/workflow').json()
    assert detail['reason']=='BUDGET_OR_RESERVATION' and detail['tools_reserved']==1
    assert sum(s['state']=='COMPLETED' for s in detail['steps'])==1


def test_purge_clears_step_evidence_and_derived_summary(client):
    ident=queue(client); worker.process_one()
    with storage.connect() as db:
        db.execute('UPDATE workflow_steps SET expires_at=0')
        evidence.purge(db)
        assert not db.execute('SELECT result FROM jobs WHERE id=?',(ident,)).fetchone()[0]
        assert all(not row[0] for row in db.execute('SELECT result FROM workflow_steps'))
    assert client.get(f'/api/jobs/{ident}/workflow').json()['phase']=='FINALIZE'


def test_atomic_idempotency_under_concurrent_requests(client):
    auth=authorize(client)
    with ThreadPoolExecutor(2) as pool:
        results=list(pool.map(lambda _:queue(client,auth=auth),range(2)))
    assert len(set(results))==1
    with storage.connect() as db:
        assert db.execute('SELECT count(*) FROM jobs').fetchone()[0]==1
        assert db.execute('SELECT idempotency_key FROM workflow_runs').fetchone()[0]!='synthetic-key-1'


def test_monotonic_timeout_blocks_commit_after_collection(client,monkeypatch):
    ident=queue(client); original=adapters.collect
    def collect(job):
        raw=original(job)
        monkeypatch.setattr(engine,'monotonic',lambda:float('inf'))
        return raw
    monkeypatch.setattr(adapters,'collect',collect)
    worker.process_one()
    assert stored(ident)['state']=='FAILED'
    assert client.get(f'/api/jobs/{ident}/workflow').json()['reason']=='TIME_LIMIT_OR_CLOCK'


def test_recovery_limit_and_terminal_cancellation_never_continue(client,monkeypatch):
    ident=queue(client)
    with storage.connect() as db: db.execute('UPDATE jobs SET attempts=3 WHERE id=?',(ident,))
    monkeypatch.setattr(adapters,'collect',lambda _:pytest.fail('terminal work executed'))
    worker.process_one()
    assert stored(ident)['state']=='FAILED'
    assert client.get(f'/api/jobs/{ident}/workflow').json()['reason']=='RECOVERY_LIMIT'
    ident=queue(client,key='second-synthetic-key')
    assert client.post(f'/api/jobs/{ident}/cancel').status_code==200
    assert worker.process_one() is False
    assert client.post(f'/api/jobs/{ident}/cancel').status_code==409


def test_corrupted_committed_evidence_is_not_promoted_to_summary(client,monkeypatch):
    ident=queue(client); original=adapters.collect; calls=0
    def collect(job):
        nonlocal calls
        calls+=1
        if calls==2: raise SystemExit('simulated crash')
        return original(job)
    monkeypatch.setattr(adapters,'collect',collect)
    with pytest.raises(SystemExit): worker.process_one()
    with storage.connect() as db:
        db.execute("UPDATE workflow_steps SET result='[]' WHERE state='COMPLETED'")
        db.execute('UPDATE jobs SET lease_until=0 WHERE id=?',(ident,))
    monkeypatch.setattr(adapters,'collect',original)
    worker.process_one()
    assert stored(ident)['state']=='FAILED' and stored(ident)['result'] is None
    assert client.get(f'/api/jobs/{ident}/workflow').json()['reason']=='EVIDENCE_CONTRACT'
