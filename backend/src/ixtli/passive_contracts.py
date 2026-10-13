"""Bounded synthetic snapshot contracts; no provider text in evidence details."""
from datetime import datetime, timezone
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

Status = Literal['FOUND', 'NO_SIGNAL', 'UNKNOWN']
Coverage = Literal['COMPLETE', 'PARTIAL', 'UNAVAILABLE']
Reason = Literal['PERMISSIVE_SPF', 'MULTIPLE_SPF', 'NO_ENFORCEMENT', 'TESTING_POLICY',
                 'REVOKED_SELECTOR', 'WEAK_RSA', 'RSA_RECOMMENDATION', 'SUPPORTED_SNAPSHOT',
                 'ABSENT_RECORD', 'MISSING_SELECTOR', 'UNSUPPORTED', 'DEPENDENCY_UNKNOWN',
                 'STALE', 'CONFLICT', 'INCOMPLETE', 'SERVICE_REVIEW', 'NO_INDEXED_SIGNAL']

def canonical_date(value: str) -> str:
    dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if dt.tzinfo is None:
        raise ValueError('Fecha sin zona')
    return dt.astimezone(timezone.utc).isoformat()

def seconds(value: str) -> float:
    return datetime.fromisoformat(canonical_date(value)).timestamp()

class Strict(BaseModel):
    model_config = ConfigDict(extra='forbid')

class Check(Strict):
    kind: Literal['SPF', 'DMARC', 'DKIM']
    status: Status
    reason: Reason
    observed_at: str | None = None
    coverage: Coverage
    selector: str | None = Field(default=None, pattern=r'^(?:selector|s)[0-9]{1,3}$')
    policy: Literal['+', '-', '~', '?', 'none', 'quarantine', 'reject'] | None = None
    testing: bool = False
    key_type: Literal['rsa', 'ed25519', 'unknown'] | None = None
    reported_key_bits: int | None = Field(default=None, ge=0, le=8192)
    legacy_pct_ignored: bool = False
    alignment_spf: Literal['r', 's'] | None = None
    alignment_dkim: Literal['r', 's'] | None = None

class MailDetails(Strict):
    kind: Literal['email_posture'] = 'email_posture'
    coverage: Coverage
    parser_version: Literal['mail-snapshot-rfc9989-v1'] = 'mail-snapshot-rfc9989-v1'
    scope: Literal['EXACT_RECORD_ONLY'] = 'EXACT_RECORD_ONLY'
    checks: list[Check] = Field(max_length=20)

class ServiceView(Strict):
    port: int = Field(ge=1, le=65535)
    transport: Literal['tcp', 'udp']
    service: Literal['http', 'https', 'ssh', 'telnet', 'rdp', 'unknown']
    product: Literal['nginx', 'OpenSSH', 'TelnetServer', 'RemoteDesktop', 'unknown']
    version: str | None = Field(default=None, max_length=80, pattern=r'^[0-9]+(?:\.[0-9]+){0,3}$')
    observed_at: str
    source_record_id: str = Field(pattern=r'^idx-[0-9]{1,8}$')
    status: Status
    reason: Reason

class ServicesDetails(Strict):
    kind: Literal['indexed_services'] = 'indexed_services'
    coverage: Coverage
    parser_version: Literal['indexed-snapshot-v1'] = 'indexed-snapshot-v1'
    review_catalog: Literal['services-review-v1'] = 'services-review-v1'
    services: list[ServiceView] = Field(max_length=20)

Details = Annotated[MailDetails | ServicesDetails, Field(discriminator='kind')]

class MailObservation(Strict):
    asset: str = Field(max_length=253)
    kind: Literal['SPF', 'DMARC', 'DKIM']
    observed_at: str
    state: Literal['AVAILABLE', 'ABSENT', 'UNAVAILABLE'] = 'AVAILABLE'
    records: list[list[str]] = Field(default_factory=list, max_length=5)
    selector: str | None = Field(default=None, pattern=r'^(?:selector|s)[0-9]{1,3}$')
    reported_key_bits: int | None = Field(default=None, ge=0, le=8192)

    @field_validator('records')
    @classmethod
    def bounded_txt(cls, records):
        if any(not fragments or len(fragments) > 16 or sum(len(x) for x in fragments) > 2048 for fragments in records):
            raise ValueError('TXT fuera de límite')
        return records

    @field_validator('observed_at')
    @classmethod
    def date(cls, value):
        return canonical_date(value)

    @model_validator(mode='after')
    def absent_has_no_records(self):
        if self.state != 'AVAILABLE' and self.records:
            raise ValueError('Estado contradice registros')
        if self.kind != 'DKIM' and (self.selector is not None or self.reported_key_bits is not None):
            raise ValueError('Metadatos DKIM fuera de contexto')
        return self

class Snapshot(Strict):
    synthetic: Literal[True] = True
    asset: str = Field(max_length=253)
    exported_at: str
    as_of: str
    coverage: Coverage

    @field_validator('exported_at', 'as_of')
    @classmethod
    def date(cls, value):
        return canonical_date(value)

    @model_validator(mode='after')
    def clock(self):
        if seconds(self.as_of) > seconds(self.exported_at):
            raise ValueError('Corte posterior a exportación')
        return self

class MailDataset(Snapshot):
    source: Literal['owned-mail-export-v1'] = 'owned-mail-export-v1'
    known_selectors: list[str] = Field(default_factory=list, max_length=5)
    observations: list[MailObservation] = Field(default_factory=list, max_length=20)

    @field_validator('known_selectors')
    @classmethod
    def selectors(cls, values):
        import re
        if len(values) != len(set(values)) or any(not re.fullmatch(r'(?:selector|s)[0-9]{1,3}', v) for v in values):
            raise ValueError('Selector fuera de contrato')
        return values

class ServiceObservation(Strict):
    asset: str = Field(max_length=253)
    observed_at: str
    source_record_id: str = Field(pattern=r'^idx-[0-9]{1,8}$')
    port: int = Field(ge=1, le=65535)
    transport: Literal['tcp', 'udp']
    service: Literal['http', 'https', 'ssh', 'telnet', 'rdp', 'unknown']
    product: Literal['nginx', 'OpenSSH', 'TelnetServer', 'RemoteDesktop', 'unknown'] = 'unknown'
    version: str | None = Field(default=None, max_length=80, pattern=r'^[0-9]+(?:\.[0-9]+){0,3}$')

    @field_validator('observed_at')
    @classmethod
    def date(cls, value):
        return canonical_date(value)

class ServicesDataset(Snapshot):
    source: Literal['owned-services-export-v1'] = 'owned-services-export-v1'
    observations: list[ServiceObservation] = Field(default_factory=list, max_length=20)

def aggregate(statuses, complete):
    if 'FOUND' in statuses:
        return 'FOUND', 'OBSERVED_SIGNAL'
    if not complete or not statuses or 'UNKNOWN' in statuses:
        return 'UNKNOWN', 'INCOMPLETE'
    return 'NO_SIGNAL', 'NO_SUPPORTED_SIGNAL'

def validate_snapshot(dataset, asset, as_of):
    if dataset.asset != asset or canonical_date(as_of) != dataset.as_of:
        raise ValueError('Snapshot fuera de alcance o corte')
    cutoff = seconds(as_of)
    if any(seconds(r.observed_at) > cutoff for r in dataset.observations if r.asset == asset):
        raise ValueError('Observación futura')
    return cutoff
