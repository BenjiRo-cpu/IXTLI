import json
from dataclasses import replace

import pytest
from ixtli import inference as i, storage, worker, workflow_contract as w
from test_s8_orchestration import client, queue, stored


@pytest.mark.parametrize('action',['cancel','revoke','error','timeout','lease','malformed','scope'])
def test_inference_changes_cannot_promote_or_dispatch_next(client,monkeypatch,action):
    ident=queue(client); original=i.ScriptedProvider.infer; calls=[]
    def infer(self,ctx):
        calls.append(ctx)
        with storage.connect() as db:
            row=db.execute("SELECT * FROM workflow_reservations WHERE kind='provider'").fetchone()
            assert row['state']=='RESERVED' and row['tokens']==2048 and row['cost_micro_usd']==4096
            if action=='revoke': db.execute('UPDATE authorizations SET expires_at=0')
            if action=='lease': db.execute('UPDATE jobs SET lease_until=0')
        if action=='cancel': assert client.post(f'/api/jobs/{ident}/cancel').status_code==200
        if action=='error': raise ValueError('private-canary')
        if action=='timeout': raise TimeoutError('private-canary')
        if action=='malformed': return {'raw':'private-canary'}
        response=original(self,ctx)
        if action=='scope': response['proposal']['asset']='foreign.test'
        return response
    monkeypatch.setattr(i.ScriptedProvider,'infer',infer)
    worker.process_one()
    assert stored(ident)['state']=={'cancel':'CANCELLED','revoke':'BLOCKED','lease':'RUNNING'}.get(action,'FAILED')
    assert len(calls)==1
    with storage.connect() as db:
        assert db.execute('SELECT count(*) FROM inference_decisions').fetchone()[0]==0
        assert db.execute("SELECT count(*) FROM workflow_steps WHERE state='COMPLETED'").fetchone()[0]==1
        assert 'private-canary' not in '\n'.join(db.iterdump())


@pytest.mark.parametrize('limit,value',[('providers',0),('tokens',2047),('cost_micro_usd',4095),('steps',1)])
def test_provider_budget_stops_before_invocation(client,monkeypatch,limit,value):
    monkeypatch.setattr(w,'LIMITS',replace(w.LIMITS,**{limit:value}))
    ident=queue(client)
    monkeypatch.setattr(i.ScriptedProvider,'infer',lambda *_:pytest.fail('unreserved inference'))
    worker.process_one()
    assert stored(ident)['state']=='FAILED'
    with storage.connect() as db:
        row=db.execute('SELECT * FROM workflow_runs').fetchone()
        assert row['providers_reserved']==row['tokens_reserved']==row['cost_reserved']==0


def test_abandoned_inference_is_charged_and_cannot_overdraw_on_recovery(client,monkeypatch):
    ident=queue(client); original=i.ScriptedProvider.infer; calls=[]
    def crash(self,ctx):
        calls.append(ctx)
        assert set(ctx)=={'asset','plan','observations'}
        assert set(ctx['observations'][0])=={'reference','operation','status'}
        raise SystemExit('synthetic crash')
    monkeypatch.setattr(i.ScriptedProvider,'infer',crash)
    with pytest.raises(SystemExit): worker.process_one()
    with storage.connect() as db: db.execute('UPDATE jobs SET lease_until=0')
    monkeypatch.setattr(i.ScriptedProvider,'infer',original)
    worker.process_one()
    assert stored(ident)['state']=='FAILED'  # Five attempts would exceed four calls.
    with storage.connect() as db:
        row=db.execute('SELECT * FROM workflow_runs').fetchone()
        assert row['providers_reserved']==4 and row['tokens_reserved']==8192
        assert db.execute("SELECT count(*) FROM workflow_reservations WHERE kind='provider' AND state='RESERVED'").fetchone()[0]==1
        assert db.execute('SELECT count(*) FROM inference_decisions').fetchone()[0]==3


