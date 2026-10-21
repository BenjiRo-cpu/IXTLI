"""Offline identity metadata evaluation. Not registered for job execution yet."""
import hashlib
import json
from collections import defaultdict

from .catalog import IDENTITY_ASSET
from .exposure_contracts import IdentityDataset, IdentityDetails, IdentityMetadata
from .passive_contracts import canonical_date

INVALID = 'Metadatos de identidad fuera del contrato'


def snapshot(dataset, authorized_asset, as_of):
    """Revalidate even mutated model instances, then canonicalize safe metadata."""
    try:
        data = IdentityDataset.model_validate(
            dataset.model_dump(warnings=False) if isinstance(dataset, IdentityDataset) else dataset)
        if authorized_asset != IDENTITY_ASSET or data.asset != authorized_asset or canonical_date(as_of) != data.as_of:
            raise ValueError(INVALID)
        for row in data.observations:
            row.categories.sort()
        data.observations.sort(key=lambda row: (row.observed_at, row.source_record_id))
        return data
    except (ValueError, TypeError, AttributeError, KeyError, OverflowError):
        raise ValueError(INVALID) from None


class IdentityExposureAdapter:
    def evaluate(self, dataset, authorized_asset, as_of):
        from .adapters import Result
        data = snapshot(dataset, authorized_asset, as_of)
        rows = data.observations
        # Reports describe the same identity. Opposite reports at the same time
        # are unresolved; a later negative never erases an older exposure report.
        reports = defaultdict(set)
        for row in rows:
            if row.exposure_reported is not None:
                reports[row.observed_at].add(row.exposure_reported)
        conflicts = {date for date, values in reports.items() if len(values) > 1}
        supported = any(row.exposure_reported is True and row.observed_at not in conflicts for row in rows)
        if data.coverage == 'UNAVAILABLE':
            status, reason = 'UNKNOWN', 'INCOMPLETE'
        elif supported:
            status, reason = 'FOUND', 'OBSERVED_SIGNAL'
        elif conflicts:
            status, reason = 'UNKNOWN', 'STALE_OR_CONFLICT'
        elif data.coverage == 'COMPLETE' and rows and all(row.exposure_reported is False for row in rows):
            status, reason = 'NO_SIGNAL', 'NO_SUPPORTED_SIGNAL'
        else:
            status, reason = 'UNKNOWN', 'INCOMPLETE'
        return Result(capability='identity_exposure', status=status, reason=reason,
            matched_assets=[authorized_asset] if rows else [], observation_count=len(rows),
            observation_dates=sorted({row.observed_at for row in rows}),
            details=IdentityDetails(coverage=data.coverage, observations=[
                IdentityMetadata.model_validate(row.model_dump(exclude={'asset'})) for row in rows]),
            envelope_version=1, policy_version='passive-snapshot-v1')


def collect(dataset, authorized_asset, as_of):
    """Prepare only a safe envelope; this is not the worker's dispatch entry."""
    data = snapshot(dataset, authorized_asset, as_of)
    result = IdentityExposureAdapter().evaluate(data, authorized_asset, as_of)
    canonical = json.dumps(data.model_dump(), sort_keys=True, separators=(',', ':')).encode()
    return {'synthetic': True, 'asset': data.asset, 'source': data.source,
        'observed_at': data.exported_at, 'as_of': data.as_of,
        'adapter_result': result.model_dump(), 'dataset_digest': hashlib.sha256(canonical).hexdigest()}


def validate_projection(raw, result, job):
    """Recompute decisions/digest from typed metadata before HMAC/persistence."""
    try:
        if job['mode'] != 'PASSIVE_PROD' or job['operation'] != 'identity_exposure':
            raise ValueError(INVALID)
        data = {'synthetic': raw['synthetic'], 'asset': job['asset'], 'source': raw['source'],
            'exported_at': raw['observed_at'], 'as_of': raw['as_of'], 'coverage': result.details.coverage,
            'observations': [row.model_dump() | {'asset': job['asset']} for row in result.details.observations]}
        expected = collect(data, job['asset'], raw['as_of'])
        if expected['adapter_result'] != result.model_dump() or expected['dataset_digest'] != raw['dataset_digest']:
            raise ValueError(INVALID)
        return expected['as_of']
    except (ValueError, TypeError, AttributeError, KeyError, OverflowError):
        raise ValueError(INVALID) from None
