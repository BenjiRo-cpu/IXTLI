"""Constructed structural examples, never measured confidence or risk values."""
from copy import deepcopy

import pytest
from pydantic import ValidationError

from ixtli.assessment_contracts import (
    Assessment, Components, Finding, Reference, INTERPRETATIONS, finding_id,
)
from ixtli.catalog import CAPABILITY_CONTRACTS
from ixtli.workflow_contract import plan_for


def reference(operation='email_posture', asset='demo.example.test', guided=False, ordinal=0):
    return dict(job_id='job-1', asset=asset, operation=operation,
                kind='GUIDED' if guided else 'INDIVIDUAL', ordinal=ordinal if guided else None,
                observed_at='2026-10-21T12:00:00Z', expires_at='2026-10-28T12:00:00Z',
                input_digest='a' * 64)


def finding(code='MAIL_RECORD_SIGNAL', refs=None, components=None):
    cap, conclusion, classification = INTERPRETATIONS[code]
    if refs is None:
        op = next(op for op, entry in CAPABILITY_CONTRACTS.items() if entry['capability'] == cap)
        refs = [reference(op, CAPABILITY_CONTRACTS[op]['assets'][0])]
    refs = [Reference.model_validate(ref) for ref in refs]
    asset = refs[0].asset
    return dict(id=finding_id(asset, cap, code, refs), asset=asset, capability=cap,
                code=code, conclusion=conclusion, classification=classification,
                references=[ref.model_dump() for ref in refs], components=components or {})


def assessment(row=None, guided=False):
    row = finding() if row is None else row
    return dict(job_id='job-1', asset=row['asset'], operation='guided_review' if guided else row['references'][0]['operation'],
                reference_at='2026-10-22T12:00:00Z', state='INSUFFICIENT_INFORMATION', findings=[row])


@pytest.mark.parametrize('code', list(INTERPRETATIONS))
def test_all_six_capabilities_and_conclusions_are_structural_only(code):
    row = finding(code)
    value = Assessment.model_validate(assessment(row))
    assert value.findings[0].components.confidence is None
    assert value.findings[0].components.technical_priority is None
    assert value.business_criticality is None and value.current_posture == 'UNKNOWN'
    assert Assessment.model_validate_json(value.model_dump_json()) == value


@pytest.mark.parametrize('asset', ['demo.example.test', 'api.demo.example.test', '192.0.2.10',
                                   'repo:synthetic/demo', 'identity:synthetic/persona-01'])
def test_guided_refs_follow_the_actual_compatible_plan(asset):
    for ordinal, op in enumerate(plan_for(asset)):
        cap = CAPABILITY_CONTRACTS[op]['capability']
        code = next(code for code, entry in INTERPRETATIONS.items() if entry[0] == cap)
        row = finding(code, [reference(op, asset, True, ordinal)])
        assert Assessment.model_validate(assessment(row, True)).findings


@pytest.mark.parametrize('bad', [float('nan'), float('inf'), -float('inf'), True, False, '0.5', -0.01, 1.01])
@pytest.mark.parametrize('field', ['confidence', 'severity', 'exposure', 'technical_priority'])
def test_rejects_invalid_numeric_components(field, bad):
    with pytest.raises(ValidationError):
        Components.model_validate({field: bad, 'profile_version': 's9-experimental-v1'})


def test_zero_is_present_not_missing_and_calculable_requires_priority():
    # These zeroes are constructed, not a computed or calibrated assessment.
    complete = dict(confidence=0.0, severity=0.0, exposure=0.0, technical_priority=0.0,
                    profile_version='s9-experimental-v1', absence_reason=None)
    value = assessment(finding(components=complete))
    value['state'] = 'CALCULABLE'
    assert Assessment.model_validate(value).findings[0].components.technical_priority == 0
    value['state'] = 'INSUFFICIENT_INFORMATION'
    with pytest.raises(ValidationError):
        Assessment.model_validate(value)
    value = assessment()
    value['state'] = 'CALCULABLE'
    with pytest.raises(ValidationError):
        Assessment.model_validate(value)


@pytest.mark.parametrize('patch', [
    {'confidence': 0.3}, {'profile_version': 'unknown'}, {'business_criticality': 1},
    {'technical_priority': 0.5, 'profile_version': 's9-experimental-v1'},
    {'absence_reason': None}, {'absence_reason': 'MODEL_SAYS_SAFE'}, {'raw': 'provider text'},
])
def test_components_cannot_claim_profile_or_completeness(patch):
    with pytest.raises(ValidationError):
        Components.model_validate(patch)


@pytest.mark.parametrize('patch', [
    {'ordinal': 0}, {'kind': 'GUIDED'}, {'ordinal': True}, {'observation_index': True},
    {'observation_index': 20}, {'input_digest': 'RAW'}, {'operation': 'scan'},
    {'observed_at': '2026-10-21T12:00:00'}, {'expires_at': '2026-10-21T12:00:00Z'},
    {'asset': 'other.example.test'}, {'payload': 'provider text'}, {'job_id': ''},
])
def test_reference_rejects_malformed_or_expanded_input(patch):
    with pytest.raises(ValidationError):
        Reference.model_validate(reference() | patch)


