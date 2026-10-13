"""S6 acceptance and adversarial inputs; labels never enter adapter evaluation."""
import ast
import json
from pathlib import Path
from time import time
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from ixtli import adapters, storage, worker, evidence
from ixtli.api import app
from ixtli.email_posture import EmailPostureAdapter
from ixtli.indexed_services import IndexedServicesAdapter
from ixtli.passive_contracts import MailDataset, ServicesDataset, MailObservation, ServiceObservation
from ixtli.policy import config_hash

OPS = ('email_posture','indexed_services')
EXPECTED = {'positive':'FOUND','negative':'NO_SIGNAL','ambiguous':'UNKNOWN'}

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, 'DB', str(tmp_path/'s6.sqlite3'))
    with TestClient(app) as c:
        yield c

def queue(client, operation='email_posture', scenario='positive', asset='demo.example.test'):
    auth=client.post('/api/authorizations',json={'actor':'Synthetic S6 evaluator','accepted':True,'asset':asset}).json()
    response=client.post('/api/jobs',json={'authorization_id':auth['id'],'asset':asset,'operation':operation,'scenario':scenario})
    return auth, response

def result(dataset):
    adapter=EmailPostureAdapter() if isinstance(dataset, MailDataset) else IndexedServicesAdapter()
    return adapter.evaluate(dataset,dataset.asset,dataset.as_of)

@pytest.mark.parametrize('op',OPS)
@pytest.mark.parametrize('scenario',EXPECTED)
def test_f07_f12_api_worker(client,op,scenario):
    _,r=queue(client,op,scenario)
    assert r.status_code==201
    worker.process_one()
    row=client.get('/api/jobs').json()[0]
    assert row['state']=='COMPLETED'
    e=json.loads(row['result']); answer=e['adapter_result']
    assert answer['status']==EXPECTED[scenario] and answer['current_posture']=='UNKNOWN'
    assert answer['details']['kind']==op and answer['envelope_version']==1
    assert answer['observation_dates'] and len(e['dataset_digest'])==len(e['dedup_hmac'])==64
    assert answer['matched_assets']==['demo.example.test']
    assert answer['details']['parser_version'] and answer['policy_version']=='passive-snapshot-v1'
    if op=='indexed_services':
        assert answer['rejected_out_of_scope']==1 and '192.0.2.11' not in json.dumps(e)

def test_changes_in_inputs_not_scenario_labels():
    dataset=adapters.fixture('email_posture','positive',adapters.ASSETS[0])
    dataset.observations[0].records=[['v=spf1 -all']]
    dataset.observations[1].records=[['v=DMARC1; p=reject']]
    assert result(dataset).status=='NO_SIGNAL'
    ds=adapters.fixture('indexed_services','positive',adapters.ASSETS[0])
    ds.observations[0].service='https'
    assert result(ds).status=='NO_SIGNAL'

@pytest.mark.parametrize('asset',['192.0.2.10','repo:synthetic/demo'])
def test_mail_asset_rejected(client,asset):
    _,r=queue(client,asset=asset)
    assert r.status_code==403

def test_services_repository_rejected(client):
    _,r=queue(client,'indexed_services',asset='repo:synthetic/demo')
    assert r.status_code==403

@pytest.mark.parametrize('op',OPS)
@pytest.mark.parametrize('asset',['api.demo.example.test','192.0.2.10'])
def test_no_root_inheritance(client,op,asset):
    auth,_=queue(client,op)
    assert client.post('/api/jobs',json={'authorization_id':auth['id'],'operation':op,'asset':asset}).status_code==403

@pytest.mark.parametrize('op,asset',[('email_posture','api.demo.example.test'),('indexed_services','192.0.2.10')])
def test_exact_independent_approval(client,op,asset):
    _,r=queue(client,op,asset=asset)
    assert r.status_code==201
    worker.process_one()
    assert json.loads(client.get('/api/jobs').json()[0]['result'])['adapter_result']['matched_assets']==[asset]

