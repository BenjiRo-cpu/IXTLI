"""Phase 1 acceptance: contracts/permissions, not F13-F18 adapter outcomes."""
import hashlib
import json
from copy import deepcopy
from time import time

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from ixtli import adapters, evidence, policy, storage, worker
from ixtli.api import app
from ixtli.catalog import CAPABILITY_CONTRACTS, CATALOG_VERSION, IDENTITY_ASSET, REPOSITORY_ASSET
from ixtli.exposure_contracts import IdentityDataset, RepositoryDataset

PREPARED = [('identity_exposure', IDENTITY_ASSET), ('repository_signals', REPOSITORY_ASSET)]
DATE = '2026-09-30T18:00:00Z'


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, 'DB', str(tmp_path/'s7-contracts.sqlite3'))
    with TestClient(app) as c:
        yield c


def approval(client, asset='demo.example.test', **changes):
    return client.post('/api/authorizations', json={
        'actor': 'Synthetic contract evaluator', 'accepted': True, 'asset': asset} | changes)


def dataset(operation):
    identity = operation == 'identity_exposure'
    asset = IDENTITY_ASSET if identity else REPOSITORY_ASSET
    row = {'asset': asset, 'observed_at': DATE,
           'source_record_id': 'identity-synthetic-1' if identity else 'repository-synthetic-1'}
    row.update({'exposure_reported': True, 'categories': ['EMAIL_ADDRESS', 'PASSWORD_METADATA']} if identity else {
        'file_ref': 'file-synthetic-1', 'line': 12, 'pattern': 'SYNTHETIC_CREDENTIAL',
        'context': 'UNKNOWN', 'match_hmac': 'ab'*32})
    return {'synthetic': True, 'asset': asset, 'source': CAPABILITY_CONTRACTS[operation]['source'],
            'exported_at': DATE, 'as_of': DATE, 'coverage': 'COMPLETE', 'observations': [row]}


def result_payload(operation):
    data = dataset(operation)
    metadata = {k: v for k, v in data['observations'][0].items() if k != 'asset'}
    return {'capability': operation, 'status': 'UNKNOWN', 'reason': 'INCOMPLETE',
            'matched_assets': [data['asset']], 'observation_count': 1, 'observation_dates': [DATE],
            'envelope_version': 1, 'policy_version': 'passive-snapshot-v1',
            'details': {'kind': operation, 'coverage': 'COMPLETE', 'observations': [metadata]}}


def test_health_distinguishes_prepared_from_executable(client):
    health = client.get('/api/health').json()
    assert health['catalog_version'] == CATALOG_VERSION
    assert {c['operation'] for c in health['capabilities']} == {
        'asset_discovery', 'certificate_evidence', 'email_posture', 'indexed_services'}
    assert {c['operation'] for c in health['prepared_capabilities']} == {op for op, _ in PREPARED}
    assert all(c['enabled'] is False for c in health['prepared_capabilities'])
    assert IDENTITY_ASSET not in {asset for c in health['capabilities'] for asset in c['assets']}


@pytest.mark.parametrize('operation,asset', PREPARED)
def test_prepared_cannot_queue_or_fall_back_to_certificate(client, monkeypatch, operation, asset):
    auth = approval(client, asset).json()
    response = client.post('/api/jobs', json={'authorization_id': auth['id'], 'asset': asset, 'operation': operation})
    assert response.status_code == 403 and 'no habilitada' in response.json()['detail']
    # A tampered persisted job must also be denied by the worker before any dispatch.
    with storage.connect() as db:
        db.execute("INSERT INTO jobs(id,authorization_id,asset,operation,mode,config_hash,state,created_at) VALUES(?,?,?,?,?,?,'QUEUED',?)",
            ('reserved', auth['id'], asset, operation, 'PASSIVE_PROD', auth['config_hash'], time()))
    monkeypatch.setattr(worker, 'synthetic_fixture', lambda _: pytest.fail('Legacy fallback executed'))
    monkeypatch.setattr(adapters, 'collect', lambda _: pytest.fail('Prepared collector executed'))
    assert worker.process_one()
    with storage.connect() as db:
        assert db.execute("SELECT state FROM jobs WHERE id='reserved'").fetchone()[0] == 'BLOCKED'
        assert db.execute('SELECT COUNT(*) FROM evidence').fetchone()[0] == 0


@pytest.mark.parametrize('operation,asset', PREPARED)
def test_no_approval_or_inherited_domain_scope(client, operation, asset):
    request = {'asset': asset, 'operation': operation}
    assert client.post('/api/jobs', json=request).status_code == 403
    domain_auth = approval(client).json()['id']
    denied = client.post('/api/jobs', json=request | {'authorization_id': domain_auth})
    assert denied.status_code == 403 and 'alcance' in denied.json()['detail']
    assert client.get('/api/jobs').json() == []


