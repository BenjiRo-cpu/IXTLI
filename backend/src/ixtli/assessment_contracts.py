"""S9 structural contracts only: no scoring, evidence verification or authority.

Callers must validate persisted evidence, permissions and retention separately.
Constructed model instances must be revalidated from serialized data at trust
boundaries; validation does not make provider assertions true.
"""
import hashlib
import json
from types import MappingProxyType
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from .catalog import CAPABILITY_CONTRACTS
from .passive_contracts import canonical_date, seconds

VERSION = 'assessment-synthetic-v1'
PROFILE = 's9-experimental-v1'
Operation = Literal['asset_discovery', 'certificate_evidence', 'email_posture',
                    'indexed_services', 'identity_exposure', 'repository_signals']
Capability = Literal['asset_correlation', 'certificates_ct', 'email_posture',
                     'indexed_services', 'identity_exposure', 'repository_signals']
Classification = Literal['INFORMATIONAL', 'REVIEWABLE', 'UNCERTAIN']
State = Literal['CALCULABLE', 'INSUFFICIENT_INFORMATION', 'NOT_APPLICABLE', 'UNAVAILABLE']
Digest = Annotated[str, Field(pattern=r'^[0-9a-f]{64}$')]
JobId = Annotated[str, Field(min_length=1, max_length=64, pattern=r'^[A-Za-z0-9_-]+$')]
Unit = Annotated[float, Field(strict=True, ge=0, le=1, allow_inf_nan=False)]

# An interpretation vocabulary, not an evaluator or a severity catalogue.
# Every code fixes capability, existing conclusion and classification.
INTERPRETATIONS = MappingProxyType({
    'ASSET_ASSOCIATION': ('asset_correlation', 'FOUND', 'INFORMATIONAL'),
    'ASSET_NO_CORROBORATION': ('asset_correlation', 'NO_SIGNAL', 'INFORMATIONAL'),
    'ASSET_UNCERTAIN': ('asset_correlation', 'UNKNOWN', 'UNCERTAIN'),
    'CT_HISTORICAL_SIGNAL': ('certificates_ct', 'FOUND', 'INFORMATIONAL'),
    'CT_NO_HISTORICAL_SIGNAL': ('certificates_ct', 'NO_SIGNAL', 'INFORMATIONAL'),
    'CT_UNCERTAIN': ('certificates_ct', 'UNKNOWN', 'UNCERTAIN'),
    'MAIL_RECORD_SIGNAL': ('email_posture', 'FOUND', 'REVIEWABLE'),
    'MAIL_NO_SUPPORTED_SIGNAL': ('email_posture', 'NO_SIGNAL', 'INFORMATIONAL'),
    'MAIL_UNCERTAIN': ('email_posture', 'UNKNOWN', 'UNCERTAIN'),
    'SERVICE_INDEX_SIGNAL': ('indexed_services', 'FOUND', 'REVIEWABLE'),
    'SERVICE_NO_INDEXED_SIGNAL': ('indexed_services', 'NO_SIGNAL', 'INFORMATIONAL'),
    'SERVICE_UNCERTAIN': ('indexed_services', 'UNKNOWN', 'UNCERTAIN'),
    'IDENTITY_REPORTED_EXPOSURE': ('identity_exposure', 'FOUND', 'REVIEWABLE'),
    'IDENTITY_NO_SUPPORTED_SIGNAL': ('identity_exposure', 'NO_SIGNAL', 'INFORMATIONAL'),
    'IDENTITY_UNCERTAIN': ('identity_exposure', 'UNKNOWN', 'UNCERTAIN'),
    'REPOSITORY_REDACTED_SIGNAL': ('repository_signals', 'FOUND', 'REVIEWABLE'),
    'REPOSITORY_NO_SUPPORTED_SIGNAL': ('repository_signals', 'NO_SIGNAL', 'INFORMATIONAL'),
    'REPOSITORY_UNCERTAIN': ('repository_signals', 'UNKNOWN', 'UNCERTAIN'),
})


class Strict(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True, revalidate_instances='always')


class Reference(Strict):
    job_id: JobId
    asset: str = Field(min_length=1, max_length=253)
    operation: Operation
    kind: Literal['INDIVIDUAL', 'GUIDED']
    ordinal: int | None = Field(default=None, strict=True, ge=0, le=3)
    observation_index: int | None = Field(default=None, strict=True, ge=0, le=19)
    observed_at: str
    expires_at: str
    input_digest: Digest

    @field_validator('observed_at', 'expires_at')
    @classmethod
    def date(cls, value):
        return canonical_date(value)

    @model_validator(mode='after')
    def coherence(self):
        if (self.kind == 'GUIDED') != (self.ordinal is not None):
            raise ValueError('Ordinal incompatible con referencia')
        if self.asset not in CAPABILITY_CONTRACTS[self.operation]['assets']:
            raise ValueError('Recurso incompatible con operación')
        if seconds(self.expires_at) <= seconds(self.observed_at):
            raise ValueError('Vencimiento incompatible con observación')
        return self


def reference_key(ref: Reference) -> str:
    """A locator cannot be duplicated by changing metadata about its payload."""
    locator = {key: value for key, value in ref.model_dump().items()
               if key not in ('observed_at', 'expires_at', 'input_digest')}
    return json.dumps(locator, sort_keys=True, separators=(',', ':'))


