import os
from contextlib import asynccontextmanager
from time import time
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from starlette.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from .workflow_contract import WORKFLOW, contract as workflow_contract
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import storage
from .policy import ASSET, MODE, OPERATION, CONFIG_HASH, denial, config_hash
from .evidence import redact
from .adapters import CATALOG
from .catalog import CATALOG_VERSION, CAPABILITY_CONTRACTS, PREPARED_OPERATIONS
from .exposure_contracts import IdentityAsset

@asynccontextmanager
async def lifespan(app):
    storage.initialize()
    yield

app = FastAPI(title="Ixtli — cimientos sintéticos", lifespan=lifespan,
              docs_url=None, redoc_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"])

@app.exception_handler(RequestValidationError)
async def invalid_contract(request, exc):
    # Never reflect untrusted input, even in validation error bodies.
    return JSONResponse({'detail':'Entrada fuera del contrato permitido'}, status_code=422)
# API de un operador local. Rechazar peticiones web de origen ajeno evita CSRF.
@app.middleware("http")
async def local_origin(request: Request, call_next):
    origin = request.headers.get("origin")
    if (request.headers.get("sec-fetch-site") == "cross-site" or
            origin and origin not in ("http://localhost:8080", "http://127.0.0.1:8080")):
        from starlette.responses import JSONResponse
        return JSONResponse({"detail": "Origen no permitido"}, status_code=403)
    return await call_next(request)

class Approval(BaseModel):
    model_config = ConfigDict(extra="forbid")
    actor: str = Field(min_length=1, max_length=80)
    accepted: Literal[True]
    asset: Literal["demo.example.test", "api.demo.example.test", "192.0.2.10", "repo:synthetic/demo", "lab.example.test"] | IdentityAsset = ASSET
    mode: Literal["PASSIVE_PROD", "LAB_VERIFY"] = MODE
    laboratory_accepted: bool = False
    workflow: Literal['guided_review'] | None = None

class JobInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    authorization_id: str | None = Field(default=None, max_length=64)
    asset: str = Field(default=ASSET, max_length=253)
    operation: str = Field(default=OPERATION, max_length=80)
    mode: str = Field(default=MODE, max_length=32)
    scenario: Literal['positive','negative','ambiguous'] = 'positive'
    idempotency_key: str | None = Field(default=None,min_length=8,max_length=64,pattern=r'^[A-Za-z0-9_.-]+$')

@app.get("/api/health")
def health():
    with storage.connect() as db:
        db.execute("SELECT 1")
        h = db.execute("SELECT updated_at FROM heartbeats WHERE name='worker'").fetchone()
    from .assessment_store import descriptor
    return {"assessment": descriptor(), "status": "ok", "database": "ok", "worker": bool(h and time()-h[0]<10),
            "scope": "synthetic-only", "mode": MODE, "config_hash": CONFIG_HASH,
            "laboratory_enabled": os.environ.get('IXTLI_LAB_ENABLED') == '1',
            "evidence_policy": 'synthetic-allowlist-v1',
            "catalog_version": CATALOG_VERSION,
            "capabilities": [dict(operation=op,**entry) for op,entry in CATALOG.items()],
            "workflows": [workflow_contract() | {"label":"Revisión guiada sintética"}],
            "prepared_capabilities": [dict(operation=op,enabled=False,**CAPABILITY_CONTRACTS[op]) for op in PREPARED_OPERATIONS]}

@app.post("/api/authorizations", status_code=201)
def approve(body: Approval):
    actor = redact(body.actor.strip())
    if not actor:
        raise HTTPException(422, "Indica quién aprueba")
    lab = body.mode == 'LAB_VERIFY'
    if body.workflow and lab:
        raise HTTPException(403, 'Workflow no admite laboratorio')
    if (lab and (os.environ.get('IXTLI_LAB_ENABLED') != '1' or not body.laboratory_accepted or body.asset != 'lab.example.test')
            or not lab and (body.asset == 'lab.example.test' or body.laboratory_accepted)):
        raise HTTPException(403, 'Alcance o aprobación de laboratorio inválidos')
    fingerprint = config_hash(body.mode,body.asset,body.workflow)
    ident = str(uuid4())
    approval_id = str(uuid4())
    now = time()
    with storage.connect() as db:
        db.execute("INSERT INTO authorizations VALUES(?,?,?,?,?,?,?)",
                   (ident,body.asset,body.mode,actor,now,now+3600,fingerprint))
        db.execute("INSERT INTO approvals VALUES(?,?,?,?,?,?,?,?)",
                   (approval_id,ident,'LAB_EXECUTION' if lab else 'EXECUTION',actor,now,body.asset,body.mode,fingerprint))
        storage.event(db,None,"APPROVED",f"Aprobación sintética {approval_id}; autorización {ident}; vigencia una hora")
    return {"id": ident, "approval_id": approval_id, "asset": body.asset, "mode": body.mode, "expires_at": now+3600, "config_hash": fingerprint}

@app.post("/api/jobs", status_code=201)
def create_job(body: JobInput):
    ident = str(uuid4())
    guided = body.operation == WORKFLOW
    if guided != (body.idempotency_key is not None):
        raise HTTPException(422, 'Idempotencia requerida sólo para revisión guiada')
    fingerprint = config_hash(body.mode,body.asset,WORKFLOW if guided else None)
    queued = None
    job = body.model_dump() | {"config_hash":fingerprint}
    with storage.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        auth = storage.authorization(db, body.authorization_id)
        reason = denial(job, auth)
        if reason:
            storage.event(db,None,"DENIED",reason)
        elif guided:
            from .orchestration import enqueue
            try:
                queued = enqueue(db, ident, job)
            except ValueError:
                raise HTTPException(409, 'La clave de idempotencia corresponde a otra solicitud') from None
        else:
            db.execute("""INSERT INTO jobs(id,authorization_id,asset,operation,mode,config_hash,state,created_at,scenario)
                          VALUES(?,?,?,?,?,?,'QUEUED',?,?)""",
                       (ident,body.authorization_id,body.asset,body.operation,body.mode,fingerprint,time(),body.scenario))
            storage.event(db,ident,"QUEUED","Trabajo sintético preparado")
    if reason:
        raise HTTPException(403,reason)
    return queued or {"id":ident,"state":"QUEUED"}

@app.get("/api/jobs")
def list_jobs():
    return storage.jobs()

@app.get("/api/events")
def list_events():
    return storage.events()

@app.post("/api/jobs/{ident}/cancel")
def cancel(ident: str):
    with storage.connect() as db:
        n = db.execute("UPDATE jobs SET state='CANCELLED',lease_until=NULL WHERE id=? AND state IN ('QUEUED','RUNNING')",(ident,)).rowcount
        if n:
            db.execute("UPDATE workflow_runs SET phase='CANCELLED',reason='OPERATOR' WHERE job_id=?",(ident,))
            db.execute("UPDATE workflow_steps SET state='CANCELLED' WHERE run_id=? AND state IN ('PLANNED','RUNNING')",(ident,))
            storage.event(db,ident,"CANCELLED","Cancelación solicitada por operador local")
    if not n:
        raise HTTPException(409,"Trabajo ausente o ya finalizado")
    return {"state":"CANCELLED"}

@app.get('/api/jobs/{ident}/workflow')
def workflow_detail(ident: str):
    from .orchestration import details
    result = details(ident)
    if result is None:
        raise HTTPException(404, 'Revisión guiada no disponible')
    return result

@app.get('/api/jobs/{ident}/assessment')
def assessment_detail(ident: str):
    from .assessment_store import read
    with storage.connect() as db:
        result = read(db, ident)
    if result is None:
        raise HTTPException(404, 'Evaluación no disponible')
    return result

if os.path.isdir("/app/static"):
    app.mount("/", StaticFiles(directory="/app/static",html=True),name="ui")
