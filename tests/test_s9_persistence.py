import json
import sqlite3
from time import time

import pytest
from fastapi.testclient import TestClient
from ixtli import adapters, assessment_store as s, evidence, storage, worker
from ixtli.api import app
from test_s8_orchestration import authorize


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, 'DB', str(tmp_path/'s9.sqlite3'))
    with TestClient(app) as c:
        yield c


def complete(client):
    auth = authorize(client, guided=False)
    ident = client.post('/api/jobs', json={'authorization_id': auth['id'], 'operation':'email_posture'}).json()['id']
    worker.process_one()
    with storage.connect() as db:
        job = dict(db.execute('SELECT * FROM jobs WHERE id=?',(ident,)).fetchone())
        # Stage-one unit tests explicitly call persistence before worker integration.
        if not db.execute('SELECT 1 FROM assessments WHERE job_id=?',(ident,)).fetchone():
            s.persist(db, job)
    return ident


@pytest.mark.parametrize('interrupt_after',[1,2,3])
def test_v7_atomic_migration_preserves_v6_and_retries(client, monkeypatch, interrupt_after):
    ident = complete(client)
    with storage.connect() as db:
        db.execute('DROP TABLE assessments'); db.execute('DELETE FROM migrations WHERE version=7')
        tables = ('jobs','events','evidence','authorizations','approvals','workflow_runs','workflow_steps','workflow_reservations','inference_decisions')
        before = {t: [tuple(r) for r in db.execute('SELECT * FROM '+t)] for t in tables}
    original = s.migrate
    def crash(db):
        class Interrupted:
            count = 0
            def execute(self, *args):
                result = db.execute(*args)
                self.count += 1
                if self.count == interrupt_after:
                    raise RuntimeError('synthetic interruption')
                return result
        original(Interrupted())
    monkeypatch.setattr(s, 'migrate', crash)
    with pytest.raises(RuntimeError): storage.initialize()
    with storage.connect() as db:
        assert not db.execute("SELECT 1 FROM sqlite_master WHERE name='assessments'").fetchone()
        assert db.execute('SELECT max(version) FROM migrations').fetchone()[0] == 6
    monkeypatch.setattr(s, 'migrate', original)
    storage.initialize(); storage.initialize()
    with storage.connect() as db:
        assert {t: [tuple(r) for r in db.execute('SELECT * FROM '+t)] for t in tables} == before
        assert db.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
        assert s.read(db, ident)['reason'] == 'NOT_RECORDED'


def test_record_is_sealed_and_scores_remain_absent(client):
    ident = complete(client)
    with storage.connect() as db:
        out = s.read(db, ident)
        assert out['availability'] == 'AVAILABLE', out
        payload = out['assessment']
        assert payload['summary']['calculable'] == payload['summary']['recommendations'] == []
        assert not payload['descriptor']['confidence_enabled']
        assert all(f['components']['technical_priority'] is None for f in payload['assessment']['findings'])
        assert 'payload_hmac' not in json.dumps(out)
        row = dict(db.execute('SELECT * FROM assessments WHERE job_id=?',(ident,)).fetchone())
        assert row['payload_hmac'] != evidence.key().hex()
        assert row['payload_hmac'] == s.seal(row, evidence.key())
        with pytest.raises(sqlite3.IntegrityError): s.persist(db, dict(db.execute('SELECT * FROM jobs WHERE id=?',(ident,)).fetchone()))


@pytest.mark.parametrize('column,value', [('payload','{}'),('policy_hash','changed'),('version','unknown'),
    ('input_digest','a'*64),('hmac_key_id','b'*16),('payload_hmac','0'*64),('state','NOT_APPLICABLE'),('reference_at',1),('expires_at',9999999999)])
def test_tampered_derived_record_is_not_returned(client, column, value):
    ident = complete(client)
    with storage.connect() as db:
        db.execute('UPDATE assessments SET '+column+'=? WHERE job_id=?',(value,ident))
        assert s.read(db,ident)['assessment'] is None


def test_expiry_hides_read_without_writes_then_purges(client):
    ident = complete(client)
    with storage.connect() as db:
        expiry = db.execute('SELECT expires_at FROM assessments').fetchone()[0]
        changes = db.total_changes
        assert s.read(db,ident,expiry)['reason'] == 'EXPIRED'
        assert db.total_changes == changes
        assert db.execute('SELECT payload FROM assessments').fetchone()[0]
        s.purge(db,expiry)
        row = db.execute('SELECT * FROM assessments').fetchone()
        assert row['payload'] is row['payload_hmac'] is None
        assert row['state'] == 'UNAVAILABLE'


@pytest.mark.parametrize('change', ['missing','tampered','date','expiry','scope','key'])
def test_missing_or_unverifiable_source_hides_derived(client, change):
    ident = complete(client)
    with storage.connect() as db:
        if change == 'missing': db.execute('DELETE FROM evidence')
        else:
            row = db.execute('SELECT payload FROM evidence').fetchone()
            raw = json.loads(row[0])
            if change == 'tampered': raw['adapter_result']['status']='NO_SIGNAL'
            if change == 'date': raw['observed_at']=None
            if change == 'expiry': raw['expires_at']=0
            if change == 'scope': raw['asset']='foreign.test'
            if change == 'key': raw['hmac_key_id']='0'*16
            db.execute('UPDATE evidence SET payload=?',(json.dumps(raw),))
        assert s.read(db,ident)['assessment'] is None


def test_expired_authorization_does_not_revoke_valid_historical_read(client, monkeypatch):
    ident = complete(client)
    with storage.connect() as db:
        db.execute('UPDATE authorizations SET expires_at=0')
        assert s.read(db,ident)['availability'] == 'AVAILABLE'
        db.execute("UPDATE approvals SET config_hash='changed'")
        assert s.read(db,ident)['reason'] == 'CONSENT_UNAVAILABLE'


def test_payload_and_hmac_nullability_and_fk(client):
    ident = complete(client)
    with storage.connect() as db:
        with pytest.raises(sqlite3.IntegrityError): db.execute('UPDATE assessments SET payload_hmac=NULL')
        with pytest.raises(sqlite3.IntegrityError): db.execute("UPDATE assessments SET job_id='missing'")


def test_derivation_invalid_source_is_neutral_without_canary(client):
    auth = authorize(client, guided=False)
    ident = client.post('/api/jobs',json={'authorization_id':auth['id'],'operation':'email_posture'}).json()['id']
    with storage.connect() as db:
        job = dict(db.execute('SELECT * FROM jobs WHERE id=?',(ident,)).fetchone())
        db.execute("INSERT INTO evidence(job_id,source,observed_at,payload,expires_at) VALUES(?,'invalid','invalid',?,?)",
            (ident, json.dumps({'raw':'synthetic-private-canary'}), time()+10))
        s.persist(db,job)
        row = db.execute('SELECT * FROM assessments').fetchone()
        assert row['state']=='UNAVAILABLE' and row['payload'] is row['payload_hmac'] is None
        assert 'synthetic-private-canary' not in str(tuple(row))
