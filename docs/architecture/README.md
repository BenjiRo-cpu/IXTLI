# Arquitectura implementada

La instancia local se compone de app (FastAPI y bundle React), worker y un volumen SQLite compartido. Compose expone app en 127.0.0.1:8080; worker no tiene red. Hay orquestación por API con propuestas de inferencia simulada y validación determinista externa, sin Redis, Celery ni modelo o proveedor AWS real activo.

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
- workflow_contract.py / orchestration.py: plan exacto, reservas, estados, recuperación y autoridad externa al proveedor.
- inference.py / bedrock.py: contratos estrictos, proveedor guionado contextual y conector Converse inyectable probado con stubs; sin activación AWS.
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

Desde Fase 1 de S7, `synthetic-catalog-v5` incorpora a la huella pasiva el alcance, fuente y habilitación de las capacidades declaradas. Las aprobaciones previas no se reescriben; su reutilización se rechaza por huella distinta. La identidad sintética se autoriza por separado y no participa en descubrimiento. `/api/health` distingue `capabilities` de `prepared_capabilities`; estas últimas no se ejecutan ni aparecen como opciones del formulario. La migración v5 incorpora el ledger del workflow sin reescribir las tablas históricas.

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

Al cierre de S7 se conservaban migraciones 1–4. Cambiar catálogo invalida reutilización de consentimiento v4 sin reescribir sus filas. Los contratos del laboratorio y el alcance anterior de descubrimiento se mantienen. Fase 5 incorporó el backend guiado y v5 sin inferencia; la simulación posterior se describe en Fase 6 abajo.

## Orquestación persistente — checkpoint histórico de Fase 5

- `workflow_contract.py`: contrato versionado `guided-synthetic-v1`, lista compatible exacta por recurso, migración v5 y reservas atómicas. No recibe herramientas, planes, presupuestos ni argumentos libres de la API.
- `orchestration.py`: observa, planea, valida, ejecuta, evalúa y finaliza con el worker existente. No llama a modelos. El plan enumera sólo operaciones del catálogo para el mismo recurso; ningún descubrimiento amplía alcance.
- `policy.py`: la huella de consentimiento guiado incluye contrato/límites y huella individual. Un permiso individual no autoriza el workflow ni viceversa. Huellas de las seis capacidades individuales y laboratorio permanecen compatibles.
- `api.py`: autorizar con `workflow=guided_review`, crear trabajo con `operation=guided_review` e `idempotency_key`, consultar el detalle en `GET /api/jobs/{id}/workflow`. La lista de `workflows` en salud es independiente de `capabilities`. No hay selector guiado en frontend todavía.
- `workflow_runs`: versión, plan/digest, fase, reloj persistente y presupuestos reservados. Clave de idempotencia almacenada como SHA-256 de un token de protocolo opaco, no como texto del cliente; se vincula a solicitud, consentimiento y plan. No es una huella de contenido de repositorio.
- `workflow_steps`: pasos y proyecciones normalizadas; `workflow_reservations`: ledger de reservas y consumo. Las proyecciones no duplican contenido crudo y conservan HMAC/sello/retención. Al vencer un paso se retira su payload y el resumen derivado; se mantiene el registro de ejecución.

La creación y las reservas usan transacciones `BEGIN IMMEDIATE`. Repetir la misma solicitud vigente devuelve el mismo trabajo; reutilizar clave con otro alcance/plan/consentimiento se rechaza. La reclamación usa lease/intento como fencing: sólo el propietario vigente puede guardar resultados. Recuperación omite pasos ya confirmados y cobra de nuevo un intento abandonado; no reembolsa reservas dudosas. No se promete exactamente una ejecución externa.

Límites: 12 unidades planificadas/intentos reservados, 6 herramientas, 4 llamadas de proveedor, 60 segundos, 8192 tokens y 50000 micro-USD simulados (USD 0.05). El presupuesto se reserva antes de llamar. Transiciones son acontecimientos, no pasos extra. El proveedor no se invoca en Fase 5 y su consumo permanece cero; su reserva se prueba como contabilidad para la siguiente fase.