@pytest.mark.parametrize('operation,asset', PREPARED)
def test_independent_consent_and_mode(client, monkeypatch, operation, asset):
    assert approval(client, asset, accepted=False).status_code == 422
    assert approval(client, asset, laboratory_accepted=True).status_code == 403
    monkeypatch.setenv('IXTLI_LAB_ENABLED', '1')
    assert approval(client, asset, mode='LAB_VERIFY', laboratory_accepted=True).status_code == 403
    auth = approval(client, asset).json()['id']
    assert client.post('/api/jobs', json={'authorization_id': auth, 'asset': asset, 'operation': operation, 'mode': 'LAB_VERIFY'}).status_code == 403
    assert approval(client, asset, raw_password='synthetic-contract-canary').status_code == 422
    with storage.connect() as db:
        assert 'synthetic-contract-canary' not in '\n'.join(db.iterdump())


@pytest.mark.parametrize('asset,operation', [
    (IDENTITY_ASSET, 'asset_discovery'), (IDENTITY_ASSET, 'certificate_evidence'),
    (IDENTITY_ASSET, 'email_posture'), (IDENTITY_ASSET, 'indexed_services'),
    ('demo.example.test', 'identity_exposure'), (REPOSITORY_ASSET, 'identity_exposure'),
    (IDENTITY_ASSET, 'repository_signals'), ('demo.example.test', 'repository_signals')])
def test_resource_operation_matrix_is_closed(client, asset, operation):
    auth = approval(client, asset).json()['id']
    response = client.post('/api/jobs', json={'authorization_id': auth, 'asset': asset, 'operation': operation})
    assert response.status_code == 403 and 'compatible' in response.json()['detail']


@pytest.mark.parametrize('asset', ['identity:synthetic/persona-02', 'persona@example.test', 'repo:synthetic/other'])
def test_arbitrary_identity_or_repository_is_not_registered(client, asset):
    assert approval(client, asset).status_code == 422
    assert client.post('/api/jobs', json={'asset': asset, 'operation': 'identity_exposure'}).status_code == 403


def test_previous_catalog_approval_remains_unchanged_and_rejected(client):
    auth = approval(client).json()
    old_hash = hashlib.sha256(json.dumps({'asset': 'demo.example.test',
        'operations': ['fixture_certificate', 'asset_discovery', 'certificate_evidence', 'email_posture', 'indexed_services'],
        'mode': 'PASSIVE_PROD', 'fixture_version': 3}, sort_keys=True).encode()).hexdigest()
    assert old_hash != auth['config_hash']
    with storage.connect() as db:
        db.execute('UPDATE authorizations SET config_hash=? WHERE id=?', (old_hash, auth['id']))
        db.execute('UPDATE approvals SET config_hash=? WHERE authorization_id=?', (old_hash, auth['id']))
        before = dict(db.execute('SELECT * FROM approvals WHERE authorization_id=?', (auth['id'],)).fetchone())
        db.execute("INSERT INTO jobs(id,authorization_id,asset,operation,mode,config_hash,state,created_at) VALUES(?,?,?,?,?,?,'QUEUED',?)",
            ('old-job', auth['id'], 'demo.example.test', 'email_posture', 'PASSIVE_PROD', old_hash, time()))
    storage.initialize()
    assert client.post('/api/jobs', json={'authorization_id': auth['id'], 'operation': 'email_posture'}).status_code == 403
    worker.process_one()
    with storage.connect() as db:
        assert dict(db.execute('SELECT * FROM approvals WHERE authorization_id=?', (auth['id'],)).fetchone()) == before
        assert db.execute("SELECT state FROM jobs WHERE id='old-job'").fetchone()[0] == 'BLOCKED'
        assert db.execute('SELECT COUNT(*) FROM migrations').fetchone()[0] == 4
        assert db.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'


@pytest.mark.parametrize('field,value', [('assets', [IDENTITY_ASSET, 'identity:synthetic/persona-02']),
    ('source', 'owned-identity-export-v2'), ('capability', 'different-contract')])
def test_scope_or_source_change_invalidates_fingerprint(monkeypatch, field, value):
    before = policy.config_hash('PASSIVE_PROD', IDENTITY_ASSET)
    monkeypatch.setitem(CAPABILITY_CONTRACTS['identity_exposure'], field, value)
    assert policy.config_hash('PASSIVE_PROD', IDENTITY_ASSET) != before


def test_enabling_operation_invalidates_preparation_approval(monkeypatch):
    before = policy.config_hash('PASSIVE_PROD', IDENTITY_ASSET)
    import ixtli.catalog as catalog
    monkeypatch.setattr(catalog, 'OPERATIONS', (*catalog.OPERATIONS, 'identity_exposure'))
    assert policy.config_hash('PASSIVE_PROD', IDENTITY_ASSET) != before


@pytest.mark.parametrize('operation,model', [('identity_exposure', IdentityDataset), ('repository_signals', RepositoryDataset)])
def test_metadata_contract_dates_scope_and_roundtrip(operation, model):
    data = model.model_validate(dataset(operation))
    assert data.as_of.endswith('+00:00') and data.observations[0].observed_at == data.as_of
    assert model.model_validate_json(data.model_dump_json()) == data
    invalid = dataset(operation)
    invalid['observations'][0]['asset'] = 'demo.example.test'
    with pytest.raises(ValidationError):
        model.model_validate(invalid)


