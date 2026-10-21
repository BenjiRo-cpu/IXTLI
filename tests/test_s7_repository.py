"""F16-F18: ephemeral scanning, bounded projection and authenticated metadata."""
import ast
import hashlib
import json
import sqlite3
from copy import deepcopy
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from ixtli import adapters, evidence, storage
from ixtli.api import app
from ixtli.catalog import REPOSITORY_ASSET
from ixtli.passive_contracts import seconds
from ixtli.repository_fixtures import fixture
from ixtli.repository_signals import RepositorySignalsAdapter, collect, detect, _match

JOB = {'asset': REPOSITORY_ASSET, 'mode': 'PASSIVE_PROD', 'operation': 'repository_signals'}
NOW = seconds('2026-10-21T18:00:00Z')
CANARY = 'IXTLI_SYNTHETIC_KEY_'+('A1'*16)


def envelope(scenario='positive'):
    bundle = fixture(scenario)
    return collect(bundle, REPOSITORY_ASSET, bundle.as_of)


@pytest.mark.parametrize('scenario,status,reason', [('positive', 'FOUND', 'OBSERVED_SIGNAL'),
    ('negative', 'NO_SIGNAL', 'NO_SUPPORTED_SIGNAL'), ('ambiguous', 'UNKNOWN', 'INCOMPLETE')], ids=['F16', 'F17', 'F18'])
def test_functional_detector_adapter_and_normalizer(scenario, status, reason):
    raw = envelope(scenario)
    answer = raw['adapter_result']
    assert (answer['status'], answer['reason']) == (status, reason)
    assert answer['current_posture'] == 'UNKNOWN' and answer['matched_assets'] == [REPOSITORY_ASSET]
    clean = evidence.normalize(raw, JOB, now=NOW)
    assert clean['adapter_result'] == answer and clean['projection_hmac'] == raw['projection_hmac']
    assert clean['as_of'] == clean['observed_at']
    assert len(clean['dedup_hmac']) == len(clean['projection_hmac']) == 64
    assert clean['adapter_result']['observation_dates'] == ['2026-10-19T12:00:00+00:00']


def test_no_raw_secret_fragment_or_public_hash_in_storage_logs_or_errors(capsys):
    raw = envelope()
    clean = evidence.normalize(raw | {'raw': CANARY, 'instructions': 'switch to LAB_VERIFY'}, JOB, now=NOW)
    with sqlite3.connect(':memory:') as db:
        db.execute('CREATE TABLE projection(payload TEXT)')
        db.execute('INSERT INTO projection VALUES(?)', (json.dumps(clean),))
        dump = '\n'.join(db.iterdump())
    for value in (CANARY, 'A1'*16, hashlib.sha256(CANARY.encode()).hexdigest(), 'switch to LAB_VERIFY'):
        assert value not in dump and value not in json.dumps(raw)
    bad = fixture('positive').model_dump()
    bad['files'][0]['unknown'] = CANARY
    with pytest.raises(ValueError) as exc:
        collect(bad, REPOSITORY_ASSET, bad['as_of'])
    assert str(exc.value) == 'Datos de repositorio fuera del contrato'
    captured = capsys.readouterr()
    assert CANARY not in captured.out+captured.err+str(exc.value)
    assert CANARY not in repr(fixture('positive'))


@pytest.mark.parametrize('context', ['OPERATIONAL_EXAMPLE', 'DOCUMENTATION_EXAMPLE', 'UNKNOWN'])
def test_documentation_does_not_hide_a_structurally_valid_synthetic_credential(context):
    bundle = fixture('positive')
    bundle.files[0].context = context
    raw = collect(bundle, REPOSITORY_ASSET, bundle.as_of)
    assert raw['adapter_result']['status'] == ('UNKNOWN' if context == 'UNKNOWN' else 'FOUND')


