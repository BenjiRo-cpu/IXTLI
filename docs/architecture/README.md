# Arquitectura implementada

La instancia local se compone de app (FastAPI y bundle React), worker y un volumen SQLite compartido. Compose expone app en 127.0.0.1:8080; worker no tiene red. No hay Redis, Celery ni proveedor de IA operativo.

## Recorrido de una evaluación

1. La interfaz recoge activo exacto, capacidad, escenario, operador y consentimiento.
2. La API persiste autorización y aprobación independientes, con vigencia y huella del catálogo.
3. La API valida el trabajo; el worker reclama mediante lease y número de intento.
4. El worker revalida permisos y ejecuta el adaptador sintético correspondiente.
5. Se persisten resultado normalizado, procedencia, fechas, HMAC y eventos.
6. La interfaz consulta salud, trabajos y eventos cada dos segundos. El SVG decorativo permanece estable durante estas actualizaciones.

## Módulos

- api.py: rutas, validación de peticiones y entrega del frontend.
- policy.py: catálogo y reglas de alcance/modo/operación.
- storage.py: SQLite, migraciones, autorizaciones, reclamación y persistencia.
- worker.py: ciclo de ejecución y heartbeat.
- adapters.py: descubrimiento/correlación y certificados sintéticos.
- evidence.py: normalización, HMAC, duplicados y retención.
- lab.py: fixture de laboratorio aislado opcional.

La aprobación no se amplía a activos descubiertos. UNKNOWN no implica éxito ni vulnerabilidad confirmada. El laboratorio requiere autorización propia.

## Referencias

[Especificación](../requirements/SEMANA_02_especificacion_v0.1.md), [Semana 5](../requirements/SEMANA_05_capacidades_1_2.md), [decisiones](../decisions/README.md), [verificación](../evidence/SEMANA_05_verificacion.md) y [diseño](../../DESIGN.md). El anteproyecto administrativo se conserva fuera del repositorio.
