# S9 Fase 2 — corpus y protocolo experimental

Propuesta preparada el 22/10/2026 tras contratos de F1, autorizada mediante «Arranca fase 2» e implementada ese día. **Verificada; Fase 3 pendiente de aprobación.** [Plan S9](S9_plan_desarrollo.md), [interpretación](S9_interpretacion.md) y [acta F1](../evidence/S9_fase_1_2026-10-22.md). Los criterios originales se conservan abajo; resultados en [acta F2](../evidence/S9_fase_2_2026-10-22.md).

## Entrega propuesta

Crear fixtures propios versionados y un auditor offline con biblioteca estándar. Separar tres elementos: input normalizado seguro del motor futuro, oráculo esperado y manifest de partición/procedencia. El input no contiene etiquetas, IDs de escenario, nombres que delaten el resultado, verdad empresarial ni respuestas esperadas. Identificadores privados del corpus sólo existen en manifest/oráculo.

Mínimo 360 casos etiquetados: seis capacidades × (30 desarrollo + 15 calibración + 15 evaluación). Cada caso pertenece a una familia de escenario y un grupo de procedencia; variaciones de una familia permanecen en una partición. Evitar contar copias de un caso como familias independientes. Añadir pruebas adversariales, abstenciones y entradas inválidas separadas de los casos puntuables. F01–F18 permanecen regresión funcional, no equivalen al corpus estadístico.

Etiquetar validez de la afirmación observada, no compromiso actual. Conservar por separado elegibilidad/soporte de severidad/exposición y evidencia necesaria; sin inventar números para información que el contrato no contiene. Rúbricas numéricas finales siguen en F4. Las etiquetas son sintéticas diseñadas, no opiniones expertas ni salidas del motor. El oráculo usa la definición del escenario y proyección esperada, no llama al predictor para producir la verdad de referencia.

## Orden de trabajo y congelación

1. Definir familias, procedencia y afirmaciones según el catálogo; documentar independencia simulada explícita. IDs de registro distintos no bastan para demostrar independencia. Agrupar duplicados y derivados de la misma fuente.
2. Diseñar positivos/negativos con verdad explícita, conflictos y evidencia faltante en las seis capacidades; descubrimiento/CT pueden evaluar C de afirmaciones informativas sin habilitar prioridad.
3. Separar familias mediante manifest fijo y determinista; revisar equilibrio, clases, unicidad y soporte por estrato antes de congelar. Si un estrato no alcanza diez familias de desarrollo o carece de soporte, marcarlo no estimable, no fabricar ejemplos para garantizar éxito.
4. Preregistrar el estimador Laplace por capacidad/corroboración (una o al menos dos fuentes independientes conocidas), tratamiento de dependencia, abstenciones, PAVA y desempates. No usar el conteo bruto de registros. Cada familia tendrá peso total uno para ajustes/métricas si incluye variantes.
5. Congelar hashes de input/oráculo/manifest y configuración de experimento antes de correr evaluación; versión del corpus y registro de fecha de referencia UTC. Evitar mezclar particiones al extraer artefactos para F3.
6. Definir auditoría de contaminación de datos, campos prohibidos y proyecciones seguras. Escribir pruebas del auditor, serialización y reproducibilidad; no ajustar confianza, generar ranking ni tocar DB/API/UI.

Protocolo de evaluación previsto: baseline constante con prevalencia de desarrollo, Brier/diagrama de confiabilidad/cobertura/abstenciones y métricas por capacidad/estrato donde sean definidas. No tratar abstención como acierto, probabilidad cero ni ausencia de riesgo. Ajustar sólo con desarrollo/calibración; las etiquetas finales no eligen parámetros. Si se usan para investigar errores, el experimento se identifica como exploratorio y una nueva validación exige evaluación no usada para ajustar. Gates finales se ejecutarán en F7, no se acredita que F2 los supere.

## Criterios de salida

- Manifest reproducible con las tres particiones y conteos exigidos, familias/procedencias sin intersección y hashes válidos.
- Auditor rechaza fuga de etiquetas, duplicados repartidos, fechas/recursos inválidos y campos sensibles; corpus incluye cobertura de las seis capacidades.
- Datos normalizados no añaden campos falsamente atribuidos a los exports actuales. Metadatos de independencia del ensayo quedan identificados como supuestos sintéticos del experimento.
- Sin corpus real, contraseñas, credenciales ni copias de bases; no se invocan AWS/proveedores o modelos.
- Pruebas backend/frontend y documentación; commit `test: add independent S9 calibration and evaluation corpus`; grafo y Notion actualizados.
- F3 preparada para su aprobación, sin entrenamiento/calibración automática como parte de F2.

Salida realizada: 360 casos/360 familias y 16 supplemental, particiones 180/90/90, hashes/reproducción y 58 pruebas nuevas. Suite final: 634 mismos casos backend Windows/Linux y 34 frontend. [Protocolo congelado](S9_corpus_protocolo.md), [aceptación](../evidence/S9_fase_2_aceptacion.json) y [propuesta F3](S9_fase_3_confianza.md). Dos estratos sin clase negativa deberán abstenerse; no se forzó su soporte. No se ajustaron probabilidades ni se calcularon métricas finales.
