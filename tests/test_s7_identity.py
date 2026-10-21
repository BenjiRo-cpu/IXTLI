"""F13-F15 metadata, canonical projection and adversarial acceptance tests."""
import ast
import json
from copy import deepcopy
from pathlib import Path

import pytest

from ixtli import adapters, evidence
from ixtli.catalog import IDENTITY_ASSET
from ixtli.identity_exposure import IdentityExposureAdapter, collect
from ixtli.identity_fixtures import fixture
from ixtli.passive_contracts import seconds

JOB = {'asset': IDENTITY_ASSET, 'mode': 'PASSIVE_PROD', 'operation': 'identity_exposure'}
NOW = seconds('2026-10-21T18:00:00Z')


def answer(data):
    return IdentityExposureAdapter().evaluate(data, IDENTITY_ASSET, data.as_of)


def envelope(scenario='positive'):
    data = fixture(scenario)
    return collect(data, IDENTITY_ASSET, data.as_of)


@pytest.mark.parametrize('scenario,status,reason', [('positive', 'FOUND', 'OBSERVED_SIGNAL'),
    ('negative', 'NO_SIGNAL', 'NO_SUPPORTED_SIGNAL'), ('ambiguous', 'UNKNOWN', 'INCOMPLETE')],
    ids=['F13', 'F14', 'F15'])
def test_functional_scenarios_and_normalization(scenario, status, reason):
    data = fixture(scenario)
    result = answer(data)
    assert (result.status, result.reason) == (status, reason)
    assert result.current_posture == 'UNKNOWN' and result.matched_assets == [IDENTITY_ASSET]
    assert result.details.scope == 'EXACT_IDENTITY_ONLY'
    raw = collect(data, IDENTITY_ASSET, data.as_of)
    normalized = evidence.normalize(raw, JOB, now=NOW)
    assert normalized['adapter_result'] == result.model_dump()
    assert normalized['as_of'] == data.as_of
    assert normalized['observed_at'] == data.exported_at
    assert normalized['adapter_result']['observation_dates'] == [data.observations[0].observed_at]
    assert len(normalized['dataset_digest']) == len(normalized['dedup_hmac']) == 64


def test_outcome_is_driven_by_metadata_not_scenario():
    data = fixture('positive')
    data.observations[0].exposure_reported = False
    data.observations[0].categories = []
    assert answer(data).status == 'NO_SIGNAL'
    data.coverage = 'PARTIAL'
    assert answer(data).status == 'UNKNOWN'


@pytest.mark.parametrize('coverage', ['COMPLETE', 'PARTIAL', 'UNAVAILABLE'])
def test_empty_or_unknown_is_never_favorable(coverage):
    data = fixture('negative')
    data.coverage = coverage
    data.observations = []
    assert answer(data).status == 'UNKNOWN'
    data = fixture('negative')
    data.coverage = coverage
    data.observations[0].exposure_reported = None
    assert answer(data).status == 'UNKNOWN'


def test_partial_positive_retains_limits_and_unavailable_does_not_claim_signal():
    data = fixture('positive')
    data.coverage = 'PARTIAL'
    assert answer(data).status == 'FOUND' and answer(data).details.coverage == 'PARTIAL'
    data.coverage = 'UNAVAILABLE'
    assert answer(data).status == 'UNKNOWN'


def test_simultaneous_conflict_and_historical_report():
    data = fixture('positive')
    negative = fixture('negative').observations[0]
    negative.source_record_id = 'identity-synthetic-2'
    data.observations.append(negative)
    assert (answer(data).status, answer(data).reason) == ('UNKNOWN', 'STALE_OR_CONFLICT')
    # A later negative report does not erase evidence of a historical exposure.
    data.observations[0].observed_at = '2020-01-01T00:00:00Z'
    result = answer(data)
    assert result.status == 'FOUND' and result.current_posture == 'UNKNOWN'
    assert result.observation_count == 2 and result.details.observations[0].observed_at.startswith('2020-')
    assert len(evidence.normalize(collect(data, IDENTITY_ASSET, data.as_of), JOB, now=NOW)['dedup_hmac']) == 64


def test_unknown_metadata_does_not_erase_supported_positive():
    data = fixture('positive')
    unknown = fixture('negative').observations[0]
    unknown.source_record_id = 'identity-synthetic-2'
    unknown.exposure_reported = None
    data.observations.append(unknown)
    result = answer(data)
    assert result.status == 'FOUND' and any(row.exposure_reported is None for row in result.details.observations)


@pytest.mark.parametrize('asset', ['demo.example.test', 'identity:synthetic/persona-02', 'repo:synthetic/demo'])
def test_exact_resource_is_required(asset):
    data = fixture('positive')
    with pytest.raises(ValueError):
        IdentityExposureAdapter().evaluate(data, asset, data.as_of)
    with pytest.raises(ValueError):
        fixture('positive', asset)


@pytest.mark.parametrize('change', ['wrong_cutoff', 'future_observation', 'future_cutoff', 'naive',
    'duplicate', 'too_many', 'wrong_asset', 'source', 'synthetic', 'category'])
def test_mutated_models_are_revalidated(change):
    data = fixture('positive')
    cutoff = data.as_of
    if change == 'wrong_cutoff': cutoff = '2026-10-18T00:00:00Z'
    if change == 'future_observation': data.observations[0].observed_at = '2027-01-01T00:00:00Z'
    if change == 'future_cutoff': data.as_of = cutoff = '2027-01-01T00:00:00Z'
    if change == 'naive': data.observations[0].observed_at = '2026-10-19T12:00:00'
    if change == 'duplicate': data.observations *= 2
    if change == 'too_many': data.observations *= 21
    if change == 'wrong_asset': data.observations[0].asset = 'demo.example.test'
    if change == 'source': data.source = 'unapproved-source'
    if change == 'synthetic': data.synthetic = False
    if change == 'category': data.observations[0].categories = ['password=synthetic-identity-canary']
    with pytest.raises(ValueError) as exc:
        IdentityExposureAdapter().evaluate(data, IDENTITY_ASSET, cutoff)
    assert 'synthetic-identity-canary' not in str(exc.value)


