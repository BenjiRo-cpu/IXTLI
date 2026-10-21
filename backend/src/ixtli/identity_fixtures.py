"""Owned synthetic metadata for F13-F15; expected labels live only in tests."""
from .catalog import IDENTITY_ASSET
from .exposure_contracts import IdentityDataset

AS_OF = '2026-10-20T12:00:00Z'


def fixture(scenario, asset=IDENTITY_ASSET):
    if scenario not in ('positive', 'negative', 'ambiguous') or asset != IDENTITY_ASSET:
        raise ValueError('Fixture de identidad fuera del catálogo')
    return IdentityDataset.model_validate({'synthetic': True, 'asset': asset,
        'source': 'owned-identity-export-v1', 'exported_at': AS_OF, 'as_of': AS_OF,
        'coverage': 'PARTIAL' if scenario == 'ambiguous' else 'COMPLETE',
        'observations': [{'asset': asset, 'source_record_id': 'identity-synthetic-1',
            'observed_at': '2026-10-19T12:00:00Z',
            'exposure_reported': scenario == 'positive',
            'categories': ['EMAIL_ADDRESS', 'PASSWORD_METADATA'] if scenario == 'positive' else []}]})
