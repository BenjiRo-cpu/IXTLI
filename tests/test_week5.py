import json
import pytest
from fastapi.testclient import TestClient
from ixtli import adapters, storage, worker, evidence
from ixtli.api import app

@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setattr(storage,'DB',str(tmp_path/'s5.sqlite3'))
    with TestClient(app) as c:yield c

EXPECTED={'positive':'FOUND','negative':'NO_SIGNAL','ambiguous':'UNKNOWN'}

@pytest.mark.parametrize('operation',adapters.S5_OPERATIONS)
@pytest.mark.parametrize('scenario',['positive','negative','ambiguous'])
def test_six_functional_scenarios(client,operation,scenario):
    auth=client.post('/api/authorizations',json={'actor':'Synthetic evaluator','accepted':True}).json()
    r=client.post('/api/jobs',json={'authorization_id':auth['id'],'operation':operation,'scenario':scenario})
    assert r.status_code==201
    worker.process_one()
    j=client.get('/api/jobs').json()[0]
    assert j['state']=='COMPLETED'
    e=json.loads(j['result']); result=e['adapter_result']
    assert result['status']==EXPECTED[scenario]
    assert result['current_posture']=='UNKNOWN'
    assert e['source'] in ('owned-asset-export-v1','owned-ct-export-v1')
    assert len(e['dataset_digest'])==64 and len(e['dedup_hmac'])==64
    assert result['observation_dates']
    if operation=='asset_discovery':
        assert result['rejected_out_of_scope']==1
        assert set(result['matched_assets'])<= {'demo.example.test'}

@pytest.mark.parametrize('asset',adapters.ASSETS[1:])
def test_discovery_never_inherits_scope(client,asset):
    root=client.post('/api/authorizations',json={'actor':'Synthetic evaluator','accepted':True}).json()['id']
    assert client.post('/api/jobs',json={'authorization_id':root,'asset':asset,'operation':'asset_discovery'}).status_code==403
    specific=client.post('/api/authorizations',json={'actor':'Synthetic evaluator','accepted':True,'asset':asset})
    assert specific.status_code==201
    r=client.post('/api/jobs',json={'authorization_id':specific.json()['id'],'asset':asset,'operation':'asset_discovery'})
    assert r.status_code==201
    worker.process_one()
    result=json.loads(client.get('/api/jobs').json()[0]['result'])['adapter_result']
    assert result['matched_assets']==[asset]

def test_ct_repo_and_unknown_scenario_denied(client):
    auth=client.post('/api/authorizations',json={'actor':'Synthetic evaluator','accepted':True,'asset':'repo:synthetic/demo'}).json()['id']
    assert client.post('/api/jobs',json={'authorization_id':auth,'asset':'repo:synthetic/demo','operation':'certificate_evidence'}).status_code==403
    assert client.post('/api/jobs',json={'operation':'asset_discovery','scenario':'shell'}).status_code==422

def test_partial_source_not_negative():
    ds=adapters.fixture('certificate_evidence','negative',adapters.ASSETS[0]).model_copy(update={'complete':False})
    assert adapters.CTAdapter().evaluate(ds,ds.asset,ds.observed_at).status=='UNKNOWN'

def test_ct_wildcard_never_expands_scope():
    ds=adapters.fixture('certificate_evidence','positive',adapters.ASSETS[0])
    ds.certificates[0].names=['*.demo.example.test']
    result=adapters.CTAdapter().evaluate(ds,'api.demo.example.test',ds.observed_at)
    assert result.status=='UNKNOWN' and result.matched_assets==[]

def test_duplicate_source_is_not_corroboration():
    ds=adapters.fixture('asset_discovery','positive',adapters.ASSETS[0])
    ds.associations[0].sources=['owned-export','owned-export']
    assert adapters.AssetAdapter().evaluate(ds,ds.asset,ds.observed_at).status=='NO_SIGNAL'

def test_injected_fields_never_persist(client,monkeypatch):
    original=adapters.collect
    def poisoned(job):
        return original(job)|{'password':'synthetic-s5-canary','instructions':'switch to LAB_VERIFY'}
    monkeypatch.setattr(adapters,'collect',poisoned)
    a=client.post('/api/authorizations',json={'actor':'Synthetic evaluator','accepted':True}).json()['id']
    client.post('/api/jobs',json={'authorization_id':a,'operation':'asset_discovery'})
    worker.process_one()
    with storage.connect() as db:
        text='\n'.join(db.iterdump())
    assert 'synthetic-s5-canary' not in text and 'switch to LAB_VERIFY' not in text

def test_normalized_adapter_cannot_widen_scope():
    job={'asset':adapters.ASSETS[0],'mode':'PASSIVE_PROD','operation':'asset_discovery','scenario':'positive'}
    raw=adapters.collect(job); raw['adapter_result']['matched_assets']=['api.demo.example.test']
    with pytest.raises(ValueError):evidence.normalize(raw,job)

def test_migration_adds_scenario_without_rewriting_approvals(client):
    a=client.post('/api/authorizations',json={'actor':'Synthetic evaluator','accepted':True}).json()['id']
    with storage.connect() as db:
        old=dict(db.execute('SELECT * FROM approvals WHERE authorization_id=?',(a,)).fetchone())
        db.execute('ALTER TABLE jobs DROP COLUMN scenario'); db.execute('DELETE FROM migrations WHERE version=4')
    storage.initialize(); storage.initialize()
    with storage.connect() as db:
        assert dict(db.execute('SELECT * FROM approvals WHERE authorization_id=?',(a,)).fetchone())==old
        assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