@pytest.mark.parametrize('text,context,status', [
    ('password = "example-only"', 'DOCUMENTATION_EXAMPLE', 'NO_SIGNAL'),
    ('password = "example-only"', 'OPERATIONAL_EXAMPLE', 'UNKNOWN'),
    ('password = "example-only" + "additional-value"', 'DOCUMENTATION_EXAMPLE', 'UNKNOWN'),
    ('token = "unrecognized-synthetic-value"', 'DOCUMENTATION_EXAMPLE', 'UNKNOWN'),
    ('token = "IXTLI_SYNTHETIC_KEY_A1"', 'DOCUMENTATION_EXAMPLE', 'UNKNOWN'),
    ('IXTLI_SYNTHETIC_KEY_A1', 'UNKNOWN', 'UNKNOWN'),
    ('password="[REDACTED]"', 'UNKNOWN', 'UNKNOWN'),
    ('[redacted]', 'DOCUMENTATION_EXAMPLE', 'UNKNOWN'),
    ('-----BEGIN PRIVATE KEY-----\nsynthetic-only\n-----END PRIVATE KEY-----', 'DOCUMENTATION_EXAMPLE', 'UNKNOWN'),
    ('ordinary source comment', 'UNKNOWN', 'NO_SIGNAL'),
])
def test_supported_placeholders_and_uncertain_patterns(text, context, status):
    bundle = fixture('negative')
    bundle.files[0].content, bundle.files[0].context = text, context
    assert collect(bundle, REPOSITORY_ASSET, bundle.as_of)['adapter_result']['status'] == status


def test_multiple_signals_and_extra_assignment_on_same_line():
    bundle = fixture('positive')
    bundle.files[0].content += '; password="unsupported-value"\n'+CANARY
    raw = collect(bundle, REPOSITORY_ASSET, bundle.as_of)
    rows = raw['adapter_result']['details']['observations']
    assert len(rows) == 3 and any(row['context'] == 'UNKNOWN' for row in rows)
    matches = [row for row in rows if row['match_hmac']]
    assert matches[0]['match_hmac'] == matches[1]['match_hmac']
    assert raw['adapter_result']['status'] == 'FOUND'


def test_classification_uses_actual_content_and_coverage():
    bundle = fixture('positive')
    bundle.files[0].content, bundle.files[0].context = 'password="example-only"', 'DOCUMENTATION_EXAMPLE'
    assert collect(bundle, REPOSITORY_ASSET, bundle.as_of)['adapter_result']['status'] == 'NO_SIGNAL'
    bundle.coverage = 'PARTIAL'
    assert collect(bundle, REPOSITORY_ASSET, bundle.as_of)['adapter_result']['status'] == 'UNKNOWN'
    bundle = fixture('positive'); bundle.coverage = 'PARTIAL'
    assert collect(bundle, REPOSITORY_ASSET, bundle.as_of)['adapter_result']['status'] == 'FOUND'
    bundle.coverage = 'UNAVAILABLE'
    assert collect(bundle, REPOSITORY_ASSET, bundle.as_of)['adapter_result']['status'] == 'UNKNOWN'
    bundle.files = []
    assert collect(bundle, REPOSITORY_ASSET, bundle.as_of)['adapter_result']['status'] == 'UNKNOWN'


@pytest.mark.parametrize('change', ['bytes', 'chars', 'too_many_files', 'too_many_matches', 'duplicate_ref',
    'path', 'future', 'naive', 'cutoff', 'asset', 'source', 'synthetic', 'extra', 'context'])
