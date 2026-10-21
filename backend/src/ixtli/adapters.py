"""Deterministic passive adapters over owned synthetic datasets.

No DNS, HTTP, TLS, subprocesses or external providers. Expected labels live in
tests, not in the input to decision rules.
"""
import hashlib
from datetime import datetime, timezone
from typing import Annotated, Literal, Protocol
from pydantic import BaseModel, ConfigDict, Field, model_validator
from .passive_contracts import MailDetails, ServicesDetails
from .exposure_contracts import IdentityDetails, RepositoryDetails
from .catalog import DISCOVERY_ASSETS as ASSETS, S5_OPERATIONS, OPERATIONS, CATALOG, IDENTITY_ASSET, REPOSITORY_ASSET
from .email_posture import EmailPostureAdapter
from .indexed_services import IndexedServicesAdapter

Details = Annotated[MailDetails | ServicesDetails | IdentityDetails | RepositoryDetails, Field(discriminator='kind')]
OBSERVED = '2026-09-30T18:00:00Z'

class Association(BaseModel):
    model_config=ConfigDict(extra='forbid')
    asset: Literal['demo.example.test','api.demo.example.test','192.0.2.10','repo:synthetic/demo']
    kind: Literal['domain','subdomain','ip','repository']
    sources: list[Literal['owned-export','synthetic-index']] = Field(max_length=2)
    observed_at: str
    associated: bool

class Certificate(BaseModel):
    model_config=ConfigDict(extra='forbid')
    names: list[str] = Field(min_length=1,max_length=10)
    not_before: str
    not_after: str
    observed_at: str

class Dataset(BaseModel):
    model_config=ConfigDict(extra='forbid')
    synthetic: Literal[True]
    source: Literal['owned-asset-export-v1','owned-ct-export-v1']
    asset: str
    observed_at: str
    complete: bool
    associations: list[Association] = Field(default_factory=list,max_length=20)
    certificates: list[Certificate] = Field(default_factory=list,max_length=20)

class Result(BaseModel):
    model_config=ConfigDict(extra='forbid')
    capability: Literal['asset_correlation','certificates_ct','email_posture','indexed_services','identity_exposure','repository_signals']
    status: Literal['FOUND','NO_SIGNAL','UNKNOWN']
    reason: Literal['CORROBORATED','NO_CORROBORATION','STALE_OR_CONFLICT','HISTORICAL_EXPIRY','NO_HISTORICAL_SIGNAL','INCOMPLETE','OBSERVED_SIGNAL','NO_SUPPORTED_SIGNAL']
    matched_assets: list[str] = Field(default_factory=list,max_length=4)
    rejected_out_of_scope: int = Field(default=0,ge=0)
    # No certificate claim establishes live TLS posture.
    current_posture: Literal['UNKNOWN']='UNKNOWN'
    observation_count: int = Field(ge=0)
    observation_dates: list[str] = Field(default_factory=list,max_length=20)
    certificate_expiries: list[str] = Field(default_factory=list,max_length=20)
    details: Details | None = None
    envelope_version: Literal[0,1] = 0
    policy_version: Literal['passive-snapshot-v1'] | None = None

    @model_validator(mode='after')
    def matching_details(self):
        if self.capability in ('email_posture', 'indexed_services', 'identity_exposure', 'repository_signals'):
            if self.details is None or self.details.kind != self.capability or self.envelope_version != 1 or self.policy_version is None:
                raise ValueError('Detalles no corresponden a capacidad')
        elif self.details is not None or self.envelope_version != 0 or self.policy_version is not None:
            raise ValueError('Detalles no admitidos en evidencia anterior')
        exact_asset = {'identity_exposure': IDENTITY_ASSET, 'repository_signals': REPOSITORY_ASSET}.get(self.capability)
        if exact_asset:
            if any(asset != exact_asset for asset in self.matched_assets):
                raise ValueError('Resultado fuera del recurso exacto')
            allowed_reasons = {'FOUND': ('OBSERVED_SIGNAL',), 'NO_SIGNAL': ('NO_SUPPORTED_SIGNAL',),
                               'UNKNOWN': ('INCOMPLETE', 'STALE_OR_CONFLICT')}
            if self.reason not in allowed_reasons[self.status] or self.certificate_expiries:
                raise ValueError('Conclusión fuera del contrato de metadatos')
            if self.status == 'NO_SIGNAL' and self.details.coverage != 'COMPLETE':
                raise ValueError('Cobertura insuficiente para conclusión negativa')
            if self.observation_count != len(self.details.observations):
                raise ValueError('Conteo no corresponde a metadatos')
            if {timestamp(v) for v in self.observation_dates} != {timestamp(row.observed_at) for row in self.details.observations}:
                raise ValueError('Fechas no corresponden a metadatos')
        return self

def timestamp(value):
    dt=datetime.fromisoformat(value.replace('Z','+00:00'))
    if dt.tzinfo is None:
        raise ValueError('Timestamp sin zona')
    return dt.timestamp()

class PassiveAdapter(Protocol):
    def evaluate(self,dataset:Dataset,authorized_asset:str,as_of:str)->Result: ...