@pytest.mark.parametrize('patch', [
    {'asset': 'api.demo.example.test'}, {'capability': 'identity_exposure'},
    {'code': 'MODEL_SAYS_SAFE'}, {'conclusion': 'NO_SIGNAL'},
    {'classification': 'INFORMATIONAL'}, {'id': 'b' * 64},
    {'references': []}, {'raw': 'provider text'},
])
def test_finding_enforces_interpretation_scope_and_identity(patch):
    with pytest.raises(ValidationError):
        Finding.model_validate(finding() | patch)


def test_duplicate_references_and_duplicate_findings_are_rejected():
    ref = reference()
    with pytest.raises(ValidationError):
        Finding.model_validate(finding(refs=[ref, ref]))
    value = assessment()
    value['findings'] *= 2
    with pytest.raises(ValidationError):
        Assessment.model_validate(value)


def test_same_locator_with_changed_digest_or_retention_is_still_duplicate():
    ref = reference()
    for patch in [{'input_digest': 'b' * 64}, {'expires_at': '2026-10-29T12:00:00Z'}]:
        with pytest.raises(ValidationError):
            Finding.model_validate(finding(refs=[ref, ref | patch]))


def test_reference_time_boundary_and_profile_requirements():
    value = assessment()
    value['reference_at'] = value['findings'][0]['references'][0]['observed_at']
    assert Assessment.model_validate(value)
    partial = Components(confidence=0.0, profile_version='s9-experimental-v1',
                         absence_reason='INSUFFICIENT_EVIDENCE')
    assert partial.confidence == 0.0 and partial.technical_priority is None
    with pytest.raises(ValidationError):
        Components(confidence=0.0, profile_version='s9-experimental-v1', absence_reason=None)


def test_reference_limits_and_strict_fields_at_each_level():
    with pytest.raises(ValidationError):
        Finding.model_validate(finding() | {'references': [reference()] * 5})
    with pytest.raises(ValidationError):
        Reference.model_validate(reference(guided=True) | {'ordinal': 4})
    with pytest.raises(ValidationError):
        Assessment.model_validate(assessment() | {'findings': 'not-a-list'})


def test_ids_ignore_execution_order_but_distinguish_atomic_rows():
    first = reference()
    second = reference() | {'observation_index': 1, 'input_digest': 'b' * 64}
    before = finding(refs=[first, second])['id']
    modified = [Reference.model_validate(ref | {'job_id': 'another-job', 'expires_at': '2026-10-29T12:00:00Z'}) for ref in [second, first]]
    assert finding_id('demo.example.test', 'email_posture', 'MAIL_RECORD_SIGNAL', modified) == before
    assert finding(refs=[first])['id'] != finding(refs=[first | {'observation_index': 1}])['id']
    canonical = reference() | {'observed_at': '2026-10-21T13:00:00+01:00'}
    assert finding(refs=[canonical])['id'] == finding(refs=[first])['id']


@pytest.mark.parametrize('patch', [
    {'asset': 'api.demo.example.test'}, {'job_id': 'other-job'}, {'mode': 'LAB_VERIFY'},
    {'version': 'assessment-v999'}, {'synthetic': 1}, {'synthetic': False},
    {'current_posture': 'SAFE'}, {'business_criticality': 'HIGH'}, {'state': 'SAFE'},
    {'reference_at': '2026-10-21T11:59:59Z'}, {'reference_at': '2026-10-28T12:00:00Z'},
    {'raw': 'provider text'}, {'operation': 'indexed_services'},
])
def test_assessment_rejects_inconsistent_claims(patch):
    with pytest.raises(ValidationError):
        Assessment.model_validate(assessment() | patch)


def test_guided_plan_and_kind_cannot_be_faked():
    row = finding(refs=[reference(guided=True, ordinal=3)])
    with pytest.raises(ValidationError):
        Assessment.model_validate(assessment(row, True))
    with pytest.raises(ValidationError):
        Assessment.model_validate(assessment(finding(), True))
    row = finding('IDENTITY_REPORTED_EXPOSURE', [reference('identity_exposure', 'identity:synthetic/persona-01', True, 3)])
    with pytest.raises(ValidationError):
        Assessment.model_validate(assessment(row, True))


def test_unavailable_and_not_applicable_are_not_safety_claims():
    value = assessment(finding('ASSET_ASSOCIATION')) | {'state': 'NOT_APPLICABLE'}
    assert Assessment.model_validate(value).current_posture == 'UNKNOWN'
    with pytest.raises(ValidationError):
        Assessment.model_validate(value | {'findings': []})
    value = assessment() | {'state': 'UNAVAILABLE', 'findings': []}
    assert Assessment.model_validate(value).findings == []
    with pytest.raises(ValidationError):
        Assessment.model_validate(assessment() | {'state': 'UNAVAILABLE'})


@pytest.mark.parametrize('code', ['ASSET_ASSOCIATION', 'CT_HISTORICAL_SIGNAL', 'MAIL_UNCERTAIN'])
def test_informational_and_uncertain_findings_cannot_have_priority(code):
    values = dict(confidence=0.5, severity=0.5, exposure=0.5, technical_priority=0.5,
                  profile_version='s9-experimental-v1', absence_reason=None)
    with pytest.raises(ValidationError):
        Finding.model_validate(finding(code, components=values))


def test_bounds_and_revalidation_of_mutated_instances():
    value = assessment()
    with pytest.raises(ValidationError):
        Assessment.model_validate(value | {'findings': [deepcopy(value['findings'][0]) for _ in range(81)]})
    row = Finding.model_validate(finding())
    row.asset = 'other.example.test'
    with pytest.raises(ValidationError):
        Assessment.model_validate(value | {'findings': [row]})
