# S9 Fase 5 — persistencia e integración de evaluaciones derivadas

Propuesta preparada el 22/10/2026 tras [F4](../evidence/S9_fase_4_2026-10-22.md). **Aprobada e implementada el 22/10/2026.** [Acta y resultados](../evidence/S9_fase_5_2026-10-22.md). La propuesta siguiente conserva sus criterios originales; F6 requiere aprobación independiente. [Plan S9](S9_plan_desarrollo.md), [rúbricas](S9_rubricas.md) y [recuperación](../operations/S9_recuperacion.md). No se habilitarán prioridades numéricas inexistentes para aparentar integración completa.

## Contrato y comportamiento

Integrar sobre las seis operaciones sintéticas PASSIVE_PROD y guided_review, sin nueva operación ejecutable, nuevos colectores o llamadas de inferencia. Una afirmación resumida por resultado normalizado/paso con código F1 y referencia al envelope completo (observation_index=null); no inventar átomos o independencia que la fuente no conserva. El detalle original de cada adaptador permanece en la evidencia existente.

Sólo evidencia con recurso/operación/procedencia/HMAC/versión y retención verificadas puede construir referencias. La fecha del envelope se identifica como fecha del snapshot/export, sin renombrarla fecha de un incidente o configuración actual. Se conservan las fechas de observaciones internas en evidencia, sin duplicarla en el derivado. Datos incompatibles/ausentes producen evaluación no disponible con motivo neutral, no hallazgos inventados.

No transformar los exports actuales en el mundo estadístico F2 por suposición. En este incremento `confidence_enabled=false`, `numeric_rubric_enabled=false`; registrar los perfiles preparados como metadatos, no como cálculos realizados. Ejecutar composición conservadora sin inputs C fabricados, sin S/E/P y con recomendaciones vacías. Activación de C requiere validación final y proyección de procedencia compatible documentada; la rúbrica numérica exige además su revisión/calibración. Los motores offline siguen disponibles para pruebas controladas.

## Migración v7 implementada

Nueva tabla `assessments`, sin alterar filas o columnas previas:

| Campo | Regla |
| --- | --- |
| job_id | TEXT PRIMARY KEY, FK jobs(id), ON DELETE CASCADE |
| version | TEXT NOT NULL, contrato assessment-persistence-v1 |
| policy_hash | TEXT NOT NULL, misma huella consentida del trabajo |
| reference_at | REAL NOT NULL, UTC del cálculo derivado |
| expires_at | REAL NOT NULL, mínimo entre referencias y límite de retención propio |
| state | TEXT NOT NULL, CHECK: CALCULABLE/INSUFFICIENT_INFORMATION/NOT_APPLICABLE/UNAVAILABLE |
| payload | TEXT nullable, JSON cerrado de afirmaciones F1 y resultado de composición |
| input_digest | TEXT NOT NULL, digest de proyecciones normalizadas seguras, nunca de secretos crudos |
| payload_hmac | TEXT nullable, sello del derivado con dominio separado |
| hmac_key_id | TEXT NOT NULL, identificador de clave, nunca su contenido |
| created_at | REAL NOT NULL |

Exigir payload/payload_hmac ambos presentes o ambos null. Índice en expires_at. Añadir versión 7 dentro de la transacción de migraciones existente, sin commits internos; prueba de caída/reintento y preservación de migraciones 1–6. Retención propia usa configuración validada actual 1–30 días; sin referencias utilizables, aplicar su límite al registro neutral. Purga pone payload/payload_hmac=null y state=UNAVAILABLE, conservando sólo metadatos mínimos de auditoría. Nunca guardar cuerpos crudos o proyecciones de proveedor libres.

Payload versionado: trabajo/recurso/operación/modo, reference_at, afirmaciones con códigos/componentes/referencias normalizados y resumen de `rank_assessment`; versiones de contratos/método, confianza deshabilitada y rúbrica sin reglas. Máximo cuatro afirmaciones por workflow actual. El sello reutiliza material de clave local mediante HMAC con prefijo de dominio exclusivo; no copiar/mostrar la clave. El resumen jobs.result y sus estados de conclusión no se reescriben para insertar S9.

