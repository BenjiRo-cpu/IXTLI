"""Bounded scanner for OWNED SYNTHETIC examples, not a general secret scanner.

No filesystem reads of repositories, transport or credential verification.
Raw contents are never part of returned datasets, digests or error messages.
"""
import hashlib
import hmac
import json
import re
from collections import defaultdict
from typing import Literal

from pydantic import ConfigDict, Field, field_validator, model_validator
from .catalog import REPOSITORY_ASSET
from .exposure_contracts import RepositoryAsset, RepositoryDataset, RepositoryDetails, RepositoryMetadata
from .passive_contracts import Strict, Snapshot, canonical_date, seconds
from .evidence import key, SENSITIVE

INVALID = 'Datos de repositorio fuera del contrato'
TOKEN = re.compile(r'\bIXTLI_SYNTHETIC_KEY_[A-F0-9]{32}\b')
ASSIGNMENT = re.compile(r'''(?i)\b(?:password|passwd|secret|token|api_key)\b\s*[:=]\s*["']?([^\s"';,]+)''')
PLACEHOLDERS = frozenset(('example-only', 'not-a-secret', 'placeholder'))
BENIGN_ASSIGNMENT = re.compile(r'''(?i)(?:password|passwd|secret|token|api_key)\s*[:=]\s*(?:"(?:example-only|not-a-secret|placeholder)"|'(?:example-only|not-a-secret|placeholder)'|(?:example-only|not-a-secret|placeholder))\s*;?''')
Context = Literal['OPERATIONAL_EXAMPLE', 'DOCUMENTATION_EXAMPLE', 'UNKNOWN']


class RepositoryFile(Strict):
    model_config = ConfigDict(extra='forbid', hide_input_in_errors=True)
    file_ref: str = Field(pattern=r'^file-synthetic-[0-9]{1,4}$')
    observed_at: str
    context: Context
    content: str = Field(max_length=65536, strict=True, repr=False)

    @field_validator('observed_at')
    @classmethod
    def date(cls, value):
        try:
            return canonical_date(value)
        except (ValueError, TypeError, AttributeError):
            raise ValueError(INVALID) from None

    @field_validator('content')
    @classmethod
    def byte_bound(cls, value):
        if len(value.encode('utf-8')) > 65536:
            raise ValueError(INVALID)
        return value


class RepositoryFiles(Snapshot):
    model_config = ConfigDict(extra='forbid', hide_input_in_errors=True)
    asset: RepositoryAsset
    source: Literal['owned-repository-export-v1']
    files: list[RepositoryFile] = Field(max_length=20)

    @field_validator('exported_at', 'as_of', mode='before')
    @classmethod
    def safe_date(cls, value):
        try:
            return canonical_date(value)
        except (ValueError, TypeError, AttributeError):
            raise ValueError(INVALID) from None

    @field_validator('synthetic', mode='before')
    @classmethod
    def synthetic_only(cls, value):
        if value is not True:
            raise ValueError(INVALID)
        return value

    @model_validator(mode='after')
    def bounded_files(self):
        refs = [f.file_ref for f in self.files]
        if len(refs) != len(set(refs)) or any(seconds(f.observed_at) > seconds(self.as_of) for f in self.files):
            raise ValueError(INVALID)
        return self


def _files(bundle, authorized_asset, as_of):
    try:
        data = RepositoryFiles.model_validate(bundle.model_dump(warnings=False) if isinstance(bundle, RepositoryFiles) else bundle)
        if authorized_asset != REPOSITORY_ASSET or data.asset != authorized_asset or canonical_date(as_of) != data.as_of:
            raise ValueError(INVALID)
        data.files.sort(key=lambda f: f.file_ref)
        return data
    except (ValueError, TypeError, AttributeError, KeyError, OverflowError):
        raise ValueError(INVALID) from None


def _canonical(data):
    return json.dumps(data.model_dump(), sort_keys=True, separators=(',', ':')).encode()