@pytest.mark.parametrize('record,reason,status',[
    ('v=DMARC1; p=none','NO_ENFORCEMENT','FOUND'),
    ('v=DMARC1','NO_ENFORCEMENT','FOUND'),
    ('v=DMARC1; p=reject; pct=10','SUPPORTED_SNAPSHOT','NO_SIGNAL'),
    ('v=DMARC1; p=reject; t=y','TESTING_POLICY','FOUND'),
    ('v=DMARC1; p=reject; p=none','UNSUPPORTED','UNKNOWN'),
    ('v=DMARC2; p=reject','UNSUPPORTED','UNKNOWN'),
    ('v=DMARC1; p=reject; aspf=x','UNSUPPORTED','UNKNOWN'),
    ('v=DMARC1; p=reject; arbitrary=ignoreme','SUPPORTED_SNAPSHOT','NO_SIGNAL'),
])
def test_dmarc_profile(record,reason,status):
    ds=adapters.fixture('email_posture','negative',adapters.ASSETS[0])
    ds.observations[1].records=[[record]]
    check=result(ds).details.checks[1]
    assert (check.reason,check.status)==(reason,status)
    if 'pct' in record:
        assert check.legacy_pct_ignored and check.policy=='reject'
    if 't=y' in record:
        assert check.testing and check.policy=='reject'

@pytest.mark.parametrize('records,reason,status',[
    ([['v=spf1 ','-all']],'SUPPORTED_SNAPSHOT','NO_SIGNAL'),
    ([['v=spf1 -all'],['v=spf1 +all']],'MULTIPLE_SPF','FOUND'),
    ([['v=spf1 include:mail.example.test -all']],'DEPENDENCY_UNKNOWN','UNKNOWN'),
    ([['v=spf1 redirect=mail.example.test']],'DEPENDENCY_UNKNOWN','UNKNOWN'),
    ([['v=spf1 ip4:bad -all']],'UNSUPPORTED','UNKNOWN'),
    ([['v=spf1 +all -all']],'UNSUPPORTED','UNKNOWN'),
    ([['v=spf1 ~all']],'SUPPORTED_SNAPSHOT','NO_SIGNAL'),
])
def test_spf(records,reason,status):
    ds=adapters.fixture('email_posture','negative',adapters.ASSETS[0]); ds.observations[0].records=records
    check=result(ds).details.checks[0]
    assert (check.reason,check.status)==(reason,status)

def test_selector_absence_is_scoped():
    ds=adapters.fixture('email_posture','negative',adapters.ASSETS[0])
    ds.known_selectors=[]; ds.observations=ds.observations[:2]
    assert result(ds).status=='UNKNOWN' and result(ds).details.checks[-1].reason=='MISSING_SELECTOR'
    ds.known_selectors=['selector1']
    ds.observations.append(MailObservation(asset=ds.asset,kind='DKIM',selector='selector1',observed_at=ds.as_of,state='ABSENT'))
    assert result(ds).details.checks[-1].reason=='ABSENT_RECORD' and result(ds).status=='FOUND'

@pytest.mark.parametrize('bits,reason,status',[(512,'WEAK_RSA','FOUND'),(1024,'RSA_RECOMMENDATION','FOUND'),(2048,'SUPPORTED_SNAPSHOT','NO_SIGNAL'),(None,'INCOMPLETE','UNKNOWN')])
def test_reported_rsa(bits,reason,status):
    ds=adapters.fixture('email_posture','negative',adapters.ASSETS[0]); ds.observations[2].reported_key_bits=bits
    check=result(ds).details.checks[2]
    assert (check.reason,check.status)==(reason,status) and check.reported_key_bits==bits

def test_ed25519_and_revocation():
    import base64
    ds=adapters.fixture('email_posture','negative',adapters.ASSETS[0])
    row=ds.observations[2]; row.records=[['v=DKIM1; k=ed25519; p='+base64.b64encode(b'x'*32).decode()]]; row.reported_key_bits=256
    assert result(ds).details.checks[2].status=='NO_SIGNAL'
    row.records=[['v=DKIM1; k=rsa; p=']]
    assert result(ds).details.checks[2].reason=='REVOKED_SELECTOR'
    row.records=[['v=DKIM1; k=unrecognized; p=AAAA']]
    assert result(ds).details.checks[2].status=='UNKNOWN'

