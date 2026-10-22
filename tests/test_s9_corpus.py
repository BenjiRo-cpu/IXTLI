"""Corpus integrity/split/eligibility checks; no model fitting or final scoring."""
import hashlib
import importlib.util
import json
import shutil
from copy import deepcopy
from pathlib import Path

import pytest

from ixtli.corpus_audit import (AuditError, CLAIMS, FILES, audit, canonical, digest,
                              inspect_input, load_json, protocol)
from ixtli.assessment_contracts import INTERPRETATIONS

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / 'tests/fixtures/s9/v1'


@pytest.fixture
def copied(tmp_path):
    target = tmp_path / 'corpus'
    shutil.copytree(CORPUS, target)
    return target


def reseal(root, name, value):
    # Exercise semantic validation even after a checksum is recomputed. A fully
    # rewritten freeze is not an authenticated signature, as documented.
    path = root / name
    path.write_bytes(canonical(value) + b'\n')
    freeze = load_json(root / 'freeze.json')
    freeze['files'][name] = hashlib.sha256(path.read_bytes()).hexdigest()
    (root / 'freeze.json').write_bytes(canonical(freeze) + b'\n')


def test_frozen_corpus_counts_without_fitting_or_final_metrics():
    result = audit(CORPUS)
    assert result['cases'] == result['families'] == 360
    assert result['partitions'] == dict(development=180, calibration=90, evaluation=90)
    assert result['supplemental'] == dict(eligibility=8, invalid=8)
    assert not result['fit_performed'] and not result['evaluation_metrics_computed']
    assert result['freeze_sha256'] == '39c7b3245b5995d783c77b9dcea40b0e3df65c4055618d594cbebc264af2e7a1'
    assert len(result['development_support']) == 12
    assert all(row['families'] == 15 for row in result['development_support'].values())
    assert {name for name, row in result['development_support'].items() if not row['estimable']} == {
        'identity_exposure:corroborated', 'indexed_services:corroborated'}


