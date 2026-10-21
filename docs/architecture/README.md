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
- catalog.py: fuente de operaciones, recursos y procedencia; separa cuatro capacidades ejecutables de dos contratos preparados y bloqueados.
- policy.py: reglas de alcance/modo/operación y huella de autorización del catálogo.
- storage.py: SQLite, migraciones, autorizaciones, reclamación y persistencia.
- worker.py: ciclo de ejecución y heartbeat.
- adapters.py: fachada y registro de adaptadores; descubrimiento/correlación y certificados sintéticos.
- passive_contracts.py: contratos acotados de los conjuntos y detalles de evidencia pasiva.
- exposure_contracts.py: contratos de metadatos de identidades y proyecciones seguras de repositorios.
- identity_exposure.py / identity_fixtures.py: adaptador offline y fixtures F13–F15; proyección canónica y comprobación de resultados/digest antes de normalizar. Sigue separado del registro ejecutable hasta Fase 4.
- repository_signals.py / repository_fixtures.py: detector acotado de archivos sintéticos en memoria y F16–F18; HMAC de coincidencias y sello de proyección, sin contenido en evidencia. Tampoco está registrado para ejecución hasta Fase 4.
- email_posture.py: interpretación sintética de SPF/DMARC exactos y metadatos DKIM conocidos.
- indexed_services.py: interpretación de servicios/tecnologías reportados en conjuntos sintéticos.
- week6_fixtures.py: datos propios de correo y servicios para escenarios positivos, negativos y ambiguos.
- evidence.py: normalización, HMAC, duplicados y retención.
- lab.py: fixture de laboratorio aislado opcional.

La aprobación no se amplía a activos descubiertos. UNKNOWN no implica éxito ni vulnerabilidad confirmada. El laboratorio requiere autorización propia.

Desde Fase 1 de S7, `synthetic-catalog-v4` incorpora a la huella pasiva el alcance, fuente y habilitación de las capacidades declaradas. Las aprobaciones previas no se reescriben; su reutilización se rechaza por huella distinta. La identidad sintética se autoriza por separado y no participa en descubrimiento. `/api/health` distingue `capabilities` de `prepared_capabilities`; estas últimas no se ejecutan ni aparecen como opciones del formulario. La base conserva esquema v4.

Los contratos de evidencia sólo admiten metadatos enumerados, referencias simbólicas, fechas y huellas HMAC; no contraseñas, hashes de contraseña, contenido de archivo o fragmentos reutilizables. Fases 2/3 implementan clasificación y normalización offline de identidades/repositorios, con corte `as_of` autenticado y postura actual desconocida. La ruta de repositorios procesa contenido efímero propio antes de producir metadatos, firma esa proyección y verifica el sello antes de persistir. El digest público jamás se calcula sobre el archivo crudo. Es un detector limitado a patrones sintéticos propios, no un escáner general. La aceptación de evidencia no concede permiso de ejecución: API/worker siguen bloqueando ambas operaciones; ver [acta de Fase 3](../evidence/S7_fase_3_2026-10-21.md) y [propuesta de integración](../requirements/S7_fase_4_integracion.md).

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