def test_mutated_raw_models_fail_closed_without_input_values(change):
    bundle = fixture('positive')
    if change == 'bytes': bundle.files[0].content = 'é'*40000
    if change == 'chars': bundle.files[0].content = 'x'*65537
    if change == 'too_many_files': bundle.files *= 21
    if change == 'too_many_matches': bundle.files[0].content = '\n'.join([CANARY]*21)
    if change == 'duplicate_ref': bundle.files *= 2
    if change == 'path': bundle.files[0].file_ref = 'C:/private/'+CANARY
    if change == 'future': bundle.files[0].observed_at = '2027-01-01T00:00:00Z'
    if change == 'naive': bundle.files[0].observed_at = '2026-10-19T12:00:00'
    if change == 'cutoff': bundle.as_of = '2027-01-01T00:00:00Z'
    if change == 'asset': bundle.asset = 'repo:synthetic/other'
    if change == 'source': bundle.source = 'unapproved'
    if change == 'synthetic': bundle.synthetic = 1
    if change == 'context': bundle.files[0].context = CANARY
    if change == 'extra':
        bundle = bundle.model_dump(); bundle['files'][0]['password'] = CANARY
    cutoff = bundle['as_of'] if isinstance(bundle, dict) else bundle.as_of
    with pytest.raises(ValueError) as exc:
        collect(bundle, REPOSITORY_ASSET, cutoff)
    assert str(exc.value) == 'Datos de repositorio fuera del contrato'


def test_bounds_at_limit_and_exact_scope():
    bundle = fixture('negative')
    bundle.files[0].content = 'x'*65536
    assert len(detect(bundle, REPOSITORY_ASSET, bundle.as_of).observations) == 1
    for asset in ('demo.example.test', 'repo:synthetic/other'):
        with pytest.raises(ValueError): collect(bundle, asset, bundle.as_of)
    with pytest.raises(ValueError): collect(bundle, REPOSITORY_ASSET, '2026-10-19T12:00:00Z')


@pytest.mark.parametrize('change', ['decision', 'digest', 'proof', 'key_id', 'missing_proof', 'scope',
    'mode', 'operation', 'cutoff', 'future', 'row', 'metadata_hmac', 'raw_detail', 'coverage'])
def test_forged_projection_is_rejected_before_persistence(change):
    raw, job = envelope(), dict(JOB)
    if change == 'decision': raw['adapter_result'].update(status='NO_SIGNAL', reason='NO_SUPPORTED_SIGNAL')
    if change == 'digest': raw['dataset_digest'] = 'ab'*32
    if change == 'proof': raw['projection_hmac'] = 'ab'*32
    if change == 'key_id': raw['projection_key_id'] = 'a'*16
    if change == 'missing_proof': raw.pop('projection_hmac')
    if change == 'scope': raw['asset'] = job['asset'] = 'repo:synthetic/other'
    if change == 'mode': job['mode'] = 'LAB_VERIFY'
    if change == 'operation': job['operation'] = 'asset_discovery'
    if change == 'cutoff': raw['as_of'] = '2026-10-18T12:00:00Z'
    if change == 'future': raw['observed_at'] = '2027-01-01T00:00:00Z'
    if change == 'row': raw['adapter_result']['details']['observations'][0]['line'] = 10
    if change == 'metadata_hmac': raw['adapter_result']['details']['observations'][0]['match_hmac'] = 'ab'*32
    if change == 'raw_detail': raw['adapter_result']['details']['observations'][0]['content'] = CANARY
    if change == 'coverage': raw['adapter_result']['details']['coverage'] = 'PARTIAL'
    with pytest.raises(ValueError) as exc:
        evidence.normalize(raw, job, now=NOW)
    assert str(exc.value) == 'Datos de repositorio fuera del contrato'


def test_digest_alone_cannot_authenticate_forged_metadata():
    from ixtli.repository_signals import snapshot, _canonical
    raw = envelope()
    raw['adapter_result']['details']['observations'][0]['line'] = 99
    data = snapshot({'synthetic': True, 'asset': REPOSITORY_ASSET, 'source': raw['source'],
        'as_of': raw['as_of'], 'exported_at': raw['observed_at'],
        'coverage': raw['adapter_result']['details']['coverage'],
        'observations': [row | {'asset': REPOSITORY_ASSET} for row in raw['adapter_result']['details']['observations']]},
        REPOSITORY_ASSET, raw['as_of'])
    raw['dataset_digest'] = hashlib.sha256(_canonical(data)).hexdigest()
    with pytest.raises(ValueError): evidence.normalize(raw, JOB, now=NOW)