def finding_id(asset: str, capability: str, code: str, references: list[Reference]) -> str:
    """Stable content identity, not an integrity seal or secret fingerprint.

    Ignore execution IDs, step order and retention timestamps. input_digest
    must describe the safe normalized input, never a raw credential hash.
    """
    projections = [{key: value for key, value in ref.model_dump().items()
                    if key not in ('job_id', 'kind', 'ordinal', 'expires_at')}
                   for ref in references]
    canonical = sorted(json.dumps(item, sort_keys=True, separators=(',', ':'))
                       for item in projections)
    payload = [VERSION, asset, capability, code, canonical]
    return hashlib.sha256(json.dumps(payload, separators=(',', ':')).encode()).hexdigest()


class Components(Strict):
    confidence: Unit | None = None
    severity: Unit | None = None
    exposure: Unit | None = None
    technical_priority: Unit | None = None
    business_criticality: None = None
    profile_version: Literal['s9-experimental-v1'] | None = None
    absence_reason: Literal['PROFILE_NOT_AVAILABLE', 'INSUFFICIENT_EVIDENCE',
                            'UNSUPPORTED_FINDING', 'EVIDENCE_UNAVAILABLE'] | None = 'PROFILE_NOT_AVAILABLE'

    @model_validator(mode='after')
    def coherence(self):
        values = (self.confidence, self.severity, self.exposure, self.technical_priority)
        if any(value is not None for value in values) and self.profile_version is None:
            raise ValueError('Componentes sin perfil')
        if self.technical_priority is not None and any(value is None for value in values[:3]):
            raise ValueError('Prioridad sin componentes completos')
        if (any(value is None for value in values)) != (self.absence_reason is not None):
            raise ValueError('Motivo de ausencia incompatible')
        return self


class Finding(Strict):
    id: Digest
    asset: str = Field(min_length=1, max_length=253)
    capability: Capability
    code: str = Field(min_length=1, max_length=48)
    conclusion: Literal['FOUND', 'NO_SIGNAL', 'UNKNOWN']
    classification: Classification
    references: list[Reference] = Field(min_length=1, max_length=4)
    components: Components = Field(default_factory=Components)

    @model_validator(mode='after')
    def coherence(self):
        if INTERPRETATIONS.get(self.code) != (self.capability, self.conclusion, self.classification):
            raise ValueError('Interpretación fuera del catálogo')
        if len({reference_key(ref) for ref in self.references}) != len(self.references):
            raise ValueError('Referencias duplicadas')
        for ref in self.references:
            if ref.asset != self.asset or CAPABILITY_CONTRACTS[ref.operation]['capability'] != self.capability:
                raise ValueError('Referencia amplía recurso o capacidad')
        if self.id != finding_id(self.asset, self.capability, self.code, self.references):
            raise ValueError('Identificador de hallazgo incompatible')
        if self.classification != 'REVIEWABLE' and self.components.technical_priority is not None:
            raise ValueError('Observación no priorizable')
        return self


class Assessment(Strict):
    version: Literal['assessment-synthetic-v1'] = VERSION
    synthetic: Literal[True] = True
    current_posture: Literal['UNKNOWN'] = 'UNKNOWN'
    business_criticality: None = None
    job_id: JobId
    asset: str = Field(min_length=1, max_length=253)
    operation: Literal['asset_discovery', 'certificate_evidence', 'email_posture',
                       'indexed_services', 'identity_exposure', 'repository_signals', 'guided_review']
    mode: Literal['PASSIVE_PROD'] = 'PASSIVE_PROD'
    reference_at: str
    state: State
    findings: list[Finding] = Field(default_factory=list, max_length=80)

    @field_validator('synthetic', mode='before')
    @classmethod
    def synthetic_only(cls, value):
        if value is not True:
            raise ValueError('Evaluación exclusivamente sintética')
        return value

    @field_validator('reference_at')
    @classmethod
    def date(cls, value):
        return canonical_date(value)

    @model_validator(mode='after')
    def coherence(self):
        from .workflow_contract import plan_for
        # Uses the existing exact-resource compatibility catalogue, not permission.
        if self.operation == 'guided_review':
            plan = plan_for(self.asset)
        else:
            if self.asset not in CAPABILITY_CONTRACTS[self.operation]['assets']:
                raise ValueError('Recurso incompatible con evaluación')
            plan = (self.operation,)
        if len({finding.id for finding in self.findings}) != len(self.findings):
            raise ValueError('Hallazgos duplicados')
        for finding in self.findings:
            if finding.asset != self.asset:
                raise ValueError('Hallazgo fuera del recurso')
            for ref in finding.references:
                if ref.job_id != self.job_id or ref.operation not in plan:
                    raise ValueError('Referencia fuera de evaluación')
                guided = self.operation == 'guided_review'
                if guided != (ref.kind == 'GUIDED') or guided and (ref.ordinal >= len(plan) or ref.operation != plan[ref.ordinal]):
                    raise ValueError('Referencia fuera del plan')
                if seconds(ref.observed_at) > seconds(self.reference_at) or seconds(ref.expires_at) <= seconds(self.reference_at):
                    raise ValueError('Referencia futura o vencida')
        priorities = [f for f in self.findings if f.components.technical_priority is not None]
        if (self.state == 'CALCULABLE') != bool(priorities):
            raise ValueError('Estado incompatible con prioridad')
        if self.state == 'UNAVAILABLE' and self.findings:
            raise ValueError('Datos presentes en evaluación no disponible')
        if self.state == 'NOT_APPLICABLE' and (not self.findings or any(f.classification != 'INFORMATIONAL' for f in self.findings)):
            raise ValueError('No aplicable sin observaciones informativas')
        return self