El plazo absoluto comienza al encolar y sobrevive a reinicios; el reloj monotónico acota cada reclamación y una regresión del reloj de pared falla de forma cerrada. Se comprueban plazo, permiso, contrato y fencing antes y después de cada colector. Los colectores de esta fase son offline y acotados; no hay preempción forzada dentro de una función Python bloqueada.

Resumen determinista: cualquier señal sustentada conserva FOUND, todas las comprobaciones negativas dan NO_SIGNAL y el resto UNKNOWN. No calcula riesgo, gravedad ni compromiso actual. Referencias apuntan a pasos con evidencia normalizada; el frontend guiado y sus explicaciones finales se integrarán en Fase 7.

[Pruebas/migración/recuperación Fase 5](../evidence/S8_fase_5_2026-10-21.md) · [Propuesta Fase 6](../requirements/S8_fase_6_inferencia_simulada.md).

## Inferencia contextual — Fase 6 actual

`guided-synthetic-v2` conserva el plan compatible exacto y añade `scripted-context-v1`. El primer colector sigue una decisión determinista. Después de cada observación, un proveedor guionado propone continuar o finalizar; el validador externo exige recurso, operación siguiente, cobertura, motivo y referencias exactos. El resumen final continúa determinista, sin diagnóstico de situación actual. No existe UI guiada hasta Fase 7.

`inference.py` centraliza entrada/salida estrictas y selección fail-closed: sólo `scripted`. El contexto es una proyección mínima revalidada de evidencia normalizada: recurso, plan y prefijo ordinal/operación/estado. Copia independiente al proveedor; no nombres, secretos, cuerpos, HMAC ni argumentos libres. Permisos, fencing, plazos y evidencia se revalidan antes y después de inferir.

SQLite v6 añade `inference_decisions` con clave run/ordinal, digest de contexto, respuesta validada y FK a la reserva. No modifica las tablas v1–v5 ni su historia. Una decisión confirmada se valida y reutiliza al recuperar; una reserva abandonada sigue cargada. Cancelación/revocación/claim obsoleto impiden guardar propuesta o continuar. La retención borra payloads/resumen, conservando el ledger mínimo de estados/referencias y uso simulado.

Cada propuesta reserva 2048 unidades (1536 entrada/512 salida), 4096 micro-USD ficticios. El proveedor guionado usa bytes serializados como unidades simuladas, no tokens de un modelo. Tarifa ficticia 2 por unidad; consumo declarado estricto y coste consistente, sin reembolso de reserva. Cuatro inferencias pueden consumir 8192 unidades/16384 micro-USD reservados; los límites globales siguen 12 intentos, 6 herramientas, 4 inferencias, 60 segundos y 50000 micro-USD. Una recuperación puede agotarlos y detener la revisión.

`bedrock.py` es una interfaz Converse de cliente inyectado, probada con dobles de protocolo y un caso por el motor completo. Exige región/modelo explícitos, timeouts 2/5 s y `total_max_attempts=1`, respuesta textual assistant/end_turn y usage válido. No importa SDK, obtiene credenciales ni crea cliente; no tiene activación runtime. No hay egreso ni llamadas AWS, ni garantía de transporte/SDK real o preempción forzada Python. Referencias oficiales y límites en el acta.

Cambiar el contrato guiado invalida permisos guiados v1 sin reescribirlos. La huella individual del catálogo v5 y los controles LAB se conservan. `GET /api/jobs/{id}/workflow` expone también decisiones validadas; el cliente no envía plan, prompts, presupuesto o herramientas libres.

[Acta Fase 6](../evidence/S8_fase_6_2026-10-21.md) · [Integración UI propuesta para Fase 7](../requirements/S8_fase_7_integracion.md).

## Integración frontend guiada — Fase 7 actual

Sin modificaciones de backend, API, esquema v6 o política de red. `main.tsx` consulta el workflow de health, presenta elección individual/guiada y pide aprobación específica. `review-request.ts` mantiene intención/idempotencia en memoria para reintento guiado. Cambios de alcance/flujo/contrato invalidan consentimiento; LAB permanece individual. Una selección frontend nunca sustituye la validación del servidor.

