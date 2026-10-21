"""S7 activation acceptance through the real API, worker and isolated SQLite."""
import hashlib
import json
from copy import deepcopy
from time import time

import pytest
from fastapi.testclient import TestClient

from ixtli import adapters, catalog, evidence, policy, storage, worker
from ixtli.api import app
from ixtli.repository_fixtures import fixture as repository_fixture


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, 'DB', str(tmp_path/'s7.sqlite3'))
    with TestClient(app) as client:
        yield client


@pytest.mark.parametrize('operation', catalog.OPERATIONS)
@pytest.mark.parametrize('scenario,expected', [('positive','FOUND'),('negative','NO_SIGNAL'),('ambiguous','UNKNOWN')])
def test_f01_f18_complete_flow(client, operation, scenario, expected):
    asset = catalog.CATALOG[operation]['assets'][0]
    auth = client.post('/api/authorizations', json={'actor':'Synthetic acceptance','accepted':True,'asset':asset}).json()
    response = client.post('/api/jobs', json={'authorization_id':auth['id'],'asset':asset,'operation':operation,'scenario':scenario})
    assert response.status_code == 201
    assert worker.process_one()
    job = next(j for j in client.get('/api/jobs').json() if j['id']==response.json()['id'])
    assert job['state']=='COMPLETED'
    result = json.loads(job['result'])
    assert result['adapter_result']['status']==expected
    assert result['adapter_result']['current_posture']=='UNKNOWN'
    assert set(result['adapter_result']['matched_assets']) <= {asset}
    storage.initialize()
    assert next(j for j in client.get('/api/jobs').json() if j['id']==job['id']) == job
    with storage.connect() as db:
        dump='\n'.join(db.iterdump())
        assert 'IXTLI_SYNTHETIC_KEY_' not in dump
        assert 'example-only' not in dump
        assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    assert 'IXTLI_SYNTHETIC_KEY_' not in client.get('/api/events').text


def test_repository_dispatch_hashes_only_redacted_projection():
    bundle=repository_fixture('positive')
    raw_digest=hashlib.sha256(json.dumps(bundle.model_dump(),sort_keys=True,separators=(',',':')).encode()).hexdigest()
    result=adapters.collect({'operation':'repository_signals','asset':catalog.REPOSITORY_ASSET})
    assert result['dataset_digest'] != raw_digest
    assert 'content' not in json.dumps(result) and 'IXTLI_SYNTHETIC_KEY_' not in json.dumps(result)
    job={'operation':'repository_signals','asset':catalog.REPOSITORY_ASSET,'mode':'PASSIVE_PROD'}
    for key in ('dataset_digest','projection_hmac','projection_key_id'):
        bad=deepcopy(result); bad[key]='0'*64
        with pytest.raises(ValueError): evidence.normalize(bad,job)


def test_v4_consent_is_preserved_but_rejected_before_dispatch(client, monkeypatch):
    asset=catalog.IDENTITY_ASSET
    auth=client.post('/api/authorizations',json={'actor':'Synthetic acceptance','accepted':True,'asset':asset}).json()
    contracts=catalog.authorization_catalog()
    for op in ('identity_exposure','repository_signals'): contracts[op]['enabled']=False
    old=hashlib.sha256(json.dumps({'asset':asset,'operations':[policy.OPERATION,*catalog.OPERATIONS[:4]],
        'mode':'PASSIVE_PROD','fixture_version':3,'catalog_version':'synthetic-catalog-v4','contracts':contracts},sort_keys=True).encode()).hexdigest()
    with storage.connect() as db:
        db.execute('UPDATE authorizations SET config_hash=? WHERE id=?',(old,auth['id']))
        db.execute('UPDATE approvals SET config_hash=? WHERE authorization_id=?',(old,auth['id']))
        before=dict(db.execute('SELECT * FROM approvals WHERE authorization_id=?',(auth['id'],)).fetchone())
        db.execute("INSERT INTO jobs(id,authorization_id,asset,operation,mode,config_hash,state,created_at) VALUES(?,?,?,?,?,?,'QUEUED',?)",('v4',auth['id'],asset,'identity_exposure','PASSIVE_PROD',old,time()))
    assert client.post('/api/jobs',json={'authorization_id':auth['id'],'asset':asset,'operation':'identity_exposure'}).status_code==403
    monkeypatch.setattr(adapters,'collect',lambda _:pytest.fail('stale consent dispatched'))
    worker.process_one()
    with storage.connect() as db:
        assert db.execute("SELECT state FROM jobs WHERE id='v4'").fetchone()[0]=='BLOCKED'
        assert dict(db.execute('SELECT * FROM approvals WHERE authorization_id=?',(auth['id'],)).fetchone())==before


@pytest.mark.parametrize('operation,asset', [('identity_exposure',catalog.IDENTITY_ASSET),('repository_signals',catalog.REPOSITORY_ASSET)])
@pytest.mark.parametrize('action', ['cancel','revoke','fail'])
def test_new_dispatch_preserves_cancellation_and_final_permission_check(client, monkeypatch, operation, asset, action):
    auth=client.post('/api/authorizations',json={'actor':'Synthetic acceptance','accepted':True,'asset':asset}).json()
    job=client.post('/api/jobs',json={'authorization_id':auth['id'],'asset':asset,'operation':operation}).json()
    original=adapters.collect
    def during_dispatch(request):
        result=original(request)
        with storage.connect() as db:
            if action=='cancel': db.execute("UPDATE jobs SET state='CANCELLED' WHERE id=?",(job['id'],))
            if action=='revoke': db.execute('UPDATE authorizations SET expires_at=0 WHERE id=?',(auth['id'],))
        if action=='fail': raise ValueError('IXTLI_SYNTHETIC_KEY_private-canary')
        return result
    monkeypatch.setattr(adapters,'collect',during_dispatch)
    worker.process_one()
    with storage.connect() as db:
        assert db.execute('SELECT state FROM jobs WHERE id=?',(job['id'],)).fetchone()[0]=={'cancel':'CANCELLED','revoke':'BLOCKED','fail':'FAILED'}[action]
        assert db.execute('SELECT count(*) FROM evidence').fetchone()[0]==0
        assert 'private-canary' not in '\n'.join(db.iterdump())
