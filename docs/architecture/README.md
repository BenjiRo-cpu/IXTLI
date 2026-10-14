# Arquitectura implementada

La instancia local se compone de app (FastAPI y bundle React), worker y un volumen SQLite compartido. Compose expone app en 127.0.0.1:8080; worker no tiene red. No hay Redis, Celery ni proveedor de IA operativo.

## Recorrido de una evaluación

1. La interfaz recoge activo exacto, capacidad, escenario, operador y consentimiento.
2. La API persiste autorización y aprobación independientes, con vigencia y huella del catálogo.
3. La API valida el trabajo; el worker reclama mediante lease y número de intento.
4. El worker revalida permisos y ejecuta el adaptador sintético correspondiente.
5. Se persisten resultado normalizado, procedencia, fechas, HMAC y eventos.
6. La interfaz consulta salud, trabajos y eventos cada dos segundos. El SVG decorativo permanece estable durante estas actualizaciones.
7. La capa de presentación traduce estados, motivos, errores y fechas; Resultados explica la evidencia y Vista técnica conserva los datos originales. La fecha de ejecución se distingue de la fecha de información consultada.

## Módulos

- api.py: rutas, validación de peticiones y entrega del frontend.
- policy.py: catálogo y reglas de alcance/modo/operación.
- storage.py: SQLite, migraciones, autorizaciones, reclamación y persistencia.
- worker.py: ciclo de ejecución y heartbeat.
- adapters.py: fachada y registro de adaptadores; descubrimiento/correlación y certificados sintéticos.
- passive_contracts.py: contratos acotados de los conjuntos y detalles de evidencia pasiva.
- email_posture.py: interpretación sintética de SPF/DMARC exactos y metadatos DKIM conocidos.
- indexed_services.py: interpretación de servicios/tecnologías reportados en conjuntos sintéticos.
- week6_fixtures.py: datos propios de correo y servicios para escenarios positivos, negativos y ambiguos.
- evidence.py: normalización, HMAC, duplicados y retención.
- lab.py: fixture de laboratorio aislado opcional.

La aprobación no se amplía a activos descubiertos. UNKNOWN no implica éxito ni vulnerabilidad confirmada. El laboratorio requiere autorización propia.

## Presentación y estado de la interfaz

- `frontend/src/presentation.ts`: tipos frontend, vocabulario, estados, conclusiones, errores, acontecimientos y fechas. `readResult` maneja resultados ausentes, históricos o malformados sin fabricar conclusiones.
- `frontend/src/Results.tsx`: `FriendlyResult`, `FriendlyHistory`, `EvaluationPicker` y `TechnicalView`. Los originales se muestran como texto escapado; el cambio de vista conserva la evaluación elegida.
- `frontend/src/main.tsx`: navegación, formulario, consentimiento, polling e integración de vistas. Escenario y laboratorio se agrupan en Opciones de demostración.
- `frontend/src/JobRow.tsx`: seguimiento y cancelación disponible según el estado de ejecución.
- `frontend/src/SelectField.tsx` y `Appearance.tsx`: controles accesibles y preferencia Claro/Oscuro/Sistema.
- `frontend/src/MorphingIcon.tsx`: paths propios y binding React de Morphicons 1.7.1 para chevrons e información/cierre; `motion.ts` notifica la modalidad de entrada para que el teclado tenga respuesta inmediata. La preferencia de movimiento reducido se respeta dentro del motor JavaScript.

Cambiar recurso, capacidad, escenario o modo retira el consentimiento correspondiente. Abrir opciones, navegar o cambiar apariencia conserva el formulario. La simplificación del lenguaje no cambia API, permisos ni almacenamiento. Finalizada describe la ejecución y es independiente de la conclusión de la evidencia.

El incremento de presentación tiene ocho pruebas de normalización y siete de renderizado SSR. Sus comprobaciones y límites se documentan en [Lenguaje claro y Vista técnica](../ui/LENGUAJE_CLARO.md).

## Referencias

[Especificación](../requirements/SEMANA_02_especificacion_v0.1.md), [Semana 5](../requirements/SEMANA_05_capacidades_1_2.md), [Semana 6](../requirements/SEMANA_06_capacidades_3_4.md), [decisiones](../decisions/README.md), [verificación S6](../evidence/SEMANA_06_verificacion.md), [auditoría UI](../ui/AUDIT.md) y [diseño](../../DESIGN.md). El anteproyecto administrativo se conserva fuera del repositorio.
