"""Owned in-memory F16-F18 fixtures. No usable credential or filesystem path."""
from .catalog import REPOSITORY_ASSET
from .repository_signals import RepositoryFiles

AS_OF = '2026-10-20T12:00:00Z'


def fixture(scenario, asset=REPOSITORY_ASSET):
    if scenario not in ('positive', 'negative', 'ambiguous') or asset != REPOSITORY_ASSET:
        raise ValueError('Fixture de repositorio fuera del catálogo')
    content = ('token = "IXTLI_SYNTHETIC_KEY_'+('A1'*16)+'"' if scenario != 'negative' else 'password = "example-only"')
    return RepositoryFiles.model_validate({'synthetic': True, 'asset': asset, 'source': 'owned-repository-export-v1',
        'exported_at': AS_OF, 'as_of': AS_OF, 'coverage': 'PARTIAL' if scenario == 'ambiguous' else 'COMPLETE',
        'files': [{'file_ref': 'file-synthetic-1', 'observed_at': '2026-10-19T12:00:00Z',
            'context': 'UNKNOWN' if scenario == 'ambiguous' else 'DOCUMENTATION_EXAMPLE' if scenario == 'negative' else 'OPERATIONAL_EXAMPLE',
            'content': content}]})
