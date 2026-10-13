import hashlib
import json
import os
from time import time
from .adapters import ASSETS, OPERATIONS, CATALOG

ASSET = "demo.example.test"
OPERATION = "fixture_certificate"
MODE = "PASSIVE_PROD"
CONFIG_HASH = hashlib.sha256(json.dumps(
    {"asset": ASSET, "operations": [OPERATION,*OPERATIONS], "mode": MODE, "fixture_version": 3},
    sort_keys=True).encode()).hexdigest()

def config_hash(mode, asset=ASSET):
    if mode == MODE:
        return hashlib.sha256(json.dumps({'asset':asset,'operations':[OPERATION,*OPERATIONS],'mode':MODE,'fixture_version':3},sort_keys=True).encode()).hexdigest()
    return hashlib.sha256(b'lab.example.test|LAB_VERIFY|fixture_lab|/lab/fixture.sock|v1').hexdigest()

def denial(job, authorization):
    lab = job["mode"] == "LAB_VERIFY"
    if job["mode"] not in (MODE, "LAB_VERIFY"):
        return "Modo fuera del catálogo"
    if lab and os.environ.get("IXTLI_LAB_ENABLED") != "1":
        return "Laboratorio no habilitado"
    if job["operation"] not in (('fixture_lab',) if lab else (OPERATION,*OPERATIONS)):
        return "Operación fuera del catálogo sintético"
    if job["asset"] not in (('lab.example.test',) if lab else ASSETS):
        return "Activo o modo fuera del alcance sintético"
    if (job['operation']==OPERATION and job['asset']!=ASSET or
            job['operation'] in CATALOG and job['asset'] not in CATALOG[job['operation']]['assets']):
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
    if authorization["config_hash"] != job["config_hash"] or job["config_hash"] != config_hash(job['mode'],job['asset']):
        return "La aprobación no corresponde a la configuración"
    return None
