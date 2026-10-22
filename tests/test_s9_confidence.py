"""Synthetic fitting tests; no final evaluation predictions or metrics."""
from copy import deepcopy
from fractions import Fraction as F
import hashlib
from pathlib import Path
import shutil

import pytest

from ixtli.confidence import (FREEZE, TRUSTED_PROFILE, fit, fit_corpus, fraction,
    interpolate, pava, predict, project_training, training_views, validate_profile)
from ixtli.corpus_audit import AuditError, audit, canonical, digest, load_json

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / 'tests/fixtures/s9/v1'


@pytest.fixture
def profile():
    return load_json(ROOT / 'docs/evidence/S9_confidence_profile_v1.json')


def test_frozen_fit_is_reproducible_without_evaluation(profile):
    a, b = fit_corpus(CORPUS), fit_corpus(CORPUS)
    assert a == b == profile
    validate_profile(profile)
    assert profile['profile_sha256'] == TRUSTED_PROFILE
    assert profile['freeze_sha256'] == FREEZE
    assert profile['baseline'] == [79, 90]
    assert profile['calibration_used'] == 76
    assert profile['strata']['email_posture:single']['probability'] == [11, 17]
    assert {key for key, row in profile['strata'].items() if row['probability'] is None} == {
        'identity_exposure:corroborated', 'indexed_services:corroborated'}


@pytest.mark.parametrize('rows,expected', [
    ([(F(1,4),F(1),F(1)), (F(1,4),F(0),F(1))], [(F(1,4),F(1,2))]),
    ([(F(1,4),F(1),F(1)), (F(1,2),F(0),F(1)), (F(3,4),F(0),F(1))], [(F(1,2),F(1,3))]),
    ([(F(1,4),F(0),F(1)), (F(3,4),F(1),F(1))], [(F(1,4),F(0)),(F(3,4),F(1))]),
    ([(F(1,4),F(1),F(3)), (F(3,4),F(0),F(1))], [(F(3,8),F(3,4))]),
])
def test_exact_pava_ties_merges_weights_and_monotonicity(rows, expected):
    assert pava(rows) == expected
    assert pava(list(reversed(rows))) == expected


def test_interpolation_clamps_endpoints_and_preserves_zero():
    knots = [(F(1,4),F(0)), (F(3,4),F(1))]
    assert interpolate(knots,F(0)) == 0
    assert interpolate(knots,F(1,2)) == F(1,2)
    assert interpolate(knots,F(1)) == 1
    assert interpolate([(F(1,2),F(1,3))], F(0)) == F(1,3)
    with pytest.raises(AuditError):
        interpolate([], F(0))


@pytest.mark.parametrize('bad', [[True,2], [1,0], [-1,2], [3,2], [2,4], ['1',2], [1], [1,10**13]])
def test_strict_rational_profile_values(bad):
    with pytest.raises(AuditError):
        fraction(bad)


def test_only_training_inputs_are_predicted_and_abstentions_preserved(profile):
    views = training_views(CORPUS)
    assert {len(views['development']),len(views['calibration'])} == {180,90}
    for row in views['development']:
        result = predict(row['input'], profile)
        if row['input']['capability'] in ('identity_exposure','indexed_services') and len(row['input']['observations']) == 2:
            assert result == {'confidence':None,'reason':'STRATUM_UNSUPPORTED'}
        else:
            assert result['reason'] is None and 0 <= result['confidence'] <= 1
    extras = load_json(CORPUS / 'supplemental.json')
    by_name = {case['name']:predict(case['input'],profile) for case in extras['eligibility']}
    assert by_name['complete-single'] == by_name['dependent-copy']
    for name in ('partial','unavailable','unknown-report','conflict','expired'):
        assert by_name[name]['confidence'] is None
    for row in extras['invalid']:
        assert predict(row['input'],profile) == {'confidence':None,'reason':'INPUT_INVALID'}