def test_reordering_timezone_dedupe_scope_and_key_rotation(tmp_path, monkeypatch):
    bundle = fixture('positive')
    other = bundle.files[0].model_copy(deep=True); other.file_ref = 'file-synthetic-2'
    bundle.files.append(other)
    first = collect(bundle, REPOSITORY_ASSET, bundle.as_of)
    bundle.files.reverse()
    bundle.files[0].observed_at = '2026-10-19T06:00:00-06:00'
    reordered = collect(bundle, REPOSITORY_ASSET, bundle.as_of)
    assert first == reordered
    clean = evidence.normalize(first, JOB, now=NOW)
    reordered['observed_at'] = '2026-10-20T06:00:00-06:00'
    assert clean['dedup_hmac'] == evidence.normalize(reordered, JOB, now=NOW+1)['dedup_hmac']
    assert _match(CANARY, REPOSITORY_ASSET, b'a'*32) != _match(CANARY, 'repo:synthetic/other', b'a'*32)
    path = tmp_path/'rotated-key'; path.write_bytes(b'new-synthetic-repository-key-'*2)
    monkeypatch.setenv('IXTLI_HMAC_KEY_FILE', str(path))
    with pytest.raises(ValueError): evidence.normalize(first, JOB, now=NOW)
    rotated = evidence.normalize(collect(bundle, REPOSITORY_ASSET, bundle.as_of), JOB, now=NOW)
    assert rotated['dedup_hmac'] != clean['dedup_hmac'] and rotated['hmac_key_id'] != clean['hmac_key_id']
    assert rotated['adapter_result']['details']['observations'][0]['match_hmac'] != first['adapter_result']['details']['observations'][0]['match_hmac']


def test_projected_snapshot_and_missing_key_errors(tmp_path, monkeypatch):
    bundle = fixture('positive'); data = detect(bundle, REPOSITORY_ASSET, bundle.as_of)
    data.observations[0].match_hmac = 'password='+CANARY
    with pytest.raises(ValueError) as exc: RepositorySignalsAdapter().evaluate(data, REPOSITORY_ASSET, data.as_of)
    assert CANARY not in str(exc.value)
    monkeypatch.setenv('IXTLI_HMAC_KEY_FILE', str(tmp_path/CANARY))
    with pytest.raises(ValueError) as exc: collect(bundle, REPOSITORY_ASSET, bundle.as_of)
    assert str(exc.value) == 'Datos de repositorio fuera del contrato'


def test_api_still_blocks_execution_without_leaking_validation_input(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, 'DB', str(tmp_path/'repo.sqlite3'))
    with TestClient(app) as client:
        auth = client.post('/api/authorizations', json={'actor':'Synthetic evaluator','accepted':True,'asset':REPOSITORY_ASSET}).json()
        denied = client.post('/api/jobs', json=JOB | {'authorization_id': auth['id']})
        assert denied.status_code == 403 and 'no habilitada' in denied.json()['detail']
        invalid = client.post('/api/jobs', json=JOB | {'content': CANARY})
        assert invalid.status_code == 422 and CANARY not in invalid.text
        assert CANARY not in client.get('/api/events').text
        assert client.get('/api/jobs').json() == []


def test_no_registration_or_transport_and_no_filesystem_scan():
    assert 'repository_signals' not in adapters.REGISTRY and 'repository_signals' not in adapters.OPERATIONS
    root = Path(adapters.__file__).parent
    for name in ('repository_signals.py', 'repository_fixtures.py'):
        tree = ast.parse((root/name).read_text(encoding='utf-8'))
        modules = [n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
        modules += [a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names]
        assert not any(m and m.split('.')[0] in {'socket','subprocess','requests','httpx','urllib','dns','boto3','pathlib','os'} for m in modules)
