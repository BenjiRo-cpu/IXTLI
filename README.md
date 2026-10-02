# IXTLI

MVP local de evaluación de activos autorizados con datos exclusivamente sintéticos. FastAPI, React/TypeScript/Vite, worker y SQLite persistente en Docker Compose. No evalúa activos reales ni consulta proveedores externos.

## Capacidades actuales

- Descubrimiento y correlación de activos; certificados y Certificate Transparency sobre conjuntos sintéticos.
- Escenarios positivo, negativo y ambiguo; resultados FOUND, NO_SIGNAL y UNKNOWN.
- Autorización explícita por activo y modo, revalidación del worker, cancelación y bitácora.
- Evidencia normalizada con procedencia, fechas, HMAC, referencia de duplicados y retención sintética.
- Interfaz adaptable, apariencia Claro/Oscuro/Sistema, navegación y fondo fijos; barrido de obsidiana con movimiento reducido.

## Arranque local

Requisitos: Git para clonar, Docker con contenedores Linux y Compose v2; Python 3.12 para preparar la clave local y ejecutar verificaciones del host. La compilación de Node y las dependencias del backend se ejecutan dentro de Docker.

Desde la carpeta del repositorio:

```powershell
python scripts/init_local.py
docker compose build
docker compose up -d --wait
```

Abrir [IXTLI local](http://127.0.0.1:8080/). El primer build necesita Internet para obtener imágenes y paquetes. La ejecución de fixtures funciona offline. La clave se genera una vez en runtime/evidence-hmac.key y nunca debe subirse a Git.

Actualizar código: `docker compose up -d --build --wait`. Detener: `docker compose stop`; reanudar: `docker compose start`. SQLite se conserva en el volumen ixtli_data. No usar `docker compose down -v` si se necesitan los datos. El puerto 8080 debe estar libre.

## Uso y API

Seleccionar capacidad, activo y escenario; indicar operador y aprobar explícitamente el activo/modo. La aprobación del dominio raíz no autoriza subdominios, IP ni repositorios. Certificados no admite repositorios. La autorización tiene vigencia de una hora y está ligada a la huella del catálogo.

GET /api/health, /api/jobs y /api/events. POST /api/authorizations, /api/jobs y /api/jobs/{id}/cancel. La API y el worker muestran salud observada. No hay autenticación multiusuario: procesos locales pueden usar la API; requiere un host confiable.

## Verificación

```powershell
docker build --target test -t ixtli:test .
docker run --rm --network none --read-only --tmpfs /tmp:rw,noexec,nosuid,size=64m --cap-drop ALL --security-opt no-new-privileges:true ixtli:test python -m pytest -q -p no:cacheprovider tests
```

Con Compose encendido y Python en el host: `python tests/verify_week5.py`. Las verificaciones de integración agregan fixtures y reinician exclusivamente el grupo configurado, conservando el volumen. Revisar sus opciones antes de ejecutarlas contra otra instancia.

El registro histórico de Semana 5 documenta 52 pruebas en Windows/Linux y seis escenarios integrados. Son resultados de esa ejecución, no una garantía de cada entorno futuro: [evidencia](docs/evidence/SEMANA_05_verificacion.md).

## Seguridad y límites

PASSIVE_PROD usa fixtures offline. LAB_VERIFY es un laboratorio sintético opcional, aislado por Unix socket, con destino y aprobación independientes; se habilita mediante tests/compose.lab.yaml y tests/compose.s4.yaml. La instancia principal conserva app y worker.

Worker sin red; usuario 10001, raíz de solo lectura, capacidades eliminadas y no-new-privileges. App expone únicamente loopback y usa un perfil seccomp derivado de moby/profiles. Host y Docker son parte de la frontera de confianza. No se afirma cumplimiento CIS ni auditoría completa.

SQLite usa WAL, claves externas y migraciones v1–v4. Lease de 30 s, máximo tres reclamaciones y fencing por intento; no garantiza una única ejecución de efectos externos futuros. Retención sintética de siete días, configurable entre 1 y 30; no acredita borrado forense. Certificados históricos no confirman la postura TLS actual.

Ingesta real, proveedores externos, modelos de IA operativos, priorización completa, publicación y multiusuario permanecen pendientes.

## Código y documentación

- backend/src/ixtli: API, autorización, almacenamiento, adaptadores y worker.
- frontend: interfaz compilada y recursos autoalojados.
- tests: contratos, políticas, fixtures e integración.
- security: perfil seccomp y licencia.
- scripts/init_local.py: preparación de clave local.
- [Arquitectura](docs/architecture/README.md), [decisiones](docs/decisions/README.md) y [diseño](DESIGN.md).
- [Materiales de terceros](THIRD_PARTY_NOTICES.md).

Herramientas del asistente, skills, grafos, runtime, credenciales y documentos personales quedan fuera de Git. El código propio no tiene una licencia de distribución elegida; las licencias de terceros se conservan.