@pytest.mark.parametrize('operation,model', [('identity_exposure', IdentityDataset), ('repository_signals', RepositoryDataset)])
@pytest.mark.parametrize('field', ['raw', 'password', 'password_hash', 'token', 'content', 'instructions'])
def test_raw_values_never_fit_input_contract(operation, model, field):
    for at_root in (True, False):
        data = dataset(operation)
        target = data if at_root else data['observations'][0]
        target[field] = 'synthetic-contract-canary'
        with pytest.raises(ValidationError):
            model.model_validate(data)


@pytest.mark.parametrize('operation,model', [('identity_exposure', IdentityDataset), ('repository_signals', RepositoryDataset)])
@pytest.mark.parametrize('change', ['naive', 'future_observation', 'future_cutoff', 'wrong_source', 'duplicates', 'too_many', 'not_synthetic'])
def test_invalid_snapshot_metadata_is_rejected(operation, model, change):
    data = dataset(operation)
    if change == 'naive': data['observations'][0]['observed_at'] = '2026-09-30T18:00:00'
    if change == 'future_observation': data['observations'][0]['observed_at'] = '2026-10-01T00:00:00Z'
    if change == 'future_cutoff': data['as_of'] = '2026-10-01T00:00:00Z'
    if change == 'wrong_source': data['source'] = 'unapproved-provider'
    if change == 'duplicates': data['observations'] *= 2
    if change == 'too_many': data['observations'] *= 21
    if change == 'not_synthetic': data['synthetic'] = 1
    with pytest.raises(ValidationError):
        model.model_validate(data)


@pytest.mark.parametrize('categories,reported', [(['EMAIL_ADDRESS', 'EMAIL_ADDRESS'], True),
    (['actual-password'], True), (['EMAIL_ADDRESS'], False), ([], True), ([], 'true')])
def test_identity_metadata_not_password_material(categories, reported):
    data = dataset('identity_exposure')
    data['observations'][0].update(categories=categories, exposure_reported=reported)
    with pytest.raises(ValidationError):
        IdentityDataset.model_validate(data)


@pytest.mark.parametrize('change', [{'match_hmac': 'password=synthetic-contract-canary'},
    {'match_hmac': None}, {'file_ref': '/private/key.pem'}, {'line': 0}, {'line': True},
    {'pattern': 'NONE'}, {'context': 'password=synthetic-contract-canary'}])
def test_repository_only_accepts_safe_projection(change):
    data = dataset('repository_signals')
    data['observations'][0].update(change)
    with pytest.raises(ValidationError):
        RepositoryDataset.model_validate(data)


@pytest.mark.parametrize('operation,asset', PREPARED)
def test_result_discriminator_scope_and_versions(operation, asset):
    raw = result_payload(operation)
    parsed = adapters.Result.model_validate(raw)
    assert adapters.Result.model_validate_json(parsed.model_dump_json()) == parsed
    for change in [{'envelope_version': 0}, {'policy_version': None}, {'matched_assets': ['demo.example.test']},
                   {'capability': 'email_posture'}, {'details': None}, {'reason': 'HISTORICAL_EXPIRY'},
                   {'certificate_expiries': [DATE]}, {'observation_count': 2}, {'observation_dates': []}]:
        with pytest.raises(ValidationError):
            adapters.Result.model_validate(raw | change)
    for field in ('secret', 'raw', 'credential_fragment'):
        bad = deepcopy(raw)
        bad['details']['observations'][0][field] = 'synthetic-contract-canary'
        with pytest.raises(ValidationError):
            adapters.Result.model_validate(bad)
    with pytest.raises(ValueError):
        adapters.fixture(operation, 'positive', asset)
    # Repository normalization is still future work. Identity projection was
    # implemented in Phase 2; job execution remains blocked for both operations.
    if operation == 'repository_signals':
        with pytest.raises(ValueError, match='Fuente no permitida'):
            evidence.normalize({'synthetic': True, 'asset': asset, 'source': CAPABILITY_CONTRACTS[operation]['source'],
                'observed_at': DATE, 'adapter_result': parsed.model_dump(), 'dataset_digest': 'ab'*32},
                {'asset': asset, 'mode': 'PASSIVE_PROD', 'operation': operation})


@pytest.mark.parametrize('operation,asset', PREPARED)
def test_partial_result_never_claims_complete_negative(operation, asset):
    raw = result_payload(operation)
    raw.update(status='NO_SIGNAL', reason='NO_SUPPORTED_SIGNAL')
    raw['details']['coverage'] = 'PARTIAL'
    with pytest.raises(ValidationError):
        adapters.Result.model_validate(raw)


@pytest.mark.parametrize('operation', adapters.OPERATIONS)
def test_old_result_shapes_remain_readable(operation):
    original = adapters.collect({'asset': 'demo.example.test', 'operation': operation, 'scenario': 'positive'})['adapter_result']
    historic = deepcopy(original)
    if operation in adapters.S5_OPERATIONS:
        for field in ('details', 'envelope_version', 'policy_version'):
            historic.pop(field)
    loaded = adapters.Result.model_validate(historic)
    assert loaded.model_dump() == original
