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
- catalog.py: fuente de operaciones, recursos y procedencia; publica seis capacidades sintéticas ejecutables con alcance exacto; catálogo v5, sin operaciones preparadas pendientes.
- policy.py: reglas de alcance/modo/operación y huella de autorización del catálogo.
- storage.py: SQLite, migraciones, autorizaciones, reclamación y persistencia.
- worker.py: ciclo de ejecución y heartbeat.
- adapters.py: fachada y registro de adaptadores; descubrimiento/correlación y certificados sintéticos.
- passive_contracts.py: contratos acotados de los conjuntos y detalles de evidencia pasiva.
- exposure_contracts.py: contratos de metadatos de identidades y proyecciones seguras de repositorios.
- identity_exposure.py / identity_fixtures.py: adaptador offline y fixtures F13–F15; proyección canónica y comprobación de resultados/digest antes de normalizar. Se integra mediante colector dedicado desde Fase 4.
- repository_signals.py / repository_fixtures.py: detector acotado de archivos sintéticos en memoria y F16–F18; HMAC de coincidencias y sello de proyección, sin contenido en evidencia. Su despacho dedicado evita serializar archivos crudos en la fachada genérica.
- email_posture.py: interpretación sintética de SPF/DMARC exactos y metadatos DKIM conocidos.
- indexed_services.py: interpretación de servicios/tecnologías reportados en conjuntos sintéticos.
- week6_fixtures.py: datos propios de correo y servicios para escenarios positivos, negativos y ambiguos.
- evidence.py: normalización, HMAC, duplicados y retención.
- lab.py: fixture de laboratorio aislado opcional.

La aprobación no se amplía a activos descubiertos. UNKNOWN no implica éxito ni vulnerabilidad confirmada. El laboratorio requiere autorización propia.

Desde Fase 1 de S7, `synthetic-catalog-v5` incorpora a la huella pasiva el alcance, fuente y habilitación de las capacidades declaradas. Las aprobaciones previas no se reescriben; su reutilización se rechaza por huella distinta. La identidad sintética se autoriza por separado y no participa en descubrimiento. `/api/health` distingue `capabilities` de `prepared_capabilities`; estas últimas no se ejecutan ni aparecen como opciones del formulario. La base conserva esquema v4.

Los contratos de evidencia sólo admiten metadatos enumerados, referencias simbólicas, fechas y huellas HMAC; no contraseñas, hashes de contraseña, contenido de archivo o fragmentos reutilizables. Fases 2/3 implementan clasificación y normalización offline de identidades/repositorios, con corte `as_of` autenticado y postura actual desconocida. La ruta de repositorios procesa contenido efímero propio antes de producir metadatos, firma esa proyección y verifica el sello antes de persistir. El digest público jamás se calcula sobre el archivo crudo. Es un detector limitado a patrones sintéticos propios, no un escáner general. La aceptación de evidencia no concede permiso de ejecución: API/worker exigen aprobación vigente y exacta también para ambas operaciones. Fase 4 habilita ambas juntas sin ampliar descubrimiento; ver [aceptación S7](../evidence/S7_fase_4_2026-10-21.md).

## Presentación y estado de la interfaz

- `frontend/src/presentation.ts`: tipos frontend, vocabulario, estados, conclusiones, errores, acontecimientos y fechas. `readResult` maneja resultados ausentes, históricos o malformados sin fabricar conclusiones.
- `frontend/src/Results.tsx`: `FriendlyResult`, `FriendlyHistory`, `EvaluationPicker` y `TechnicalView`. Los originales se muestran como texto escapado; el cambio de vista conserva la evaluación elegida.
- `frontend/src/main.tsx`: navegación, formulario, consentimiento, polling e integración de vistas. Escenario y laboratorio se agrupan en Opciones de demostración.
- `frontend/src/JobRow.tsx`: seguimiento y cancelación disponible según el estado de ejecución.
- `frontend/src/SelectField.tsx` y `Appearance.tsx`: controles accesibles y preferencia Claro/Oscuro/Sistema.
- `frontend/src/MorphingIcon.tsx`: paths propios y binding React de Morphicons 1.7.1 para chevrons e información/cierre; `motion.ts` notifica la modalidad de entrada para que el teclado tenga respuesta inmediata. La preferencia de movimiento reducido se respeta dentro del motor JavaScript.

Cambiar recurso, capacidad, escenario o modo retira el consentimiento correspondiente. Abrir opciones, navegar o cambiar apariencia conserva el formulario. La simplificación del lenguaje no cambia API, permisos ni almacenamiento. Finalizada describe la ejecución y es independiente de la conclusión de la evidencia.

La presentación actual tiene doce pruebas de normalización y diez de renderizado SSR. El puente `frontend/scripts/verify-s7-results.mjs` contrasta además los 18 resultados API/worker con la presentación. Las observaciones de identidad/repositorio se validan por discriminador, versiones, alcance, fechas, conteo y cobertura; nunca se muestran huellas o referencias simbólicas en el resumen. No cambia la decisión del backend. Sus comprobaciones y límites se documentan en [Lenguaje claro y Vista técnica](../ui/LENGUAJE_CLARO.md).

## Referencias

[Especificación](../requirements/SEMANA_02_especificacion_v0.1.md), [Semana 5](../requirements/SEMANA_05_capacidades_1_2.md), [Semana 6](../requirements/SEMANA_06_capacidades_3_4.md), [decisiones](../decisions/README.md), [verificación S6](../evidence/SEMANA_06_verificacion.md), [auditoría UI](../ui/AUDIT.md) y [diseño](../../DESIGN.md). El anteproyecto administrativo se conserva fuera del repositorio.

## Integración S7 (21/10/2026)

```mermaid
flowchart LR
    UI[Formulario y permiso exacto] --> API[API y catálogo v5]
    API --> W[Worker con lease y fencing]
    W --> I[Identidad: metadatos tipados]
    W --> R[Repositorio: contenido efímero]
    R --> D[Detector y proyección redactada]
    D --> H[HMAC y sello de proyección]
    I --> N[Normalizador y revalidación]
    H --> N
    N --> P[Revalidar permiso y persistir]
    P --> S[Resumen cotidiano]
    P --> T[Vista técnica redactada]
```

Esquema SQLite conserva migraciones 1–4. Cambiar catálogo invalida reutilización de consentimiento v4 sin reescribir sus filas. Los contratos del laboratorio y el alcance anterior de descubrimiento se mantienen. Fase 5 permanece propuesta: todavía no hay workflow guiado, migración v5 ni IA operativa.
