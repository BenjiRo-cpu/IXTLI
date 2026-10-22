# Semanas 7 y 8 — plan de desarrollo por fases

Preparación y ejecución efectiva: 21/10/2026, America/Mexico_City. Fases 0–7 completadas técnicamente; usuario autorizó cada incremento y aprobó comprensión de la interfaz guiada. S7 y S8 cerradas técnicamente dentro del alcance sintético.

## Fuentes, calendario y alcance

La autoridad de alcance sigue en [especificación S2](SEMANA_02_especificacion_v0.1.md) y el anteproyecto v1.0 local, excluido de Git. Se contrastaron las tarjetas técnicas de [Semana 7](https://app.notion.com/p/3d54b4023e9181efa80ed8f5e984b9c8) y [Semana 8](https://app.notion.com/p/3d54b4023e918170b4cbfe8a0643ec9f), y la [semana calendario 8](https://app.notion.com/p/3f84b4023e9181989566e66ebd64581f).

La semana calendario 8 corresponde al 19–23 de octubre. Los periodos técnicos originales son S7: 20–29 de octubre y S8: 30 de octubre–5 de noviembre. Se mantienen; la preparación del 21 de octubre no acredita ejecución futura. Riesgo/confianza corresponde a S9 (6–13 de noviembre), fuera de este incremento.

El plan completo cubrirá capacidades 5/6, orquestación acotada e inferencia simulada con conector preparado. No requiere llamadas reales a AWS ni gasto para cerrar S8. Fase 0 preparó recuperación; Fase 1 incorporó contratos/permisos; Fases 2/3 implementaron adaptadores y normalización offline de identidades/repositorios. Fase 4 conecta las seis capacidades por API/worker/UI con catálogo v5 y lenguaje sencillo. Fase 5 añade orquestación determinista por API y migración SQLite v5, preservando históricos y sin nuevas dependencias.

## Invariantes de arquitectura

- Reutilizar FastAPI, SQLite, worker, autorizaciones y trabajos existentes. No añadir Redis/Celery, servicios ni multiusuario.
- Denegación por defecto: activo, modo y operación explícitos. Un dominio no concede permiso sobre identidad, repositorio, subdominio o IP.
- Consentimiento y políticas deterministas. La inferencia propone; un control externo valida cada paso antes de ejecutarlo.
- Solo fixtures propios sintéticos; ninguna consulta directa a activos o proveedores reales. Worker conserva `network_mode: none`.
- Normalizar/redactar antes de evidencia, almacenamiento, logs o inferencia. No conservar secretos reutilizables, respuestas crudas reales ni fragmentos de credenciales.
- Mantener compatibilidad de registros antiguos y distinguir evidencia ausente de resultado negativo. HMAC y versiones siguen autenticando la proyección normalizada.
- Conservar lenguaje cotidiano en la vista principal; datos técnicos en su vista independiente.

## Secuencia y criterios de salida

### Fase 0 — línea base y recuperación

1. Inspeccionar Git, cronograma, catálogo, runtime y fuentes.
2. Verificar suite backend en Windows/Linux y presentación/UI/compilación frontend.
3. Crear copia consistente mediante SQLite Online Backup API, verificar integridad y claves foráneas y copiarla fuera del volumen a `runtime/backups/`, ignorado por Git.
4. Documentar alcance, dependencias, matriz de aceptación y recuperación; actualizar el registro técnico en Notion y el grafo local.
5. Guardar commit local documental. Detenerse antes de Fase 1.

Salida: [línea base verificada](../evidence/S7_S8_fase_0_2026-10-21.md), [recuperación](../operations/S7_S8_recuperacion.md) y plan revisables. No publicar en GitHub.

### Fase 1 — contratos y permisos de capacidades 5/6

1. Definir operaciones `identity_exposure` y `repository_signals`, con resultados tipados/discriminados y lectura compatible de resultados anteriores.
2. Registrar el activo exacto `identity:synthetic/persona-01`; reutilizar `repo:synthetic/demo`. No derivar autorizaciones desde dominios.
3. Versionar catálogo y huella de autorización para rechazar aprobaciones antiguas cuando cambie el alcance.
4. Probar rechazo por activo/modo/operación incorrectos, datos extra, consentimiento ausente y compatibilidad histórica antes de implementar adaptadores.

Salida realizada: contratos y permisos verificados; ninguna consulta externa. Commit `2d4291f` (`feat: define synthetic identity and repository contracts`). [Acta de Fase 1](../evidence/S7_fase_1_2026-10-21.md): 184 pruebas backend correctas en Windows y Linux, y 17 frontend. Catálogo `synthetic-catalog-v4`: cuatro operaciones disponibles y dos preparadas/bloqueadas; SQLite sigue en v4.

### Fase 2 — exposición de identidades

1. Implementar adaptador determinista sobre metadatos de exposición sintéticos con procedencia, fecha y cobertura explícitas.
2. F13: señal sustentada → `FOUND`; F14: cobertura suficiente sin señal → `NO_SIGNAL`; F15: cobertura incompleta → `UNKNOWN`.
3. Excluir contraseñas, datos crudos y afirmaciones de compromiso actual no demostradas.
4. Verificar agregación, cobertura, entradas inválidas y evidencia HMAC sin datos sensibles.

Salida realizada: F13–F15 y rechazos verificados, commit `060281d` (`feat: implement synthetic identity exposure adapter`). Suite final: 230 casos backend correctos en Windows y Linux y 17 frontend. [Acta Fase 2](../evidence/S7_fase_2_2026-10-21.md).

El [plan detallado de Fase 2](S7_fase_2_identidades.md) conserva sus criterios y enlaza la evidencia ejecutada. La operación sigue bloqueada en API/worker hasta Fase 4.

### Fase 3 — señales en repositorios

1. Implementar adaptador para repositorio sintético exacto con contenido efímero y proyección normalizada permitida.
2. F16: secreto sintético detectado y redactado; F17: patrón inocuo que no acredita exposición; F18: contexto insuficiente → `UNKNOWN`.
3. Redactar antes de logs, evidencia e inferencia. Deduplicar mediante HMAC; no publicar hashes crudos de secretos ni fragmentos reutilizables.
4. Probar límites, contenido adversarial, falsos positivos, procedencia y ausencia del material original en salidas persistidas.

Salida realizada: F16–F18 directos de detector/adaptador/normalizador y pruebas de no filtración; commit `bc140b4` (`feat: implement redacted repository signal adapter`). Suite final: 283 casos backend correctos por entorno Windows/Linux y 17 frontend. [Acta de Fase 3](../evidence/S7_fase_3_2026-10-21.md).

El [plan detallado de Fase 3](S7_fase_3_repositorios.md) conserva criterios y enlaza la evidencia. Detección limitada a ejemplos propios sintéticos; no es un escáner general ni una integración real de GitHub.

### Fase 4 — integración y cierre técnico S7

1. Integrar seis capacidades en el flujo existente; nombres principales «Exposición de identidades» y «Señales en repositorios».
2. Mantener resumen comprensible, demostración visible y detalle técnico redactado. Cambiar alcance sigue invalidando aprobación.
3. Verificar F01–F18, autorizaciones, cancelación, persistencia y compatibilidad; reconstruir Docker sin borrar datos.
4. Inspeccionar ambos temas, móvil, teclado, zoom y estados vacíos/errores. Documentar evidencia real, reporte S7 y grafo.

Salida: seis capacidades sintéticas integradas, pruebas y ronda visual. Commits sugeridos: `feat: expose six synthetic review capabilities`, `test: verify and document S7 acceptance`.

Salida verificada: [acta Fase 4](../evidence/S7_fase_4_2026-10-21.md), 307 casos backend en Windows y los mismos en Linux, 22 frontend y F01–F18 por Docker/API/worker. La [especificación de Fase 4](S7_fase_4_integracion.md) conserva los criterios ejecutados. Commits de implementación: `0ff28bd` y `9f47a54`; cierre/correcciones en el commit `test: verify and document S7 acceptance`. Lenguaje aprobado por el usuario.

### Fase 5 — orquestador acotado y persistente

1. Añadir operación `guided_review` sobre las API de trabajos existentes. Separar capacidades de workflows en salud/catálogo.
2. Limitar cada ejecución a un recurso autorizado y operaciones compatibles; no expandir alcance por sugerencia del modelo.
3. Modelar estados observar → planear → validar → ejecutar → evaluar → finalizar. El validador determinista queda fuera del proveedor de inferencia.
4. Diseñar migración SQLite v5 para ejecuciones/pasos, incluyendo idempotencia, heartbeat, reclamación exclusiva y fencing. Verificar recuperación ante caída antes de integrarla.
5. Límites iniciales del MVP: 12 pasos, 6 llamadas a herramientas, 4 al proveedor, 60 segundos, 8192 tokens y USD 0.05 a tarifa **simulada**. Reservar presupuesto antes de llamar; fallar de forma cerrada ante coste o límites desconocidos.
6. Probar cancelación, reintentos, worker duplicado, agotamiento de cada límite y prevención de pasos tras estado terminal.

Salida verificada: [acta Fase 5](../evidence/S8_fase_5_2026-10-21.md), 380 casos backend por entorno, 22 frontend y 15 workflows en Docker aislado. Commits `634fafd` (contrato/migración) y `f343d28` (motor/API/worker). No hay inferencia operativa; proveedor/tokens/coste consumidos en cero. La [especificación de Fase 5](S8_fase_5_orquestador.md) enlaza los criterios ejecutados.

### Fase 6 — proveedor simulado y conector Bedrock preparado

1. Definir interfaz de inferencia y proveedor guionado dependiente del contexto normalizado, con fixtures adversariales.
2. Preparar cliente Bedrock Converse inyectable y pruebas con stubs; verificar SDK/modelos/región contra documentación oficial al implementar. No fijar un modelo real por suposición.
3. Definir timeouts y desactivar reintentos automáticos del SDK para respetar reservas/límites del orquestador.
4. Probar mensajes, respuestas inválidas, errores y consumo simulado. No usar credenciales ni llamadas AWS reales.
5. Mantener worker sin red. Activación real requerirá una decisión posterior sobre egreso, región, modelo, privacidad y presupuesto.

Salida verificada: [acta Fase 6](../evidence/S8_fase_6_2026-10-21.md), proveedor contextual integrado en workflow v2 y SQLite v6, contrato Converse probado con stubs. 469 backend por entorno, 22 frontend y 15 workflows/18 individuales en Docker aislado. Commits `0746399` y `b7add18`; sin integración AWS real acreditada.

### Fase 7 — integración y cierre técnico S8

1. Presentar selección sencilla de revisión individual/guiada; cambiar flujo invalida el consentimiento correspondiente.
2. Mostrar progreso, cancelación y explicación respaldada por referencias. Pasos, límites y presupuestos quedan en Vista técnica.
3. Probar autorizaciones negativas, entradas adversariales, caída/recuperación, límites, polling y compatibilidad histórica.
4. Verificar suites, compilación, Docker y ronda visual conjunta; corregir hallazgos y confirmar en segunda ronda.
5. Actualizar reporte técnico S8, documentación, grafo y puntos de recuperación. No publicar sin instrucción.

Salida verificada: [acta Fase 7](../evidence/S8_fase_7_2026-10-21.md), revisión guiada sintética integrada en UI, 469 mismos casos backend por entorno, 34 frontend, 15 workflows y 18 individuales Docker, presentación real e históricos preservados. Comprensión aprobada. Commits `cb80c0b`, `b45696e` y cierre documental (consultar git log).

## Matriz de trazabilidad y aceptación

| Requisito | Fase | Evidencia de salida | Estado al cerrar Fase 7 |
| --- | --- | --- | --- |
| Línea base y recuperación | 0 | Suites existentes, integridad/hash del backup, guía y commit | Verificado; ver acta de Fase 0 |
| Alcance exacto de identidad/repositorio | 1 | Rechazos de permiso, catálogo versionado, compatibilidad | Verificado; commit 2d4291f y acta Fase 1 |
| Capacidad 5 | 2 | F13–F15, cobertura/procedencia, no datos crudos | Integrado; F13–F15 API/worker/presentación verificados |
| Capacidad 6 | 3 | F16–F18, redacción previa, no filtración | Integrado; F16–F18 API/worker/presentación verificados |
| S7 integrada | 4 | F01–F18 API/worker, UI seis capacidades, Docker y capturas | Verificada; ver acta de Fase 4 y límites de inspección |
| Política externa y presupuestos | 5 | Denegación de pasos ilegales y reservas antes de llamadas | Verificado con límites simulados, sin proveedor |
| Persistencia/reclamación | 5 | Migración v5, fencing, cancelación e idempotencia tras caída | Verificado; ver acta Fase 5 |
| Inferencia simulada/conector | 6 | Proveedor contextual, fixtures adversariales, stubs Converse y SQLite v6 | Verificado; acta Fase 6, sin AWS real |
| S8 integrada | 7 | Flujo guiado, referencias, límites, regresión y ronda visual | Verificado; acta Fase 7 y comprensión aprobada |

## Cierre del alcance S7/S8

[Integración de Fase 7](S8_fase_7_integracion.md) autorizada, implementada, desplegada y verificada. Nueve tablas anteriores intactas, SQLite v6 sin nueva migración, worker sin red y ningún proveedor AWS real. Fechas originales del cronograma conservadas; ejecución efectiva y evidencias en las actas. No se inicia S9 ni se habilita ingesta real por este cierre.