def test_committed_decisions_are_reused_after_tool_crash(client,monkeypatch):
    from ixtli import adapters
    ident=queue(client); original=adapters.collect; provider=i.ScriptedProvider.infer; calls=[]; tools=[]
    def infer(self,ctx): calls.append(len(ctx['observations'])); return provider(self,ctx)
    def collect(job):
        tools.append(job['operation'])
        if len(tools)==2: raise SystemExit('synthetic crash')
        return original(job)
    monkeypatch.setattr(i.ScriptedProvider,'infer',infer); monkeypatch.setattr(adapters,'collect',collect)
    with pytest.raises(SystemExit): worker.process_one()
    with storage.connect() as db: db.execute('UPDATE jobs SET lease_until=0')
    monkeypatch.setattr(adapters,'collect',original); worker.process_one()
    assert stored(ident)['state']=='COMPLETED' and calls==[1,2,3,4]
    with storage.connect() as db:
        assert db.execute('SELECT providers_reserved FROM workflow_runs').fetchone()[0]==4


def test_v6_migration_transaction_and_historical_workflow_preservation(client,monkeypatch):
    ident=queue(client); worker.process_one(); old=stored(ident)
    with storage.connect() as db:
        db.execute('DROP TABLE assessments'); db.execute('DROP TABLE inference_decisions'); db.execute('DELETE FROM migrations WHERE version>=6')
        before=[tuple(r) for r in db.execute('SELECT * FROM workflow_runs')]
    original=i.migrate
    def fail(db): original(db); raise RuntimeError('synthetic migration interruption')
    monkeypatch.setattr(i,'migrate',fail)
    with pytest.raises(RuntimeError): storage.initialize()
    with storage.connect() as db:
        assert not db.execute("SELECT name FROM sqlite_master WHERE name='inference_decisions'").fetchone()
        assert [tuple(r) for r in db.execute('SELECT * FROM workflow_runs')]==before
        assert db.execute('SELECT max(version) FROM migrations').fetchone()[0]==5
    monkeypatch.setattr(i,'migrate',original); storage.initialize(); storage.initialize()
    assert stored(ident)==old


@pytest.mark.parametrize('tamper',["UPDATE inference_decisions SET context_digest='bad'",
    "UPDATE inference_decisions SET response='{}'", "UPDATE workflow_reservations SET state='RESERVED' WHERE kind='provider'"])
def test_invalid_recovered_decision_never_authorizes_tool(client,monkeypatch,tamper):
    from ixtli import adapters
    ident=queue(client); original=adapters.collect; calls=[]
    def crash(job):
        calls.append(job['operation'])
        if len(calls)==2: raise SystemExit('synthetic crash')
        return original(job)
    monkeypatch.setattr(adapters,'collect',crash)
    with pytest.raises(SystemExit): worker.process_one()
    with storage.connect() as db:
        db.execute(tamper); db.execute('UPDATE jobs SET lease_until=0')
    monkeypatch.setattr(adapters,'collect',lambda _:pytest.fail('tampered proposal dispatched'))
    worker.process_one()
    assert stored(ident)['state']=='FAILED'


@pytest.mark.parametrize('action',['monotonic','wall','context'])
def test_time_or_evidence_change_during_inference_blocks_commit(client,monkeypatch,action):
    from ixtli import orchestration as engine
    ident=queue(client); original=i.ScriptedProvider.infer
    def infer(self,ctx):
        response=original(self,ctx)
        if action=='monotonic': monkeypatch.setattr(engine,'monotonic',lambda:float('inf'))
        with storage.connect() as db:
            if action=='wall': db.execute('UPDATE workflow_runs SET deadline=0')
            if action=='context': db.execute("UPDATE workflow_steps SET result='[]' WHERE ordinal=0")
        return response
    monkeypatch.setattr(i.ScriptedProvider,'infer',infer); worker.process_one()
    assert stored(ident)['state']=='FAILED'
    with storage.connect() as db:
        assert db.execute('SELECT count(*) FROM inference_decisions').fetchone()[0]==0


def test_stale_inference_cannot_overwrite_recovered_claim(client,monkeypatch):
    ident=queue(client,asset='identity:synthetic/persona-01'); original=i.ScriptedProvider.infer; first=True
    def infer(self,ctx):
        nonlocal first
        response=original(self,ctx)
        if first:
            first=False
            with storage.connect() as db: db.execute('UPDATE jobs SET lease_until=0')
            assert worker.process_one()
        return response
    monkeypatch.setattr(i.ScriptedProvider,'infer',infer); worker.process_one()
    assert stored(ident)['state']=='COMPLETED' and stored(ident)['attempts']==2
    with storage.connect() as db:
        assert db.execute('SELECT claim_attempt FROM inference_decisions').fetchone()[0]==2
        assert db.execute('SELECT providers_reserved FROM workflow_runs').fetchone()[0]==2
        assert db.execute("SELECT count(*) FROM events WHERE kind='COMPLETED'").fetchone()[0]==1


