"""No calibrated S/E exists: real composition abstains; math trials are explicit."""
from copy import deepcopy
from fractions import Fraction as F
from pathlib import Path

import pytest

from ixtli.assessment_contracts import INTERPRETATIONS, Reference, finding_id
from ixtli.catalog import CAPABILITY_CONTRACTS
from ixtli.confidence import training_views
from ixtli.corpus_audit import digest, load_json
from ixtli.priority import (ArithmeticVector as V, PriorityError, RUBRICS,
    arithmetic_trial, compose, decimal_unit, product, rank_assessment, sensitivity_trial)

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def input_value():
    return next(row['input'] for row in training_views(ROOT/'tests/fixtures/s9/v1')['development']
                if row['input']['capability']=='email_posture')


@pytest.fixture
def profile():
    return load_json(ROOT/'docs/evidence/S9_confidence_profile_v1.json')


def finding(code='MAIL_RECORD_SIGNAL', value=None, index=None):
    cap, status, category = INTERPRETATIONS[code]
    op = next(op for op, entry in CAPABILITY_CONTRACTS.items() if entry['capability']==cap)
    asset = CAPABILITY_CONTRACTS[op]['assets'][0] if value is None else value['asset']
    ref=Reference(job_id='job-1',asset=asset,operation=op,kind='INDIVIDUAL',
                  observation_index=index,observed_at='2026-10-21T12:00:00Z' if value is None else value['observations'][0]['observed_at'],
                  expires_at='2026-10-29T12:00:00Z',input_digest='a'*64 if value is None else digest(value))
    return dict(id=finding_id(asset,cap,code,[ref]), asset=asset,capability=cap,code=code,
                conclusion=status,classification=category,references=[ref.model_dump()])


def assessment(row, state='INSUFFICIENT_INFORMATION'):
    return dict(job_id='job-1',asset=row['asset'],operation=row['references'][0]['operation'],
                reference_at='2026-10-22T12:00:00Z',state=state,findings=[row])


@pytest.mark.parametrize('code', list(INTERPRETATIONS))
def test_all_codes_have_requirements_but_no_numeric_rule(code):
    assert not RUBRICS[code]['numeric_rule_enabled']
    row=compose(finding(code),'2026-10-22T12:00:00Z')
    assert row['components']['technical_priority'] is None
    assert row['components']['severity'] is row['components']['exposure'] is None
    assert row['components']['business_criticality'] is None


def test_trusted_confidence_is_kept_but_never_invents_severity(input_value,profile):
    row=finding(value=input_value)
    output=compose(row,input_value['reference_at'],input_value,profile)
    assert output['components']['confidence'] is not None
    assert output['components']['technical_priority'] is None
    assert output['reason']=='RUBRIC_PROFILE_NOT_AVAILABLE'
    assert compose(row,input_value['reference_at'],input_value,profile,{'trusted':True})['reason']=='RUBRIC_PROFILE_INVALID'


@pytest.mark.parametrize('bad',[True,'0.5',float('nan'),float('inf'),-0.1,1.1,10**1000,None])
def test_decimal_adapter_rejects_unsafe_values(bad):
    with pytest.raises(PriorityError): decimal_unit(bad)


def test_exact_product_zero_one_and_decimal_conversion():
    assert product(F(1,2),F(3,4),F(1,4))==F(3,32)
    assert product(F(0),F(1),F(1))==0
    assert product(F(1),F(1),F(1))==1
    assert decimal_unit(0.1)==F(1,10)
    for bad in (True,0.5,None,F(-1),F(2)):
        with pytest.raises(PriorityError): product(bad,F(1),F(1))


def test_precomputed_components_are_discarded(input_value,profile):
    row=finding(value=input_value)
    row['components']=dict(confidence=1.0,severity=1.0,exposure=1.0,technical_priority=1.0,
                           profile_version='s9-experimental-v1',absence_reason=None)
    output=rank_assessment(assessment(row,'CALCULABLE'),{row['id']:input_value},profile)
    assert output['state']=='INSUFFICIENT_INFORMATION'
    assert output['recommendations']==output['calculable']==[]
    assert output['pending'][0]['components']['technical_priority'] is None
    assert len(output['pending'])==1


@pytest.mark.parametrize('mutation',['digest','asset','date','expiry','index','profile'])
def test_confidence_requires_matching_projection_and_profile(input_value,profile,mutation):
    row=finding(value=input_value,index=19 if mutation=='index' else None)
    value=deepcopy(input_value)
    if mutation=='digest': value['observations'][0]['source_id']='0'*24
    elif mutation=='asset': value['asset']='api.demo.example.test'
    elif mutation=='date': value['reference_at']='2026-10-22T13:00:00Z'
    elif mutation=='expiry': value['expires_at']='2026-10-30T12:00:00Z'
    elif mutation=='profile': profile=profile|{'method':'unknown'}
    result=compose(row,input_value['reference_at'],value,profile)
    assert result['components']['confidence'] is None
    assert result['components']['technical_priority'] is None