@pytest.mark.parametrize('change', ['method','freeze','baseline','support','knots','extra','version'])
def test_profiles_fail_closed_even_if_resealed(profile,change):
    bad = deepcopy(profile)
    if change == 'method': bad['method']='provider-selected'
    elif change == 'freeze': bad['freeze_sha256']='0'*64
    elif change == 'baseline': bad['baseline']=[0,1]
    elif change == 'support': bad['strata']['identity_exposure:corroborated']['probability']=[1,1]
    elif change == 'knots': bad['knots'].reverse()
    elif change == 'extra': bad['provider_prompt']='text'
    else: bad['version']='unknown'
    bad['profile_sha256']=digest({k:v for k,v in bad.items() if k!='profile_sha256'})
    value=training_views(CORPUS)['development'][0]['input']
    assert predict(value,bad) == {'confidence':None,'reason':'PROFILE_INVALID'}
    assert predict(value,None)['confidence'] is None


def test_structural_validation_checks_math_beyond_trusted_hash(profile):
    for change in ('laplace','monotonic','baseline','denominator'):
        bad=deepcopy(profile)
        if change=='laplace': bad['strata']['email_posture:single']['probability']=[1,2]
        elif change=='monotonic': bad['knots'].reverse()
        elif change=='baseline': bad['baseline']=[1,2]
        else: bad['knots'][0][0]=[1,0]
        bad['profile_sha256']=digest({k:v for k,v in bad.items() if k!='profile_sha256'})
        with pytest.raises(AuditError):
            validate_profile(bad,expected_digest=bad['profile_sha256'])


def test_fit_cannot_accept_wrong_partition_duplicates_or_missing_calibration_class():
    views=training_views(CORPUS)
    bad=deepcopy(views['development'])
    bad[0]['partition']='evaluation'
    with pytest.raises(AuditError): fit(bad,views['calibration'])
    with pytest.raises(AuditError): fit(views['development']*2,views['calibration'])
    bad=deepcopy(views['calibration'])
    for row in bad: row['valid']=True
    with pytest.raises(AuditError,match='both classes'): fit(views['development'],bad)
    with pytest.raises(AuditError): fit(views['development'],[])


def test_small_manual_support_and_missing_strata_abstain():
    views=training_views(CORPUS)
    dev=[r for r in views['development'] if r['input']['capability']=='email_posture']
    cal=[r for r in views['calibration'] if r['input']['capability']=='email_posture']
    model=fit(dev,cal)
    assert model['strata']['asset_correlation:single']['probability'] is None
    sparse=([r for r in views['development'] if r['input']['capability']!='email_posture']
            +[r for r in dev if len(r['input']['observations'])==1][:9]
            +[r for r in dev if len(r['input']['observations'])==2])
    model=fit(sparse,views['calibration'])
    assert model['strata']['email_posture:single']['probability'] is None


def test_final_labels_cannot_change_projected_fit_but_trusted_freeze_still_enforced(tmp_path,profile):
    target=tmp_path/'copy'
    shutil.copytree(CORPUS,target)
    values,truth,manifest=[load_json(target/name) for name in ('inputs.json','oracle.json','manifest.json')]
    for label,entry in zip(truth,manifest):
        if entry['partition']=='evaluation':
            label['valid_observed_assertion']=not label['valid_observed_assertion']
            label['world_assertion_present']=label['valid_observed_assertion']
    encoded=canonical(truth)+b'\n'
    (target/'oracle.json').write_bytes(encoded)
    freeze=load_json(target/'freeze.json')
    freeze['files']['oracle.json']=hashlib.sha256(encoded).hexdigest()
    (target/'freeze.json').write_bytes(canonical(freeze)+b'\n')
    audit(target)  # semantic integrity of the test copy, not trusted provenance
    views=project_training(values,truth,manifest)
    assert fit(views['development'],views['calibration']) == profile
    with pytest.raises(AuditError,match='Untrusted corpus freeze'):
        fit_corpus(target)