class AssetAdapter:
    def evaluate(self,dataset,authorized_asset,as_of):
        cutoff=timestamp(as_of)
        rows=[r for r in dataset.associations if r.asset==authorized_asset]
        excluded=sum(r.asset!=authorized_asset for r in dataset.associations)
        observations=[timestamp(r.observed_at) for r in rows]
        if any(t>cutoff for t in observations):
            raise ValueError('Observación futura')
        current=[r for r in rows if cutoff-timestamp(r.observed_at)<=86400*30]
        conflict=len({r.associated for r in rows})>1
        found=any(r.associated and len(set(r.sources))>=2 for r in current)
        status,reason=('UNKNOWN','INCOMPLETE') if not dataset.complete else (
            ('UNKNOWN','STALE_OR_CONFLICT') if conflict or rows and not current else
            ('FOUND','CORROBORATED') if found else ('NO_SIGNAL','NO_CORROBORATION'))
        return Result(capability='asset_correlation',status=status,reason=reason,
                      matched_assets=[authorized_asset] if status=='FOUND' else [],
                      rejected_out_of_scope=excluded,observation_count=len(rows),
                      observation_dates=[datetime.fromtimestamp(t,timezone.utc).isoformat() for t in observations])

class CTAdapter:
    def evaluate(self,dataset,authorized_asset,as_of):
        cutoff=timestamp(as_of)
        matching=[r for r in dataset.certificates if authorized_asset in r.names]
        for row in matching:
            if timestamp(row.observed_at)>cutoff or timestamp(row.not_before)>timestamp(row.not_after):
                raise ValueError('Fechas de certificado inválidas')
        recent=[r for r in matching if cutoff-timestamp(r.observed_at)<=86400*30]
        if not dataset.complete or any('*' in name for row in dataset.certificates for name in row.names):
            status,reason='UNKNOWN','INCOMPLETE'
        elif matching and not recent:
            status,reason='UNKNOWN','STALE_OR_CONFLICT'
        elif any(timestamp(r.not_after)<=timestamp(r.observed_at) for r in recent):
            status,reason='FOUND','HISTORICAL_EXPIRY'
        else:
            status,reason='NO_SIGNAL','NO_HISTORICAL_SIGNAL'
        return Result(capability='certificates_ct',status=status,reason=reason,
                      matched_assets=[authorized_asset] if matching else [],observation_count=len(matching),
                      observation_dates=[datetime.fromtimestamp(timestamp(r.observed_at),timezone.utc).isoformat() for r in matching],
                      certificate_expiries=[datetime.fromtimestamp(timestamp(r.not_after),timezone.utc).isoformat() for r in matching])

def fixture(operation,scenario,asset):
    if operation not in OPERATIONS or scenario not in ('positive','negative','ambiguous') or asset not in (*ASSETS, IDENTITY_ASSET):
        raise ValueError('Fixture fuera del catálogo')
    if asset not in CATALOG[operation]['assets']:
        raise ValueError('Operación incompatible con activo')
    if operation == 'identity_exposure':
        from .identity_fixtures import fixture as identity_fixture
        return identity_fixture(scenario, asset)
    if operation == 'repository_signals':
        from .repository_fixtures import fixture as repository_fixture
        return repository_fixture(scenario, asset)
    if operation not in S5_OPERATIONS:
        from .week6_fixtures import fixture as week6_fixture
        return week6_fixture(operation, scenario, asset)
    old='2026-01-01T00:00:00Z'
    base={'synthetic':True,'source':'owned-asset-export-v1' if operation=='asset_discovery' else 'owned-ct-export-v1',
          'asset':asset,'observed_at':OBSERVED,'complete':True}
    if operation=='asset_discovery':
        kind=('repository' if asset.startswith('repo:') else 'ip' if asset=='192.0.2.10' else 'subdomain' if asset.startswith('api.') else 'domain')
        records=[{'asset':asset,'kind':kind,'sources':['owned-export','synthetic-index'] if scenario!='negative' else ['owned-export'],
                  'observed_at':old if scenario=='ambiguous' else OBSERVED,'associated':scenario!='negative'}]
        # A discovered neighbour is deliberately outside this single-asset approval.
        other=next(a for a in ASSETS if a!=asset)
        records.append({'asset':other,'kind':'domain' if other==ASSETS[0] else 'subdomain','sources':['owned-export','synthetic-index'],'observed_at':OBSERVED,'associated':True})
        if scenario=='ambiguous':
            records.append({'asset':asset,'kind':kind,'sources':['owned-export','synthetic-index'],'observed_at':OBSERVED,'associated':False})
        base['associations']=records
    else:
        if asset.startswith('repo:'):
            raise ValueError('CT no admite repositorios')
        base['certificates']=[{'names':[asset], 'not_before':'2025-01-01T00:00:00Z',
                              'not_after':'2026-09-01T00:00:00Z' if scenario=='positive' else '2027-01-01T00:00:00Z',
                              'observed_at':old if scenario=='ambiguous' else OBSERVED}]
    return Dataset.model_validate(base)

REGISTRY={'asset_discovery':AssetAdapter(),'certificate_evidence':CTAdapter(),
          'email_posture':EmailPostureAdapter(),'indexed_services':IndexedServicesAdapter()}

def collect(job):
    dataset=fixture(job['operation'],job.get('scenario','positive'),job['asset'])
    # Raw repository files must never enter generic serialization/digest.
    if job['operation'] == 'repository_signals':
        from .repository_signals import collect as collect_repository
        return collect_repository(dataset, job['asset'], dataset.as_of)
    if job['operation'] == 'identity_exposure':
        from .identity_exposure import collect as collect_identity
        return collect_identity(dataset, job['asset'], dataset.as_of)
    observed = dataset.observed_at if job['operation'] in S5_OPERATIONS else dataset.exported_at
    as_of = observed if job['operation'] in S5_OPERATIONS else dataset.as_of
    result=REGISTRY[job['operation']].evaluate(dataset,job['asset'],as_of)
    import json
    canonical=json.dumps(dataset.model_dump(),sort_keys=True,separators=(',',':')).encode()
    return {'synthetic':True,'asset':job['asset'],'source':dataset.source,'observed_at':observed,
            'adapter_result':result.model_dump(),'dataset_digest':hashlib.sha256(canonical).hexdigest()}
