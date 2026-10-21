"""Prepared S7 metadata contracts. No collectors, evaluators or raw secrets.

Repository input here is a safe projection produced AFTER detection/redaction;
it is not an interface for file contents or provider response bodies.
"""
from typing import Literal
from pydantic import Field, field_validator, model_validator
from .passive_contracts import Strict, Snapshot, Coverage, canonical_date, seconds

IdentityAsset = Literal['identity:synthetic/persona-01']
RepositoryAsset = Literal['repo:synthetic/demo']
DataCategory = Literal['EMAIL_ADDRESS', 'DISPLAY_NAME', 'PASSWORD_METADATA']


class IdentityMetadata(Strict):
    source_record_id: str = Field(pattern=r'^identity-synthetic-[0-9]{1,4}$')
    observed_at: str
    exposure_reported: bool | None
    # PASSWORD_METADATA means a provider reports that category; no password,
    # fragment or password hash can be represented by this contract.
    categories: list[DataCategory] = Field(default_factory=list, max_length=3)

    @field_validator('observed_at')
    @classmethod
    def date(cls, value):
        return canonical_date(value)

    @field_validator('exposure_reported', mode='before')
    @classmethod
    def explicit_report(cls, value):
        if value is not None and type(value) is not bool:
            raise ValueError('Estado de exposición inválido')
        return value

    @model_validator(mode='after')
    def metadata_only(self):
        if len(self.categories) != len(set(self.categories)):
            raise ValueError('Categorías duplicadas')
        if self.exposure_reported is not True and self.categories:
            raise ValueError('Categorías sin exposición reportada')
        if self.exposure_reported is True and not self.categories:
            raise ValueError('Exposición sin metadatos')
        return self


class IdentityObservation(IdentityMetadata):
    asset: IdentityAsset


class RepositoryMetadata(Strict):
    source_record_id: str = Field(pattern=r'^repository-synthetic-[0-9]{1,4}$')
    observed_at: str
    file_ref: str = Field(pattern=r'^file-synthetic-[0-9]{1,4}$')
    line: int = Field(ge=1, le=100000, strict=True)
    pattern: Literal['SYNTHETIC_CREDENTIAL', 'GENERIC_ASSIGNMENT', 'NONE']
    context: Literal['OPERATIONAL_EXAMPLE', 'DOCUMENTATION_EXAMPLE', 'UNKNOWN']
    # Keyed fingerprint of a match, never a public hash or secret fragment.
    match_hmac: str | None = Field(default=None, pattern=r'^[0-9a-f]{64}$')

    @field_validator('observed_at')
    @classmethod
    def date(cls, value):
        return canonical_date(value)

    @model_validator(mode='after')
    def match_projection(self):
        if (self.pattern == 'SYNTHETIC_CREDENTIAL') != (self.match_hmac is not None):
            raise ValueError('Huella no corresponde al patrón redactado')
        return self


class RepositoryObservation(RepositoryMetadata):
    asset: RepositoryAsset


class MetadataSnapshot(Snapshot):
    @field_validator('synthetic', mode='before')
    @classmethod
    def synthetic_only(cls, value):
        if value is not True:
            raise ValueError('Sólo datos sintéticos')
        return value

    @model_validator(mode='after')
    def observations_within_snapshot(self):
        if any(seconds(row.observed_at) > seconds(self.as_of) for row in self.observations):
            raise ValueError('Observación posterior al corte')
        ids = [row.source_record_id for row in self.observations]
        if len(ids) != len(set(ids)):
            raise ValueError('Identificadores duplicados')
        return self


class IdentityDataset(MetadataSnapshot):
    asset: IdentityAsset
    source: Literal['owned-identity-export-v1']
    observations: list[IdentityObservation] = Field(default_factory=list, max_length=20)


class RepositoryDataset(MetadataSnapshot):
    asset: RepositoryAsset
    source: Literal['owned-repository-export-v1']
    observations: list[RepositoryObservation] = Field(default_factory=list, max_length=20)


class IdentityDetails(Strict):
    kind: Literal['identity_exposure'] = 'identity_exposure'
    coverage: Coverage
    parser_version: Literal['identity-metadata-v1'] = 'identity-metadata-v1'
    scope: Literal['EXACT_IDENTITY_ONLY'] = 'EXACT_IDENTITY_ONLY'
    observations: list[IdentityMetadata] = Field(max_length=20)


class RepositoryDetails(Strict):
    kind: Literal['repository_signals'] = 'repository_signals'
    coverage: Coverage
    parser_version: Literal['repository-projection-v1'] = 'repository-projection-v1'
    scope: Literal['EXACT_REPOSITORY_ONLY'] = 'EXACT_REPOSITORY_ONLY'
    observations: list[RepositoryMetadata] = Field(max_length=20)