def test_malformed_projection_dates_fail_closed_after_digest_binding(input_value,profile):
    for field in ('reference_at','expires_at','observed_at'):
        value=deepcopy(input_value)
        if field=='observed_at': value['observations'][0][field]=None
        else: value[field]=None
        row=finding(value=input_value)
        ref=Reference.model_validate(row['references'][0]|{'input_digest':digest(value)})
        row['references']=[ref.model_dump()]
        row['id']=finding_id(row['asset'],row['capability'],row['code'],[ref])
        output=compose(row,input_value['reference_at'],value,profile)
        assert output['reason']=='CONFIDENCE_INPUT_MISMATCH'
        assert output['components']['confidence'] is None


def test_two_unsupported_strata_still_abstain(profile):
    rows=training_views(ROOT/'tests/fixtures/s9/v1')['development']
    for cap in ('identity_exposure','indexed_services'):
        value=next(r['input'] for r in rows if r['input']['capability']==cap and len(r['input']['observations'])==2)
        code=next(c for c,(cp,st,_) in INTERPRETATIONS.items() if cp==cap and st=='FOUND')
        result=compose(finding(code,value),value['reference_at'],value,profile)
        assert result['reason']=='STRATUM_UNSUPPORTED'
        assert result['components']['confidence'] is None


@pytest.mark.parametrize('patch',[
    {'job_id':'different'},{'asset':'api.demo.example.test'},{'business_criticality':'HIGH'},
    {'reference_at':'2026-10-29T12:00:00Z'},{'reference_at':'2026-10-20T12:00:00Z'},
    {'mode':'LAB_VERIFY'},
])
def test_mixed_or_invalid_context_never_emits_recommendations(patch):
    with pytest.raises(PriorityError): rank_assessment(assessment(finding())|patch)


def test_no_applicable_or_missing_findings_does_not_mean_safe():
    output=rank_assessment(assessment(finding('CT_HISTORICAL_SIGNAL')))
    assert output['state']=='NOT_APPLICABLE' and output['current_posture']=='UNKNOWN'
    assert output['recommendations']==[] and len(output['informational'])==1
    value=assessment(finding())|{'state':'UNAVAILABLE','findings':[]}
    assert rank_assessment(value)['state']=='UNAVAILABLE'
    with pytest.raises(PriorityError): rank_assessment(assessment(finding()),{'unknown-id':{}})


def test_standalone_composition_rejects_foreign_jobs_and_wrong_guided_ordinal():
    row=finding()
    extra=deepcopy(row['references'][0])
    extra['job_id']='another-job'
    extra['observation_index']=1
    refs=[Reference.model_validate(r) for r in [row['references'][0],extra]]
    row['references']=[r.model_dump() for r in refs]
    row['id']=finding_id(row['asset'],row['capability'],row['code'],refs)
    with pytest.raises(PriorityError): compose(row,'2026-10-22T12:00:00Z')
    row=finding()
    ref=Reference.model_validate(row['references'][0]|{'kind':'GUIDED','ordinal':3})
    row['references']=[ref.model_dump()]
    row['id']=finding_id(row['asset'],row['capability'],row['code'],[ref])
    with pytest.raises(PriorityError): compose(row,'2026-10-22T12:00:00Z')


def test_result_keeps_semantic_codes_and_source_references():
    row=finding()
    result=rank_assessment(assessment(row))['pending'][0]
    assert result['code']==row['code'] and result['capability']==row['capability']
    assert result['conclusion']=='FOUND' and result['asset']==row['asset']
    assert result['references']==[Reference.model_validate(r).model_dump() for r in row['references']]


def vectors():
    return [V(c*64,F(1),F(1),F(n,100)) for c,n in [('d',48),('b',50),('a',50),('c',49)]]


def test_arithmetic_ranking_is_explicitly_a_trial_and_keeps_every_vector():
    trial=arithmetic_trial(vectors())
    assert trial==arithmetic_trial(list(reversed(vectors())))
    assert trial['experiment']=='CONSTRUCTED_ARITHMETIC_ONLY'
    assert [r['id'][0] for r in trial['ordered']]==['a','b','c','d']
    assert [i[0] for i in trial['top3']]==['a','b','c']
    assert trial['ties']==[['a'*64,'b'*64]]
    assert len(trial['ordered'])==4
    assert arithmetic_trial([])['top3']==[]


def test_sensitivity_records_real_order_changes_without_tuning():
    output=sensitivity_trial(vectors())
    assert len(output['changes'])==24
    assert output==sensitivity_trial(list(reversed(vectors())))
    assert any(change['order_changed'] for change in output['changes'])
    assert any(change['top3_changed'] for change in output['changes'])
    assert {tuple(c['factor']) for c in output['changes']}=={(19,20),(21,20)}
    assert sensitivity_trial([V('a'*64,F(1),F(1),F(1))])['changes'][1]['trial']['ordered'][0]['priority']==[1,1]


@pytest.mark.parametrize('values',[ [V('a'*64,F(1),F(1),F(1))]*2,
    [V('not-an-id',F(1),F(1),F(1))], [V('a'*64,F(1),None,F(1))],
    [V('a'*64,F(1),F(1),F(1))]*81, [True] ])
def test_trials_reject_malformed_or_duplicated_vectors(values):
    with pytest.raises(PriorityError): arithmetic_trial(values)