## Transacciones, consentimiento y consulta

1. Agregar descriptor assessment-persistence-v1, digest del perfil F3 preparado, versión de requisitos de rúbrica y flags deshabilitados a la huella PASSIVE_PROD. LAB_VERIFY conserva contrato y aprobación independientes. Aprobaciones PASSIVE anteriores requieren renovación para nuevas ejecuciones; no reescribir sus filas ni los trabajos terminados.
2. Al finalizar individual o guiado, revalidar permiso/plazo/lease/intento y evidencia; guardar evaluación junto con la finalización existente en la misma transacción. PK job_id impide duplicados. No escribir derivados para reclamación obsoleta, cancelación o permiso revocado. Error de derivación da estado neutral UNAVAILABLE conservando evidencia válida; fallo transaccional de SQLite revierte todo y permite recuperación, no se oculta.
3. En resultados históricos sin fila S9 no calcular en lectura, crear filas o rellenar datos. LAB y operación legacy no soportada devuelven NOT_APPLICABLE/OPERATION_NOT_SUPPORTED desde consulta sin evaluación inventada.
4. Añadir GET /api/jobs/{id}/assessment, sin escritura, purga o recálculo. ID inválido/ausente => 404 neutral. Trabajo existente sin evaluación => 200 con availability=UNAVAILABLE y reason=NOT_RECORDED; no confundirlo con fallo del trabajo.
5. Respuesta assessment-read-v1: job_id, availability AVAILABLE/UNAVAILABLE/NOT_APPLICABLE, reason codificado y assessment o null. Antes de devolver payload: sello, versión, trabajo/recurso/huella originalmente consentida, estado COMPLETED y referencias vigentes. Vencido/alterado/incompatible => null con motivo, sin filtrar HMAC o errores internos. No exigir una aprobación nueva sólo por leer históricos válidos; no ampliar acceso local existente.
6. Worker purga derivados vencidos con la limpieza de evidencia en la misma transacción; GET aplica además comprobación de fecha para ocultarlos aunque el worker esté detenido. Si vence cualquier referencia, se retira el payload derivado. No devolver prioridades antiguas desde caché.
7. Health anuncia un descriptor de evaluación separado del catálogo y workflow: versión, flags confidence_enabled=false/numeric_rubric_enabled=false/final_validated=false. Sin cambios UI en F5 ni declarar que existe prioridad calibrada.

## Aceptación, despliegue y salida

- Migración v6→v7 vacía y sobre copia consistente, caída entre DDL/versionado, reintento e integridad/FK; nueve tablas históricas idénticas.
- Seis operaciones × tres escenarios, cinco recursos guiados × tres, rechazo sin permiso/huella antigua, cancelación, revocación durante derivación, doble worker, replay y reinicio.
- Derivado alterado/vencido/versionado desconocido, retención con worker detenido, evidencia sin fecha/procedencia válida, históricos sin fila, LAB y legacy; GET no escribe.
- Canarios fuera de payload/logs/API, claves/tokens no persistidos, ausencia de C/S/E/P inventadas y recomendaciones vacías con motivo. Estados de ejecución independientes de disponibilidad de evaluación.
- Suites backend/frontend/build y aceptación aislada en único proyecto ixtli-s9 sobre volumen independiente; no sembrar producción. Backup nuevo previo al despliegue, imagen anterior preservada y Docker sin borrar datos.
- Dos commits verificables: `feat: persist versioned technical assessments` y `feat: integrate assessments with authorized review execution`. Acta, arquitectura/recuperación, Notion y grafo; sin push automático.
- Preparar F6 de presentación para aprobación, no ejecutarla. Reversión tras v7 requiere revisar retención/compatibilidad; no arrancar ciegamente una imagen v6 ni restaurar una base antigua.
