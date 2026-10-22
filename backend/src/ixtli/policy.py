import hashlib
import json
import os
from time import time
from .catalog import ASSETS, OPERATIONS, CATALOG_VERSION, CAPABILITY_CONTRACTS, DECLARED_OPERATIONS, authorization_catalog

ASSET = "demo.example.test"
OPERATION = "fixture_certificate"
MODE = "PASSIVE_PROD"
def config_hash(mode, asset=ASSET, workflow=None):
    if workflow is not None:
        from .workflow_contract import WORKFLOW, contract
        if workflow != WORKFLOW:
            raise ValueError('Workflow fuera del catálogo')
        return hashlib.sha256(json.dumps({'base':config_hash(mode,asset),'workflow':contract()},sort_keys=True).encode()).hexdigest()
    if mode == MODE:
        from .assessment_store import descriptor
        return hashlib.sha256(json.dumps({'asset':asset,'operations':[OPERATION,*OPERATIONS],
            'mode':MODE,'fixture_version':3,'catalog_version':CATALOG_VERSION,
            'contracts':authorization_catalog(), 'assessment': descriptor()},sort_keys=True).encode()).hexdigest()
    return hashlib.sha256(b'lab.example.test|LAB_VERIFY|fixture_lab|/lab/fixture.sock|v1').hexdigest()

CONFIG_HASH = config_hash(MODE)

def denial(job, authorization):
    from .workflow_contract import WORKFLOW
    guided = job["operation"] == WORKFLOW
    lab = job["mode"] == "LAB_VERIFY"
    if job["mode"] not in (MODE, "LAB_VERIFY"):
        return "Modo fuera del catálogo"
    if lab and os.environ.get("IXTLI_LAB_ENABLED") != "1":
        return "Laboratorio no habilitado"
    if job["operation"] not in (('fixture_lab',) if lab else (OPERATION,*DECLARED_OPERATIONS,WORKFLOW)):
        return "Operación fuera del catálogo sintético"
    if job["asset"] not in (('lab.example.test',) if lab else ASSETS):
        return "Activo o modo fuera del alcance sintético"
    if (job['operation']==OPERATION and job['asset']!=ASSET or
            job['operation'] in CAPABILITY_CONTRACTS and job['asset'] not in CAPABILITY_CONTRACTS[job['operation']]['assets']):
        return 'Operación no compatible con el activo'
    if not authorization:
        return "Falta autorización explícita"
    if not authorization['approval_id']:
        return "Falta aprobación de ejecución"
    if authorization['approval_kind'] != ('LAB_EXECUTION' if lab else 'EXECUTION'):
        return "Falta aprobación independiente del modo"
    if (authorization['approval_asset'] != job['asset'] or
            authorization['approval_mode'] != job['mode'] or
            authorization['approval_config_hash'] != job['config_hash']):
        return "La aprobación no corresponde al alcance o configuración"
    if authorization["expires_at"] <= time():
        return "Autorización vencida"
    if authorization["asset"] != job["asset"] or authorization["mode"] != job["mode"]:
        return "Autorización no cubre activo o modo"
    if authorization["config_hash"] != job["config_hash"] or job["config_hash"] != config_hash(job['mode'],job['asset'],WORKFLOW if guided else None):
        return "La aprobación no corresponde a la configuración"
    if not lab and not guided and job['operation'] != OPERATION and job['operation'] not in OPERATIONS:
        return 'Operación preparada pero todavía no habilitada'
    return None
