"""Experimental composition and arithmetic trials; no operational rubric.

No verified numerical S/E rubric exists yet. Composition therefore abstains
from P. Arithmetic trials demonstrate algorithms only, never evidence or risk.
Permission/HMAC verification remains an integration responsibility.
"""
from dataclasses import dataclass
from fractions import Fraction
import math
import re
from types import MappingProxyType

from .assessment_contracts import Assessment, Components, Finding, INTERPRETATIONS
from .confidence import predict, TRUSTED_PROFILE
from .corpus_audit import digest
from .passive_contracts import canonical_date, seconds

VERSION = 'priority-synthetic-v1'
_REQUIREMENTS = {
    'email_posture': ('VERIFIED_MAIL_CONSEQUENCE', 'VERIFIED_MAIL_EXPOSURE'),
    'indexed_services': ('VERIFIED_SERVICE_CONSEQUENCE', 'VERIFIED_SERVICE_EXPOSURE'),
    'identity_exposure': ('VERIFIED_IDENTITY_CONSEQUENCE', 'VERIFIED_IDENTITY_EXPOSURE'),
    'repository_signals': ('VERIFIED_REPOSITORY_CONSEQUENCE', 'VERIFIED_REPOSITORY_EXPOSURE'),
}
RUBRICS = MappingProxyType({code: MappingProxyType({
    'version': 'rubric-requirements-v1', 'numeric_rule_enabled': False,
    'severity_requirement': 'NOT_APPLICABLE' if category == 'INFORMATIONAL' else
        'RESOLVE_UNCERTAINTY' if category == 'UNCERTAIN' else _REQUIREMENTS[cap][0],
    'exposure_requirement': 'NOT_APPLICABLE' if category == 'INFORMATIONAL' else
        'RESOLVE_UNCERTAINTY' if category == 'UNCERTAIN' else _REQUIREMENTS[cap][1],
}) for code, (cap, _, category) in INTERPRETATIONS.items()})


class PriorityError(ValueError):
    """Fixed, non-reflecting errors for callers at integration boundaries."""


def require(condition):
    if not condition:
        raise PriorityError('Entrada de prioridad fuera del contrato')


def decimal_unit(value):
    """Adapter for an already validated numeric contract, never free text."""
    require(type(value) in (int, float) and 0 <= value <= 1 and math.isfinite(value))
    return Fraction(str(value))


def product(c, s, e):
    require(all(type(value) is Fraction and 0 <= value <= 1 for value in (c, s, e)))
    return c * s * e


def _finding(value, reference_at):
    try:
        row = Finding.model_validate(value.model_dump() if isinstance(value, Finding) else value)
        cutoff = seconds(reference_at)
        require(len({ref.job_id for ref in row.references}) == 1)
        require(len({ref.kind for ref in row.references}) == 1)
        from .workflow_contract import plan_for
        plan = plan_for(row.asset)
        require(all(ref.kind != 'GUIDED' or (ref.ordinal < len(plan) and plan[ref.ordinal] == ref.operation)
                    for ref in row.references))
        require(all(seconds(ref.observed_at) <= cutoff < seconds(ref.expires_at) for ref in row.references))
        return row
    except (ValueError, TypeError, AttributeError, KeyError, OverflowError):
        raise PriorityError('Hallazgo o vigencia inválidos') from None


def compose(finding, reference_at, confidence_input=None, confidence_profile=None, rubric_profile=None):
    row = _finding(finding, reference_at)
    c, c_reason = None, 'CONFIDENCE_UNAVAILABLE'
    if confidence_input is not None:
        # Structural binding to the safe experimental projection, not proof of
        # provenance or authenticity. F5 must derive it from verified evidence.
        try:
            bound = (confidence_input['asset'] == row.asset
                     and confidence_input['capability'] == row.capability
                     and confidence_input['assertion_code'] == row.code
                     and seconds(confidence_input['reference_at']) == seconds(reference_at)
                     and all(ref.input_digest == digest(confidence_input)
                             and seconds(ref.expires_at) == seconds(confidence_input['expires_at'])
                             and any(seconds(ref.observed_at) == seconds(obs['observed_at'])
                                     for obs in confidence_input['observations'])
                             and (ref.observation_index is None or
                                  ref.observation_index < len(confidence_input['observations'])
                                  and seconds(ref.observed_at) == seconds(confidence_input['observations'][ref.observation_index]['observed_at']))
                             for ref in row.references))
        except (ValueError, TypeError, AttributeError, KeyError, OverflowError):
            bound = False
        if not bound:
            c_reason = 'CONFIDENCE_INPUT_MISMATCH'
        else:
            result = predict(confidence_input, confidence_profile)
            c, c_reason = result['confidence'], result['reason']
    if row.classification == 'INFORMATIONAL':
        reason, absence = 'NOT_APPLICABLE', 'UNSUPPORTED_FINDING'
    elif row.classification == 'UNCERTAIN':
        c = None
        reason, absence = 'INSUFFICIENT_INFORMATION', 'INSUFFICIENT_EVIDENCE'
    elif c is None:
        reason, absence = c_reason, 'INSUFFICIENT_EVIDENCE'
    else:
        reason = 'RUBRIC_PROFILE_NOT_AVAILABLE' if rubric_profile is None else 'RUBRIC_PROFILE_INVALID'
        absence = 'PROFILE_NOT_AVAILABLE'
    # Incoming Components, including an apparently complete P, are discarded.
    components = Components(confidence=c, profile_version='s9-experimental-v1' if c is not None else None,
                            absence_reason=absence)
    return {'id': row.id, 'asset': row.asset, 'capability': row.capability,
            'code': row.code, 'conclusion': row.conclusion,
            'classification': row.classification, 'reason': reason,
            'components': components.model_dump(),
            'confidence_profile_sha256': TRUSTED_PROFILE if c is not None else None,
            'rubric_version': RUBRICS[row.code]['version'], 'numeric_rubric_sha256': None,
            'references': [ref.model_dump() for ref in row.references]}