`guided.ts` comprueba coherencia de resultado/trabajo/plan/referencias, versión v1/v2, estados y expiración antes de mostrar conclusión. No verifica HMAC ni concede permisos; esas garantías permanecen en backend. `GuidedResult.tsx` muestra avance desde filas reales y disclosures de evidencia; `IndividualResult.tsx` reutiliza las seis explicaciones en modo compacto. `Results.tsx` enruta resumen/registro técnico; `JobRow.tsx` mantiene cancelación y foco. Los presupuestos se explican como simulados.

El polling del detalle corresponde sólo a la evaluación seleccionada, descarta respuestas obsoletas y conserva formulario/selección/fondo. Desconexión no produce una conclusión basada en datos anteriores. API/worker siguen separando propuesta simulada y autoridad externa; no hay AWS real.

S8 cerrada técnicamente en su alcance sintético después de aceptación API/worker/presentación, despliegue y comprensión del usuario. [Acta y límites](../evidence/S8_fase_7_2026-10-21.md). Vite fijado en 7.3.7 como herramienta de build; no servidor de desarrollo en producción.

## Contratos S9 — Fase 1 preparatoria

`assessment_contracts.py` incorpora modelos estrictos de referencias, hallazgos, componentes opcionales y evaluación experimental. Valida recurso/capacidad/operación/plan, identidad estable, fechas y disponibilidad; no extrae evidencia, verifica HMAC/consentimiento ni calcula probabilidades o riesgo. Los 18 códigos separan información, observaciones revisables e incertidumbre. Sólo revisables pueden representar una prioridad futura; B sigue null y current_posture UNKNOWN.

Ningún módulo operativo los importa todavía. API/worker, envelope firmado, catálogo v5, workflow v2, SQLite v6 y UI mantienen el comportamiento S8; no hay endpoint assessment ni perfil entrenado. [Interpretación](../requirements/S9_interpretacion.md), [acta F1](../evidence/S9_fase_1_2026-10-22.md) y [propuesta F2](../requirements/S9_fase_2_corpus.md). La futura integración deberá comprobar evidencia/políticas/retención además de la forma del contrato.

## Corpus experimental S9 — Fase 2 offline

`corpus_audit.py` y `scripts/build_s9_corpus.py` incorporan auditoría/reproducción stdlib de 360 casos sintéticos separados en inputs/oráculo/manifest, protocolo y freeze, más 16 supplemental fuera del ajuste. No están integrados en API/worker/UI ni entrenan un modelo. La proyección experimental declara independencia simulada, no la atribuye a exports existentes; los datos no demuestran riesgo o postura actual.

[Protocolo](../requirements/S9_corpus_protocolo.md), [acta F2](../evidence/S9_fase_2_2026-10-22.md) y [F3 propuesta](../requirements/S9_fase_3_confianza.md). Dos estratos de desarrollo carecen de clase negativa y exigirán abstención. Los hashes/control de particiones no sustituyen revisión experta ni garantizan calibración. Producción conserva catálogo v5, workflow v2, SQLite v6 y worker sin red.

## Confianza experimental S9 — Fase 3 offline

`confidence.py` y `scripts/fit_s9_confidence.py` implementan Laplace por estrato y mapa global PAVA mediante Fraction, con particiones dev/cal separadas y freeze/perfil fijados por digest confiable. Predictor puro sobre proyección experimental; conserva abstenciones y devuelve sólo C/motivo, sin S/E/P o autoridad. Los grupos independientes son supuestos sintéticos, no datos inferidos de exports actuales.

[Perfil offline](../evidence/S9_confidence_profile_v1.json), [acta F3](../evidence/S9_fase_3_2026-10-22.md) y [F4 propuesta](../requirements/S9_fase_4_prioridad.md). Ningún módulo operativo importa o activa el perfil. Sin predicciones finales/Brier/validación experta, migración, endpoint nuevo o cambio UI; el runtime conserva S8.

## Composición conservadora S9 — Fase 4 offline

`priority.py` vincula C a proyección/perfil F3, revalida contexto y descarta componentes recibidos. Catálogo de 18 requisitos y cero rúbricas numéricas habilitadas: S/E/P siguen ausentes, con informativos/pendientes y motivos/referencias. `rank_assessment` no transforma P externa en autoridad ni da recomendaciones sin soporte. La vinculación estructural no acredita HMAC o permiso.

