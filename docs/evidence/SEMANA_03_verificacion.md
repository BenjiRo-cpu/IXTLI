# Semana 3 — verificación efectiva

Fecha local: 30 de septiembre de 2026, America/Mexico_City. Periodo académico original: 10–17 de septiembre; carga prevista de 36 horas conservada. Cierre técnico comprobado. Horas declaradas por Javier conciliadas con el chat Tramites de Ixtli y registradas aparte en Notion; no equivalen a validación escolar ni permiten retrotraer actividades técnicas.

| Comprobación | Resultado observado |
|---|---|
| Backend Windows Python 3.12 | 18 passed; backend-windows.txt |
| Backend Linux sin red/read-only | 18 passed; backend-linux.txt |
| Frontend | npm ci, TypeScript estricto, Vite 7.3.6 build exitosos; 28 módulos; bundle servido por FastAPI |
| Auditoría npm | 0 vulnerabilidades reportadas tras actualizar Vite; no auditoría de toda la imagen |
| Copia limpia final | Fuentes/locks copiados a runtime/clean-final sin entornos ni expediente; runtime construido con --no-cache; grupo ixtli-s3-clean, volumen nuevo ixtli-s3-clean_data y puerto 8081; cero jobs/eventos iniciales; flujo y Stop/Start aprobados. clean-build.txt y clean-start.json. Host Docker existente reutilizado |
| Salud | app/worker saludables, SQLite ok, heartbeat vigente; compose-status.txt |
| Autorización | fixture completado, attempts=1, un COMPLETED; sin permiso 403 y DENIED; compose-integration.json |
| Persistencia | trabajo y eventos idénticos tras compose stop/start --wait; volumen conservado |
| Red worker | network_mode none; connect_ex a 192.0.2.1:443 devolvió 101 (ENETUNREACH), sin activo real |
| Contenedor worker | usuario 10001:10001, read_only, cap_drop ALL, no-new-privileges; JSON |
| Configuración inválida | /proc/ixtli.sqlite3 falla con OperationalError, salida 1 |
| Interfaz | consentimiento requerido, API/worker activos, trabajos completados y bitácora visibles; ui-synthetic.jpg |
| Play nativo | Clic Stop/Play del grupo ixtli en Docker Desktop; grupo volvió a activo y API/database/worker ok; docker-play.jpg |
| Migración Approval | v2, aprobaciones independientes y trazables; cinco autorizaciones previas/actuales con cinco approvals, cero faltantes, integrity_check ok y cero violaciones FK; schema-v2.json |

Engine 29.6.2 y Compose 5.3.1. Node 24 y Python 3.12 en imágenes con digests observados fijados en Dockerfile. Timestamps exactos de integración en UTC en JSON; fecha local de ejecución 30 de septiembre.

Las 18 pruebas cubren rechazo auditado, catálogo/activo/modo, vencimiento/huella, consentimiento, reclamación concurrente, evidencia única, persistencia al inicializar, cancelación antes/durante ejecución, revalidación, recuperación de lease, worker atrasado, Origin/Host/Fetch Metadata, campos desconocidos, inicialización simultánea, vencimiento durante ejecución, Approval independiente y migración de consentimientos v1 sin duplicación. No equivalen al corpus de 18 escenarios funcionales ni al benchmark de Semana 2.

## Fallas corregidas

- Lease sin fencing: número de intento y vigencia bloquean confirmaciones obsoletas.
- Inicialización simultánea: WAL podía devolver database locked; reintento acotado y DDL transaccional.
- Red interna de app: no publicaba puerto en este Docker; bridge para app, worker sigue sin red. Egreso app posible.
- Vite 7.1.5 vulnerable: actualizado a 7.3.6; lock regenerado.
- Error visual tras reinicio: estado de conexión separado y limpiado al recuperar API.
- Evidencia: Windows sin tzdata; registro UTC sin nueva dependencia. Primera integración comprobó persistencia pero falló al guardar JSON; repetición corregida pasó.

Advertencia pendiente: TestClient de Starlette depreca httpx y propone httpx2; pruebas pasan. No se actualizó sin evaluar compatibilidad.

## Contraste y límites

Criterios técnicos de arranque, frontend/API, persistencia, reclamación, rechazo offline y evidencia comprobados. La comprobación adicional cerró el clic Play y la prueba de build sin caché con volumen vacío independiente. No fue un host nuevo. El grupo auxiliar queda detenido; el principal continúa saludable en 8080, con datos conservados.

Semana 3 **cerrada técnicamente; revisión académica pendiente**. Aprobaciones de tests/UI exclusivamente sintéticas, sin valor académico ni permiso externo. Approval independiente implementada mediante v2, con consentimientos originales migrados una sola vez. No existe todavía un motor general de migraciones ni gates laboratorio/publicación. App tiene red; no se afirma aislamiento completo de modos.

## Correspondencia con los bloques del plan

| Bloque | Entrega y evidencia |
|---|---|
| 1 Repositorio/entorno | estructura, locks, digests, ejemplo, README; fuentes de clean-final |
| 2 Compose/FastAPI | build/frontend, healthchecks, loopback, Play y configuración inválida |
| 3 SQLite/contratos | authorizations, approvals, jobs, events, evidence; migraciones atómicas, claves externas, índices e integridad |
| 4 Worker | reclamación, fencing, recuperación, cancelación y evidencia única; suite offline |
| 5 Interfaz | salud, consentimiento, trabajos, bitácora y errores/reconexión; captura |
| 6 Integración | volumen vacío independiente, Stop/Start, rechazo auditado y worker sin red; JSON y transcripciones |

Comandos finales: docker build --no-cache --target runtime -t ixtli:s3-clean runtime/clean-final; docker build --target test -t ixtli:test runtime/clean-final; docker compose -p ixtli-s3-clean -f runtime/clean-final/compose.yaml -f tests/compose.clean.yaml up -d --no-build --wait; python tests/verify_compose.py --base-url http://127.0.0.1:8081 --project ixtli-s3-clean --compose-file runtime/clean-final/compose.yaml --output docs/evidence/clean-start.json --expect-empty. Logs build y test conservados en clean-build.txt y test-build.txt. La prueba arranca contenedores existentes; para recrear el grupo limpio usar ambos Compose y un volumen nuevo, no borrar volúmenes con datos que se quieran conservar.

Sin adaptadores reales, Redis/Celery, multiusuario, MCP operativo, inferencia o publicación. Sin captura de tráfico ni auditorías CIS/Hadolint/Dockle. Las dos skills de seguridad se usaron para controles de contenedor y wrapper determinista; fuentes y daemon no modificados.