def _match(value, asset, material):
    # Domain-separated and bound to resource/mode; never a public secret hash.
    body = json.dumps(['repository-match-v1', asset, 'PASSIVE_PROD', value], separators=(',', ':')).encode()
    return hmac.new(material, body, hashlib.sha256).hexdigest()


def _detect(bundle, authorized_asset, as_of, material):
    data = _files(bundle, authorized_asset, as_of)
    rows = []
    def emit(file, line, pattern, context, match_hmac=None):
        if len(rows) >= 20:
            raise ValueError(INVALID)
        rows.append({'asset': data.asset, 'source_record_id': f'repository-synthetic-{len(rows)+1}',
            'observed_at': file.observed_at, 'file_ref': file.file_ref, 'line': line,
            'pattern': pattern, 'context': context, 'match_hmac': match_hmac})
    for file in data.files:
        start = len(rows)
        for line_number, line in enumerate(file.content.splitlines(), 1):
            matches = list(TOKEN.finditer(line))
            if matches:
                for match in matches:
                    emit(file, line_number, 'SYNTHETIC_CREDENTIAL', file.context,
                         _match(match.group(), data.asset, material))
                # Other assignments on the same line must not disappear.
                remainder = TOKEN.sub('[REDACTED]', line)
            else:
                remainder = line
            assignments = list(ASSIGNMENT.finditer(line))
            suspicious = 'IXTLI_SYNTHETIC_KEY_' in remainder or '[REDACTED]' in line.upper()
            if assignments:
                # Ignore only tokens actually recognized by the detector, never
                # an input-supplied redaction marker that may conceal evidence.
                values = [match.group(1) for match in assignments if TOKEN.fullmatch(match.group(1)) is None]
                if values:
                    benign = (file.context == 'DOCUMENTATION_EXAMPLE' and all(v in PLACEHOLDERS for v in values)
                              and not suspicious and BENIGN_ASSIGNMENT.fullmatch(remainder.strip()) is not None)
                    emit(file, line_number, 'GENERIC_ASSIGNMENT', 'DOCUMENTATION_EXAMPLE' if benign else 'UNKNOWN')
                elif suspicious:
                    emit(file, line_number, 'GENERIC_ASSIGNMENT', 'UNKNOWN')
            elif suspicious or SENSITIVE.search(remainder) or 'PRIVATE KEY-----' in remainder:
                emit(file, line_number, 'GENERIC_ASSIGNMENT', 'UNKNOWN')
        if len(rows) == start:
            emit(file, 1, 'NONE', file.context)
    return RepositoryDataset.model_validate({'synthetic': True, 'asset': data.asset, 'source': data.source,
        'exported_at': data.exported_at, 'as_of': data.as_of, 'coverage': data.coverage, 'observations': rows})


def detect(bundle, authorized_asset, as_of):
    try:
        return _detect(bundle, authorized_asset, as_of, key())
    except (ValueError, TypeError, AttributeError, KeyError, OverflowError, OSError):
        raise ValueError(INVALID) from None


def snapshot(dataset, authorized_asset, as_of):
    try:
        data = RepositoryDataset.model_validate(dataset.model_dump(warnings=False) if isinstance(dataset, RepositoryDataset) else dataset)
        if authorized_asset != REPOSITORY_ASSET or data.asset != authorized_asset or canonical_date(as_of) != data.as_of:
            raise ValueError(INVALID)
        data.observations.sort(key=lambda row: (row.file_ref, row.line, row.source_record_id))
        return data
    except (ValueError, TypeError, AttributeError, KeyError, OverflowError):
        raise ValueError(INVALID) from None