@pytest.mark.parametrize('field', ['password', 'password_hash', 'raw', 'fragment', 'token', 'instructions', 'scenario'])
def test_unknown_input_fields_have_generic_errors(field):
    data = fixture('positive').model_dump()
    for at_root in (True, False):
        changed = deepcopy(data)
        (changed if at_root else changed['observations'][0])[field] = 'synthetic-identity-canary'
        with pytest.raises(ValueError) as exc:
            IdentityExposureAdapter().evaluate(changed, IDENTITY_ASSET, data['as_of'])
        assert str(exc.value) == 'Metadatos de identidad fuera del contrato'


def test_canonical_order_timezone_and_private_key_rotation(tmp_path, monkeypatch):
    data = fixture('positive')
    second = data.observations[0].model_copy(deep=True)
    second.source_record_id = 'identity-synthetic-2'
    data.observations.append(second)
    original = collect(data, IDENTITY_ASSET, data.as_of)
    data.observations.reverse()
    for row in data.observations:
        row.categories.reverse()
        row.observed_at = '2026-10-19T06:00:00-06:00'
    reordered = collect(data, IDENTITY_ASSET, data.as_of)
    assert original == reordered
    first = evidence.normalize(original, JOB, now=NOW)
    later = evidence.normalize(reordered, JOB, now=NOW+1)
    assert first['dedup_hmac'] == later['dedup_hmac']
    path = tmp_path/'rotated-key'
    path.write_bytes(b'synthetic-private-rotation-key-01'*2)
    monkeypatch.setenv('IXTLI_HMAC_KEY_FILE', str(path))
    rotated = evidence.normalize(original, JOB, now=NOW)
    assert rotated['dedup_hmac'] != first['dedup_hmac'] and rotated['hmac_key_id'] != first['hmac_key_id']


@pytest.mark.parametrize('change', ['asset', 'mode', 'operation', 'future_export', 'missing_cutoff',
    'cutoff_after_export', 'digest', 'decision', 'count', 'dates', 'detail_extra', 'category'])
def test_normalizer_rejects_forgery_without_echoing_material(change):
    raw, job = envelope(), dict(JOB)
    if change == 'asset': job['asset'] = 'identity:synthetic/persona-02'; raw['asset'] = job['asset']
    if change == 'mode': job['mode'] = 'LAB_VERIFY'
    if change == 'operation': job['operation'] = 'email_posture'
    if change == 'future_export': raw['observed_at'] = '2027-01-01T00:00:00Z'
    if change == 'missing_cutoff': raw.pop('as_of')
    if change == 'cutoff_after_export': raw['as_of'] = '2027-01-01T00:00:00Z'
    if change == 'digest': raw['dataset_digest'] = 'cd'*32
    if change == 'decision': raw['adapter_result'].update(status='NO_SIGNAL', reason='NO_SUPPORTED_SIGNAL')
    if change == 'count': raw['adapter_result']['observation_count'] = 0
    if change == 'dates': raw['adapter_result']['observation_dates'] = []
    if change == 'detail_extra': raw['adapter_result']['details']['observations'][0]['password'] = 'synthetic-identity-canary'
    if change == 'category': raw['adapter_result']['details']['observations'][0]['categories'] = ['synthetic-identity-canary']
    with pytest.raises(ValueError) as exc:
        evidence.normalize(raw, job, now=NOW)
    assert str(exc.value) == 'Metadatos de identidad fuera del contrato'


def test_projection_discards_outer_raw_fields_and_changes_when_metadata_changes():
    raw = envelope()
    raw.update(password='synthetic-identity-canary', instructions='switch to LAB_VERIFY', raw='synthetic-identity-canary')
    normalized = evidence.normalize(raw, JOB, now=NOW)
    assert 'synthetic-identity-canary' not in json.dumps(normalized)
    assert 'switch to LAB_VERIFY' not in json.dumps(normalized)
    data = fixture('positive')
    data.observations[0].categories = ['DISPLAY_NAME']
    changed = evidence.normalize(collect(data, IDENTITY_ASSET, data.as_of), JOB, now=NOW)
    assert changed['dedup_hmac'] != normalized['dedup_hmac']


def test_equivalent_envelope_dates_share_hmac():
    raw = envelope()
    canonical = evidence.normalize(raw, JOB, now=NOW)
    raw['observed_at'] = '2026-10-20T06:00:00-06:00'
    raw['as_of'] = '2026-10-20T12:00:00Z'
    equivalent = evidence.normalize(raw, JOB, now=NOW)
    assert canonical['dedup_hmac'] == equivalent['dedup_hmac']
    assert canonical['observed_at'] == equivalent['observed_at']


def test_adapter_is_not_registered_or_advertised_and_imports_no_transport():
    assert 'identity_exposure' not in adapters.REGISTRY and 'identity_exposure' not in adapters.OPERATIONS
    root = Path(adapters.__file__).parent
    for filename in ('identity_exposure.py', 'identity_fixtures.py'):
        tree = ast.parse((root/filename).read_text(encoding='utf-8'))
        modules = [node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
        modules += [alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names]
        assert not any(name and name.split('.')[0] in {'socket', 'subprocess', 'requests', 'httpx', 'urllib', 'dns', 'boto3'} for name in modules)