def rank_assessment(assessment, confidence_inputs=None, confidence_profile=None, rubric_profile=None):
    try:
        value = Assessment.model_validate(assessment.model_dump() if isinstance(assessment, Assessment) else assessment)
    except (ValueError, TypeError, AttributeError, KeyError, OverflowError):
        raise PriorityError('Evaluación de prioridad inválida') from None
    inputs = {} if confidence_inputs is None else confidence_inputs
    require(type(inputs) is dict and set(inputs) <= {f.id for f in value.findings})
    information, pending = [], []
    for finding in sorted(value.findings, key=lambda f: f.id):
        row = compose(finding, value.reference_at, inputs.get(finding.id), confidence_profile, rubric_profile)
        (information if finding.classification == 'INFORMATIONAL' else pending).append(row)
    state = 'UNAVAILABLE' if value.state == 'UNAVAILABLE' else (
        'NOT_APPLICABLE' if information and not pending else 'INSUFFICIENT_INFORMATION')
    return {'version': VERSION, 'job_id': value.job_id, 'asset': value.asset,
            'reference_at': canonical_date(value.reference_at), 'state': state,
            'current_posture': 'UNKNOWN', 'business_criticality': None,
            'calculable': [], 'informational': information, 'pending': pending, 'recommendations': []}


@dataclass(frozen=True)
class ArithmeticVector:
    """Constructed math fixture. Not a Finding, rubric or evidence envelope."""
    id: str
    c: Fraction
    s: Fraction
    e: Fraction


def _vectors(vectors):
    require(type(vectors) is list and len(vectors) <= 80)
    require(all(type(v) is ArithmeticVector and type(v.id) is str
                and re.fullmatch('[0-9a-f]{64}', v.id) for v in vectors))
    require(len({v.id for v in vectors}) == len(vectors))
    for v in vectors:
        product(v.c, v.s, v.e)


def arithmetic_trial(vectors):
    _vectors(vectors)
    ordered = sorted(((v.id, product(v.c, v.s, v.e)) for v in vectors), key=lambda item: (-item[1], item[0]))
    ties = {}
    for ident, score in ordered:
        ties.setdefault(score, []).append(ident)
    return {'experiment': 'CONSTRUCTED_ARITHMETIC_ONLY',
            'ordered': [{'id': ident, 'priority': [score.numerator, score.denominator]} for ident, score in ordered],
            'top3': [ident for ident, _ in ordered[:3]],
            'ties': [ids for ids in ties.values() if len(ids) > 1]}


def sensitivity_trial(vectors):
    _vectors(vectors)
    base = arithmetic_trial(vectors)
    changes = []
    for vector in sorted(vectors, key=lambda v: v.id):
        for dimension in ('c', 's', 'e'):
            for factor in (Fraction(19, 20), Fraction(21, 20)):
                values = {'c': vector.c, 's': vector.s, 'e': vector.e}
                values[dimension] = min(Fraction(1), values[dimension] * factor)
                replacement = ArithmeticVector(vector.id, **values)
                trial = arithmetic_trial([replacement if v.id == vector.id else v for v in vectors])
                changes.append({'id': vector.id, 'dimension': dimension,
                                'factor': [factor.numerator, factor.denominator],
                                'order_changed': [r['id'] for r in trial['ordered']] != [r['id'] for r in base['ordered']],
                                'top3_changed': trial['top3'] != base['top3'], 'trial': trial})
    return {'experiment': 'CONSTRUCTED_ARITHMETIC_ONLY', 'base': base, 'changes': changes}
