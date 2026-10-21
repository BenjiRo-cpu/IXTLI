"""Declared contracts are distinct from executable synthetic capabilities."""

CATALOG_VERSION = 'synthetic-catalog-v4'
IDENTITY_ASSET = 'identity:synthetic/persona-01'
REPOSITORY_ASSET = 'repo:synthetic/demo'
DISCOVERY_ASSETS = ('demo.example.test', 'api.demo.example.test', '192.0.2.10', REPOSITORY_ASSET)
ASSETS = (*DISCOVERY_ASSETS, IDENTITY_ASSET)
S5_OPERATIONS = ('asset_discovery', 'certificate_evidence')

# One source of scope/source/version truth. Prepared operations must never be
# advertised as executable, even when an exact-resource approval exists.
CAPABILITY_CONTRACTS = {
    'asset_discovery': {'label': 'Descubrimiento y correlación', 'assets': list(DISCOVERY_ASSETS),
        'source': 'owned-asset-export-v1', 'capability': 'asset_correlation',
        'description': 'Correlación sobre conjuntos sintéticos; los candidatos vecinos no heredan autorización.'},
    'certificate_evidence': {'label': 'Certificados y CT', 'assets': list(DISCOVERY_ASSETS[:3]),
        'source': 'owned-ct-export-v1', 'capability': 'certificates_ct',
        'description': 'Observaciones históricas de certificados; no comprueba TLS actual.'},
    'email_posture': {'label': 'Postura de correo', 'assets': list(DISCOVERY_ASSETS[:2]),
        'source': 'owned-mail-export-v1', 'capability': 'email_posture',
        'description': 'SPF y DMARC del registro exacto; DKIM solo con selectores conocidos. No autentica mensajes.'},
    'indexed_services': {'label': 'Servicios y tecnologías indexados', 'assets': list(DISCOVERY_ASSETS[:3]),
        'source': 'owned-services-export-v1', 'capability': 'indexed_services',
        'description': 'Servicios reportados por índices sintéticos; no sondea puertos ni confirma versiones actuales o vulnerabilidades.'},
    'identity_exposure': {'label': 'Exposición de identidades', 'assets': [IDENTITY_ASSET],
        'source': 'owned-identity-export-v1', 'capability': 'identity_exposure',
        'description': 'Contrato preparado para metadatos de identidades sintéticas. Todavía no permite ejecutar revisiones.'},
    'repository_signals': {'label': 'Señales en repositorios', 'assets': [REPOSITORY_ASSET],
        'source': 'owned-repository-export-v1', 'capability': 'repository_signals',
        'description': 'Contrato preparado para señales redactadas en repositorios sintéticos. Todavía no permite ejecutar revisiones.'},
}
PREPARED_OPERATIONS = ('identity_exposure', 'repository_signals')
DECLARED_OPERATIONS = tuple(CAPABILITY_CONTRACTS)
CATALOG = {op: entry for op, entry in CAPABILITY_CONTRACTS.items() if op not in PREPARED_OPERATIONS}
OPERATIONS = tuple(CATALOG)


def authorization_catalog():
    """Hash only control-relevant fields, not editorial labels/descriptions."""
    return {op: {key: entry[key] for key in ('assets', 'source', 'capability')} |
            {'enabled': op in OPERATIONS, 'modes': ['PASSIVE_PROD']}
            for op, entry in CAPABILITY_CONTRACTS.items()}