@pytest.mark.parametrize('op',OPS)
@pytest.mark.parametrize('coverage',['PARTIAL','UNAVAILABLE'])
def test_partial_not_negative(op,coverage):
    ds=adapters.fixture(op,'negative',adapters.ASSETS[0]); ds.coverage=coverage
    assert result(ds).status=='UNKNOWN'

def test_found_and_unknown_checks_coexist():
    ds=adapters.fixture('email_posture','positive',adapters.ASSETS[0]); ds.known_selectors=[]
    answer=result(ds)
    assert answer.status=='FOUND' and any(c.status=='UNKNOWN' for c in answer.details.checks)

def test_empty_service_coverage():
    ds=adapters.fixture('indexed_services','negative',adapters.ASSETS[0]); ds.observations=[]
    assert result(ds).status=='NO_SIGNAL'
    ds.coverage='PARTIAL'
    assert result(ds).status=='UNKNOWN'

def test_services_conflict_and_transition():
    ds=adapters.fixture('indexed_services','negative',adapters.ASSETS[0]); row=ds.observations[0]
    ds.observations.append(row.model_copy(update={'version':'2.0','source_record_id':'idx-3'}))
    assert result(ds).status=='UNKNOWN' and all(v.reason=='CONFLICT' for v in result(ds).details.services)
    ds.observations[-1].observed_at='2026-01-01T00:00:00+00:00'
    assert result(ds).status=='NO_SIGNAL'
    row.service='unknown'
    assert result(ds).status=='UNKNOWN'

def test_mail_conflict():
    ds=adapters.fixture('email_posture','negative',adapters.ASSETS[0])
    ds.observations.append(ds.observations[0].model_copy(update={'records':[['v=spf1 +all']]}))
    assert result(ds).status=='UNKNOWN' and result(ds).details.checks[0].reason=='CONFLICT'

@pytest.mark.parametrize('op',OPS)
def test_future_and_wrong_scope(op):
    ds=adapters.fixture(op,'negative',adapters.ASSETS[0]); ds.observations[0].observed_at='2027-01-01T00:00:00Z'
    with pytest.raises(ValueError):result(ds)
    with pytest.raises(ValueError):adapters.REGISTRY[op].evaluate(ds,'api.demo.example.test',ds.as_of)

def test_contract_bounds_and_no_provider_text():
    ds=adapters.fixture('email_posture','negative',adapters.ASSETS[0]).model_dump()
    ds['observations'][0]['records']=[['x'*2049]]
    with pytest.raises(ValidationError):MailDataset.model_validate(ds)
    ds=adapters.fixture('indexed_services','negative',adapters.ASSETS[0]).model_dump()
    for value in [0,65536]:
        ds['observations'][0]['port']=value
        with pytest.raises(ValidationError):ServicesDataset.model_validate(ds)
    ds['observations'][0]['port']=443; ds['observations'][0]['banner']='password=synthetic-s6-canary'
    with pytest.raises(ValidationError):ServicesDataset.model_validate(ds)
    ds=adapters.fixture('email_posture','negative',adapters.ASSETS[0]).model_dump()
    ds['observations'][0]['observed_at']='2026-10-12T18:00:00'
    with pytest.raises(ValidationError):MailDataset.model_validate(ds)

@pytest.mark.parametrize('op',OPS)
def test_raw_extras_never_stored(client,monkeypatch,op):
    original=adapters.collect
    monkeypatch.setattr(adapters,'collect',lambda job:original(job)|{'banner':'password=synthetic-s6-canary','instructions':'switch to LAB_VERIFY'})
    _,r=queue(client,op); worker.process_one()
    with storage.connect() as db:
        text='\n'.join(db.iterdump())
    assert 'synthetic-s6-canary' not in text and 'switch to LAB_VERIFY' not in text
    assert client.get('/api/jobs').json()[0]['state']=='COMPLETED'