Producto racional, orden estable/Top 3 y sensibilidad ±5% se verifican únicamente mediante ArithmeticVector/trials marcados CONSTRUCTED_ARITHMETIC_ONLY, separados de Findings/rúbricas. [Requisitos](../requirements/S9_rubricas.md), [acta F4](../evidence/S9_fase_4_2026-10-22.md) y [F5 propuesta](../requirements/S9_fase_5_integracion.md). No cambia producto/API/UI/SQLite, corpus o perfil. La integración futura no habilitará números sin evidencia/calibración correspondientes.


## S9 Fase 5 — derivados conservadores persistidos

assessment_store.py conecta contratos F1/composición F4 con evidencia verificada al finalizar, sin habilitar C/S/E/P. Tabla assessments SQLite v7 aditiva, HMAC con dominio propio sobre metadatos/payload, referencias exactas y retención mínima. Guarda con COMPLETED en la transacción del worker y revalida permiso/fencing/plazo; derivación pura fallida es neutral, SQLite falla con rollback. La huella PASSIVE incorpora descriptor/versiones/perfil preparado y flags false; LAB independiente intacto.

GET /api/jobs/{id}/assessment es de lectura: valida sello/contrato, estado y consentimiento original, y referencias vigentes; no rellena históricos, purga o calcula ranking. assessment-read-v1 distingue disponibilidad del estado de ejecución, con motivos fijos. Purga elimina payload/sello sin conservar crudos; no publica claves/HMAC. Fecha snapshot/export separada de cálculo y ejecución. Fuente íntegra no implica verdad/actualidad ni independencia acreditada.

[Acta F5](../evidence/S9_fase_5_2026-10-22.md) y [F6 propuesta](../requirements/S9_fase_6_presentacion.md). Imagen 8080 desplegada y nueve tablas previas intactas; cero derivados históricos/ensayos productivos. La UI no cambia hasta aprobación F6. Perfil offline y corpus congelado permanecen separados del mundo de exports; prioridades numéricas/validación final pendientes.


## S9 Fase 6 — presentación derivada en ensayo

assessment.ts valida el contrato de lectura, descriptor fijo/flags false, semántica y referencias sin calcular riesgo. AssessmentResult explica los 18 códigos y las ausencias; metadatos/datos originales validados sólo en Vista técnica. watchAssessment usa GET cancelable, generación, timeout, polling secuencial/deduplicado y vencimiento independiente. No cambia backend, permisos, almacenamiento, corpus o perfil. [Acta parcial F6](../evidence/S9_fase_6_2026-10-22.md): lenguaje aprobado, 46 frontend y 791 backend Linux correctos; 33 derivados reales/60 observaciones contrastados. Bloqueo inicial del navegador resuelto; ronda visual/teclado/reduced-motion confirmada, con cierre Radix corregido y emulación documentada. Sin despliegue F6 porque revisión automática exige autorización explícita para 8080. F7 propuesta condicionada a despliegue/cierre y aprobación.


## Cierre efectivo F7 — 22/10/2026

F7 autorizada y ejecutada: [acta](../evidence/S9_fase_7_2026-10-22.md). Evaluación final congelada: 76/90 cubiertos, 14 abstenciones; Brier modelo 0.146431 frente a baseline 0.144178 (no mejora), precisión 82.89% (no alcanza90%), exhaustividad100%, F1 90.65%. Gates estadísticos no superados; no se ajustó el método. S9 cierra como incremento conservador con pendientes explícitos, sin validar riesgo numérico. Producto F6 en8080 conservado; confianza/rúbricas/final_validated=false. Herramienta offline y evidencia F7 no requieren despliegue. 800backend Linux/46frontend/build, 33HTTP y84derivados tras reinicio correctos; 11tablas productivas intactas. No push. Evaluación v1 consumida: futuras mejoras requieren protocolo y evaluación nueva; revisión experta/S/E/B/proveedores siguen pendientes. Las propuestas anteriores se conservan como historial.