@pytest.mark.parametrize('change', ['configuration','unknown_estimate','usage'])
def test_unusable_provider_configuration_or_usage_fails_closed(client,monkeypatch,change):
    if change=='unknown_estimate': monkeypatch.setattr(i,'COST_RESERVATION',None)
    ident=queue(client)
    if change=='configuration': monkeypatch.setenv('IXTLI_INFERENCE_PROVIDER','bedrock')
    if change=='usage':
        original=i.ScriptedProvider.infer
        def infer(self,ctx): return original(self,ctx)|{'usage':{'input_tokens':1,'output_tokens':1,'cost_micro_usd':None}}
        monkeypatch.setattr(i.ScriptedProvider,'infer',infer)
    worker.process_one()
    assert stored(ident)['state']=='FAILED'
    with storage.connect() as db:
        assert db.execute('SELECT count(*) FROM inference_decisions').fetchone()[0]==0
        assert db.execute('SELECT providers_reserved FROM workflow_runs').fetchone()[0]==(1 if change=='usage' else 0)


def test_previous_guided_contract_requires_new_consent_without_rewriting_rows(client,monkeypatch):
    from ixtli import policy
    from test_s8_orchestration import authorize
    original=w.contract
    monkeypatch.setattr(w,'contract',lambda:original()|{'version':'guided-synthetic-v1','inference':'disabled'})
    auth=authorize(client)
    with storage.connect() as db:
        before=tuple(db.execute('SELECT * FROM authorizations WHERE id=?',(auth['id'],)).fetchone())
    monkeypatch.setattr(w,'contract',original)
    response=client.post('/api/jobs',json={'authorization_id':auth['id'],'operation':w.WORKFLOW,'idempotency_key':'stale-guided-key'})
    assert response.status_code==403
    assert policy.config_hash('PASSIVE_PROD')!='4057cceae124610dce02f4e692cbfdfd96ace45ea8911516bbb262e4bc2c8257'  # S9 descriptor requires renewed consent
    with storage.connect() as db:
        assert tuple(db.execute('SELECT * FROM authorizations WHERE id=?',(auth['id'],)).fetchone())==before


def test_provider_cannot_mutate_the_validators_context(client,monkeypatch):
    ident=queue(client); original=i.ScriptedProvider.infer
    def infer(self,ctx):
        ctx['asset']='api.demo.example.test'
        return original(self,ctx)
    monkeypatch.setattr(i.ScriptedProvider,'infer',infer); worker.process_one()
    assert stored(ident)['state']=='FAILED'
    with storage.connect() as db:
        assert db.execute('SELECT count(*) FROM inference_decisions').fetchone()[0]==0


def test_injected_converse_stub_runs_through_external_validator_and_ledger(client,monkeypatch):
    from test_s8_bedrock import Stub, connector
    stub=Stub()
    def converse(**request):
        stub.calls.append(request)
        ctx=json.loads(request['messages'][0]['content'][0]['text'])
        with storage.connect() as db:
            assert db.execute("SELECT state FROM workflow_reservations WHERE kind='provider'").fetchone()[0]=='RESERVED'
        return {'output':{'message':{'role':'assistant','content':[{'text':json.dumps(i.ScriptedProvider().infer(ctx)['proposal'])}]}},
            'stopReason':'end_turn','usage':{'inputTokens':100,'outputTokens':50,'totalTokens':150}}
    stub.converse=converse
    monkeypatch.setattr(i,'provider',lambda:connector(stub))
    ident=queue(client,asset='identity:synthetic/persona-01'); worker.process_one()
    assert stored(ident)['state']=='COMPLETED' and len(stub.calls)==1
    with storage.connect() as db:
        response=json.loads(db.execute('SELECT response FROM inference_decisions').fetchone()[0])
        assert response['usage']['cost_micro_usd']==300