class RepositorySignalsAdapter:
    def evaluate(self, dataset, authorized_asset, as_of):
        from .adapters import Result
        data = snapshot(dataset, authorized_asset, as_of)
        rows = data.observations
        groups = defaultdict(set)
        for row in rows:
            groups[(row.file_ref, row.line, row.observed_at)].add(row.pattern)
        conflicts = {group for group, patterns in groups.items() if 'NONE' in patterns and len(patterns) > 1}
        supported = any(row.pattern == 'SYNTHETIC_CREDENTIAL' and row.context != 'UNKNOWN'
            and (row.file_ref, row.line, row.observed_at) not in conflicts for row in rows)
        uncertain = any(row.context == 'UNKNOWN' and row.pattern != 'NONE' or
            row.pattern == 'GENERIC_ASSIGNMENT' and row.context != 'DOCUMENTATION_EXAMPLE' for row in rows)
        if data.coverage == 'UNAVAILABLE':
            status, reason = 'UNKNOWN', 'INCOMPLETE'
        elif supported:
            status, reason = 'FOUND', 'OBSERVED_SIGNAL'
        elif conflicts:
            status, reason = 'UNKNOWN', 'STALE_OR_CONFLICT'
        elif data.coverage == 'COMPLETE' and rows and not uncertain:
            status, reason = 'NO_SIGNAL', 'NO_SUPPORTED_SIGNAL'
        else:
            status, reason = 'UNKNOWN', 'INCOMPLETE'
        return Result(capability='repository_signals', status=status, reason=reason,
            matched_assets=[authorized_asset] if rows else [], observation_count=len(rows),
            observation_dates=sorted({row.observed_at for row in rows}),
            details=RepositoryDetails(coverage=data.coverage, observations=[
                RepositoryMetadata.model_validate(row.model_dump(exclude={'asset'})) for row in rows]),
            envelope_version=1, policy_version='passive-snapshot-v1')


def _seal(data, material):
    return hmac.new(material, b'repository-projection-v1\0'+_canonical(data), hashlib.sha256).hexdigest()


def collect(bundle, authorized_asset, as_of):
    """Only this raw-input path signs projections; no worker registration yet."""
    try:
        material = key()
        data = snapshot(_detect(bundle, authorized_asset, as_of, material), authorized_asset, as_of)
        result = RepositorySignalsAdapter().evaluate(data, authorized_asset, as_of)
        return {'synthetic': True, 'asset': data.asset, 'source': data.source,
            'observed_at': data.exported_at, 'as_of': data.as_of, 'adapter_result': result.model_dump(),
            'dataset_digest': hashlib.sha256(_canonical(data)).hexdigest(),
            'projection_hmac': _seal(data, material), 'projection_key_id': hashlib.sha256(material).hexdigest()[:16]}
    except (ValueError, TypeError, AttributeError, KeyError, OverflowError, OSError):
        raise ValueError(INVALID) from None


def validate_projection(raw, result, job):
    try:
        if job['mode'] != 'PASSIVE_PROD' or job['operation'] != 'repository_signals':
            raise ValueError(INVALID)
        data = snapshot({'synthetic': raw['synthetic'], 'asset': job['asset'], 'source': raw['source'],
            'exported_at': raw['observed_at'], 'as_of': raw['as_of'], 'coverage': result.details.coverage,
            'observations': [row.model_dump() | {'asset': job['asset']} for row in result.details.observations]},
            job['asset'], raw['as_of'])
        material = key()
        if (raw['projection_key_id'] != hashlib.sha256(material).hexdigest()[:16]
                or not isinstance(raw['projection_hmac'], str)
                or not hmac.compare_digest(_seal(data, material), raw['projection_hmac'])
                or hashlib.sha256(_canonical(data)).hexdigest() != raw['dataset_digest']
                or RepositorySignalsAdapter().evaluate(data, job['asset'], data.as_of).model_dump() != result.model_dump()):
            raise ValueError(INVALID)
        return data.as_of
    except (ValueError, TypeError, AttributeError, KeyError, OverflowError, OSError):
        raise ValueError(INVALID) from None