def test_exact_reproduction_and_exclusive_output(tmp_path):
    spec = importlib.util.spec_from_file_location('s9_builder', ROOT / 'scripts/build_s9_corpus.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    generated = tmp_path / 'fresh'
    assert module.write_new(generated)['cases'] == 360
    for name in (*FILES, 'freeze.json'):
        assert (generated / name).read_bytes() == (CORPUS / name).read_bytes()
    with pytest.raises(FileExistsError):
        module.write_new(generated)


def test_claims_are_existing_observed_assertions_not_validity_labels():
    for cap, (code, _) in CLAIMS.items():
        assert INTERPRETATIONS[code][0:2] == (cap, 'FOUND')
    inputs = load_json(CORPUS / 'inputs.json')
    assert all('valid_observed_assertion' not in value and value['current_posture'] == 'UNKNOWN' for value in inputs)


@pytest.mark.parametrize('name', FILES)
def test_freeze_detects_any_file_drift(copied, name):
    with (copied / name).open('ab') as handle:
        handle.write(b' ')
    with pytest.raises(AuditError, match='Frozen file changed'):
        audit(copied)


@pytest.mark.parametrize('name', FILES)
def test_missing_file_is_never_silently_ignored(copied, name):
    (copied / name).unlink()
    with pytest.raises(AuditError):
        audit(copied)


@pytest.mark.parametrize('field,value', [
    ('expected_valid', True), ('case_id', 'leak'), ('partition', 'evaluation'),
    ('password', 'EXAMPLE-NOT-A-CREDENTIAL'), ('raw_response', 'text'),
    ('business_criticality', 'HIGH'), ('confidence', 0.9),
])
def test_input_rejects_label_business_and_sensitive_fields(field, value):
    row = load_json(CORPUS / 'inputs.json')[0]
    with pytest.raises(AuditError):
        inspect_input(row | {field: value})


@pytest.mark.parametrize('patch', [
    {'synthetic': 1}, {'synthetic': False}, {'current_posture': 'SAFE'},
    {'asset': 'outside.example.test'}, {'capability': ['email_posture']},
    {'observations': []}, {'observations': 'raw'}, {'version': 'unknown'},
    {'reference_at': '2026-10-22T12:00:00'}, {'reference_at': '2026-10-22T13:00:00+01:00'},
])
def test_unknown_or_malformed_projection_is_rejected(patch):
    with pytest.raises(AuditError):
        inspect_input(load_json(CORPUS / 'inputs.json')[0] | patch)


@pytest.mark.parametrize('patch', [
    {'source_id': 'SECRET'}, {'dependence_group': 'independent-because-model-says-so'},
    {'report': 1}, {'report': []}, {'coverage': ['COMPLETE']}, {'coverage': 'SAFE'},
    {'observed_at': '2026-10-23T12:00:00Z'}, {'label': True},
])
def test_observations_are_closed_safe_and_dated(patch):
    value = deepcopy(load_json(CORPUS / 'inputs.json')[0])
    value['observations'][0].update(patch)
    with pytest.raises(AuditError):
        inspect_input(value)


def test_dependent_copies_do_not_add_corroboration_and_conflicts_abstain():
    examples = load_json(CORPUS / 'supplemental.json')['eligibility']
    by_name = {case['name']: inspect_input(case['input']) for case in examples}
    assert by_name['dependent-copy'] == by_name['complete-single']
    assert by_name['independent-corroboration']['independent_groups'] == 2
    for name in ('partial', 'unavailable', 'unknown-report', 'conflict', 'expired'):
        assert not by_name[name]['eligible']
    value = deepcopy(examples[1]['input'])
    value['observations'][1]['report'] = False
    assert inspect_input(value)['reason'] == 'REPORT_CONFLICT'


def test_expiry_is_not_a_claim_about_freshness():
    value = deepcopy(load_json(CORPUS / 'inputs.json')[0])
    for obs in value['observations']:
        obs['observed_at'] = '2020-01-01T00:00:00Z'
    # The target is a dated historical assertion, not current posture. No
    # source-specific freshness window is fabricated by the corpus auditor.
    assert inspect_input(value)['eligible']
    value['expires_at'] = '2019-01-01T00:00:00Z'
    with pytest.raises(AuditError):
        inspect_input(value)


@pytest.mark.parametrize('mutation', ['family', 'source', 'group', 'case', 'index', 'partition', 'weight', 'groups'])
def test_manifest_cannot_mix_families_or_fabricate_weights(copied, mutation):
    rows = load_json(copied / 'manifest.json')
    inputs = load_json(copied / 'inputs.json')
    a = 0
    b = next(i for i, row in enumerate(rows) if row['partition'] != rows[a]['partition'])
    if mutation == 'family':
        rows[b]['family_id'] = rows[a]['family_id']
    elif mutation == 'case':
        rows[b]['case_id'] = rows[a]['case_id']
    elif mutation == 'source':
        inputs[b]['observations'][0]['source_id'] = inputs[a]['observations'][0]['source_id']
    elif mutation == 'group':
        inputs[b]['observations'][0]['dependence_group'] = inputs[a]['observations'][0]['dependence_group']
        rows[b]['source_groups'] = sorted({obs['dependence_group'] for obs in inputs[b]['observations']})
    elif mutation == 'index':
        rows[b]['input_index'] = True
    elif mutation == 'partition':
        rows[b]['partition'] = 'development' if rows[b]['partition'] != 'development' else 'evaluation'
    elif mutation == 'weight':
        rows[b]['family_weight'] = True
    elif mutation == 'groups':
        rows[b]['source_groups'] = []
    rows[b]['input_sha256'] = digest(inputs[b])
    reseal(copied, 'inputs.json', inputs)
    reseal(copied, 'manifest.json', rows)
    with pytest.raises(AuditError):
        audit(copied)


def test_relabelled_duplicate_input_is_rejected_even_with_new_case_id(copied):
    rows = load_json(copied / 'manifest.json')
    inputs = load_json(copied / 'inputs.json')
    inputs[1] = deepcopy(inputs[0])
    rows[1]['input_sha256'] = digest(inputs[1])
    rows[1]['source_groups'] = rows[0]['source_groups']
    reseal(copied, 'inputs.json', inputs)
    reseal(copied, 'manifest.json', rows)
    with pytest.raises(AuditError):
        audit(copied)


@pytest.mark.parametrize('mutation', ['nonboolean', 'world', 'business', 'alignment'])
def test_oracle_is_separate_typed_and_aligned(copied, mutation):
    rows = load_json(copied / 'oracle.json')
    if mutation == 'nonboolean':
        rows[0]['valid_observed_assertion'] = 1
    elif mutation == 'world':
        rows[0]['world_assertion_present'] = not rows[0]['valid_observed_assertion']
    elif mutation == 'business':
        rows[0]['severity_support'] = 'CRITICAL'
    else:
        rows[0]['case_id'] = '0' * 24
    reseal(copied, 'oracle.json', rows)
    with pytest.raises(AuditError):
        audit(copied)


def test_protocol_drift_and_forged_eligibility_oracle_fail(copied):
    values = protocol() | {'minimum_development_families': 1}
    reseal(copied, 'protocol.json', values)
    with pytest.raises(AuditError, match='Protocol drift'):
        audit(copied)
    reseal(copied, 'protocol.json', protocol())
    extra = load_json(copied / 'supplemental.json')
    extra['eligibility'][0]['expected']['eligible'] = 1
    reseal(copied, 'supplemental.json', extra)
    with pytest.raises(AuditError):
        audit(copied)


@pytest.mark.parametrize('payload', ['{"x":1,"x":2}', '{"x":NaN}', '{"x":Infinity}', 'not-json'])
def test_parser_rejects_ambiguous_json(tmp_path, payload):
    path = tmp_path / 'bad.json'
    path.write_text(payload, encoding='utf-8')
    with pytest.raises(AuditError):
        load_json(path)