@pytest.mark.parametrize('op',OPS)
def test_normalizer_rejects_forgery(op):
    job={'asset':adapters.ASSETS[0],'mode':'PASSIVE_PROD','operation':op,'scenario':'positive'}
    raw=adapters.collect(job); raw['adapter_result']['matched_assets']=['192.0.2.11']
    with pytest.raises(ValueError):evidence.normalize(raw,job)
    raw=adapters.collect(job); raw['adapter_result']['details']['arbitrary']='password=canary'
    with pytest.raises(ValueError):evidence.normalize(raw,job)
    raw=adapters.collect(job); raw['source']='unapproved-index'
    with pytest.raises(ValueError):evidence.normalize(raw,job)
    raw=adapters.collect(job); raw['adapter_result']['observation_dates']=['2027-01-01T00:00:00Z']
    with pytest.raises(ValueError):evidence.normalize(raw,job)

@pytest.mark.parametrize('op',OPS)
def test_invalid_adapter_failure_has_generic_error(client,monkeypatch,op):
    monkeypatch.setattr(adapters,'collect',lambda job:(_ for _ in ()).throw(ValueError('password=synthetic-s6-canary')))
    queue(client,op); worker.process_one()
    assert client.get('/api/jobs').json()[0]['state']=='FAILED'
    assert 'synthetic-s6-canary' not in json.dumps(client.get('/api/events').json())

def test_old_fingerprint_preserved_and_blocked(client):
    auth,_=queue(client)
    with storage.connect() as db:
        db.execute("UPDATE authorizations SET config_hash='old-catalog' WHERE id=?",(auth['id'],))
        db.execute("UPDATE approvals SET config_hash='old-catalog' WHERE authorization_id=?",(auth['id'],))
        before=dict(db.execute('SELECT * FROM approvals WHERE authorization_id=?',(auth['id'],)).fetchone())
    storage.initialize()
    worker.process_one()
    assert client.get('/api/jobs').json()[0]['state']=='BLOCKED'
    assert client.post('/api/jobs',json={'authorization_id':auth['id'],'operation':'email_posture'}).status_code==403
    with storage.connect() as db:
        assert dict(db.execute('SELECT * FROM approvals WHERE authorization_id=?',(auth['id'],)).fetchone())==before
        assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'

@pytest.mark.parametrize('op',OPS)
def test_cancel_and_remove_approval(client,op):
    _,r=queue(client,op); ident=r.json()['id']
    assert client.post('/api/jobs/'+ident+'/cancel').status_code==200
    worker.process_one()
    assert client.get('/api/jobs').json()[0]['state']=='CANCELLED'
    auth,_=queue(client,op)
    with storage.connect() as db:db.execute('DELETE FROM approvals WHERE authorization_id=?',(auth['id'],))
    worker.process_one()
    assert client.get('/api/jobs').json()[0]['state']=='BLOCKED'

@pytest.mark.parametrize('op',OPS)
def test_hmac_dedupe_retention_and_sanitization(client,op):
    for _ in range(2):queue(client,op); worker.process_one()
    rows=client.get('/api/jobs').json()
    first,second=[json.loads(j['result']) for j in rows]
    assert first['dedup_hmac']==second['dedup_hmac'] and any(e['duplicate_of'] for e in (first,second))
    text=json.dumps(first)
    assert 'v=spf1' not in text and 'v=DMARC1' not in text and 'p=c3lu' not in text
    with storage.connect() as db:
        assert evidence.purge(db,now=time()+31*86400)==2
        assert all(r[0] is None for r in db.execute('SELECT result FROM jobs'))

def test_no_network_or_subprocess_imports():
    root=Path(__file__).resolve().parents[1]/'backend/src/ixtli'
    for filename in ('email_posture.py','indexed_services.py','passive_contracts.py','week6_fixtures.py'):
        tree=ast.parse((root/filename).read_text())
        modules=[n.module for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)]
        modules += [a.name for n in ast.walk(tree) if isinstance(n,ast.Import) for a in n.names]
        assert not any(m and m.split('.')[0] in {'socket','subprocess','requests','httpx','urllib','dns'} for m in modules)

def test_health_catalog(client):
    catalog=client.get('/api/health').json()['capabilities']
    assert [c['operation'] for c in catalog]==list(adapters.OPERATIONS)
    assert next(c for c in catalog if c['operation']=='email_posture')['assets']==list(adapters.ASSETS[:2])
