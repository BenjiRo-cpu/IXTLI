# S9 — confianza y prioridad técnica experimental

Preparado el 22/10/2026, America/Mexico_City. Fases 0–5 autorizadas y verificadas en el alcance conservador/experimental descrito; Fase 6 autorizada, implementada y validada en ensayo, con lenguaje aprobado; despliegue en 8080 pendiente de autorización explícita exigida por revisión automática; Fase 7 no autorizada. Periodo técnico original: 6–13 de noviembre; no acredita ejecución futura ni horas. Base funcional: `89afaea8693d835112e74f56ed40bd3a6cbd27af`.

## Alcance y autoridad

Fuentes: [especificación S2](SEMANA_02_especificacion_v0.1.md), CT.3/C.6 del anteproyecto local excluido de Git y [cierre S8](../evidence/S8_fase_7_2026-10-21.md). Tarjeta [S9 técnica](https://app.notion.com/p/3d54b4023e918124b31bc7bc4646f3f3). El usuario eligió demostración validada con datos sintéticos, criticidad empresarial desconocida y aprobación de cada fase.

S9 separará confianza de la afirmación observada (`C`), severidad potencial (`S`), exposición observada (`E`), criticidad empresarial (`B`) y prioridad técnica. No inferirá situación actual ni probabilidad de incidente. `B` seguirá desconocida; sin formulario ni prioridad de negocio. AWS, ingesta externa, modelos reales y publicación de reportes quedan fuera. No hay métricas S9 ni revisión experta ejecutadas.

```mermaid
flowchart LR
    A["Evidencia normalizada y verificada"] --> B["Hallazgos atómicos y referencias"]
    B --> C["Elegibilidad y dependencia de fuentes"]
    C --> D["Confianza experimental"]
    B --> E["Severidad y exposición justificadas"]
    D --> F["Prioridad técnica experimental o abstención"]
    E --> F
    F --> G["Persistencia, vigencia y Vista técnica"]
    G --> H["Explicación sencilla y hasta tres recomendaciones"]
```

## Fases, salidas y commits previstos

### Fase 0 — preparación y recuperación

Verificar Git, app/worker, catálogo, SQLite v6, suites Windows/Linux y frontend/build. Preservar imagen y snapshot consistente con integridad/FK/hash. Auditar información disponible y límites. Preparar este plan, [Fase 1](S9_fase_1_contratos.md), [recuperación](../operations/S9_recuperacion.md) y [acta F0](../evidence/S9_fase_0_2026-10-22.md). Sin cambios de producto, migración ni evaluaciones creadas.

Commit: `docs: establish S9 baseline and recovery plan`.

### Fase 1 — contratos e interpretación

Implementar modelos estrictos de hallazgo y evaluación, estados de disponibilidad y tabla de interpretación por capacidad. Validar valores/fechas/referencias sintácticas/versiones; distinguir validación estructural de verificación de evidencia. `FOUND` no implica riesgo; desconocido no es cero. No calcular C/S/E/P ni integrar API, worker, DB o UI. [Criterios detallados](S9_fase_1_contratos.md).

Commit: `feat: define versioned finding and assessment contracts`.

Salida realizada: [acta F1](../evidence/S9_fase_1_2026-10-22.md), 18 códigos de interpretación y 107 pruebas nuevas; 576 casos backend por entorno y 34 frontend. Contratos no conectados a API/worker/UI; SQLite v6 sin cambios. [F2 preparada](S9_fase_2_corpus.md), pendiente de aprobación.

### Fase 2 — corpus y protocolo independiente

Crear al menos 360 casos etiquetados, 180 desarrollo/90 calibración/90 evaluación, además de abstenciones/entradas inválidas/seguridad. Separar por familia/procedencia, no por variación de un mismo ejemplo. Etiquetas de afirmación observada, severidad potencial y exposición independientes de salidas del motor; F01–F18 siguen como regresión, no como corpus estadístico suficiente. Congelar particiones, etiquetas, fecha, hashes y protocolo antes de evaluar. El predictor no recibe etiquetas/IDs de escenario. Nunca describir etiquetas sintéticas como revisión experta.

Incluir seis capacidades, información no riesgosa, fechas antiguas, duplicados, dependencia, contradicciones y cobertura parcial. Si un estrato carece de soporte, deberá abstenerse; no ampliar el corpus final después de ver sus errores para acreditar el mismo gate. Un nuevo experimento requiere versión y nueva evaluación no usada para ajustar.

Commit: `test: add independent S9 calibration and evaluation corpus`.

Salida realizada: [acta F2](../evidence/S9_fase_2_2026-10-22.md), 360 casos más 16 supplemental, [protocolo congelado](S9_corpus_protocolo.md) y auditoría/reproducción con 58 pruebas nuevas. 634 mismos casos backend por entorno y 34 frontend. Dos estratos no estimables por ausencia de clase negativa; sin ajuste/métricas finales. [F3 preparada](S9_fase_3_confianza.md), pendiente de aprobación.

### Fase 3 — confianza experimental

Motor puro, fecha de referencia explícita y perfil inmutable. Agrupar fuentes dependientes antes de contar corroboraciones: IDs distintos o copias de exportación no demuestran independencia. Estimar por capacidad/corroboración con Laplace `(positivos + 1)/(casos + 2)`; mínimo diez ejemplos de desarrollo por estrato, sin extrapolación. Ajustar isotónicamente sobre calibración mediante PAVA offline/biblioteca estándar, no entrenamiento en producción. El protocolo F2 fijará representación de estratos, empates y soporte antes de consumir etiquetas finales. Falta de soporte/clases suficientes, contradicción o evidencia no utilizable produce abstención, no una cifra inventada.

El artefacto versionado guardará corpus/parámetros/métricas/huella. La probabilidad se refiere a la afirmación en el snapshot, no a que una organización esté comprometida ahora. Los datos actuales no garantizan corroboración independiente: ver limitaciones del acta F0.

Commit: `feat: implement reproducible experimental evidence confidence`.

Salida realizada: [acta F3](../evidence/S9_fase_3_2026-10-22.md), motor Fraction/Laplace/PAVA y [perfil experimental offline](../evidence/S9_confidence_profile_v1.json), sin activar en producto ni evaluar predicciones finales. Dos abstenciones preservadas, 660 mismos casos backend por entorno y 34 frontend. [F4 preparada](S9_fase_4_prioridad.md), pendiente de aprobación; faltas de soporte S/E no se rellenan.

### Fase 4 — severidad, exposición y prioridad

Rúbricas por tipo, basadas únicamente en campos permitidos y consecuencia potencial explícita. Sin evidencia suficiente para S/E, conservar `null` y no priorizar. Evaluar `P_técnica = C × S × E` como índice experimental con S/E normalizadas: una hipótesis preregistrada, no metodología aprobada por experto. No fijar pesos o bandas por intuición ni prometer que esta formulación superará los criterios.

Ordenar sólo candidatos calculables del recurso/evaluación; separar informativos e inciertos. Desempate estable por ID de hallazgo; hasta tres recomendaciones, sin rellenar. Analizar sensibilidad e inversiones de orden. Las bandas crítica/alta/media/baja permanecerán deshabilitadas hasta umbrales evaluados y revisión experta documentada.

Commit: `feat: add explainable experimental technical prioritization`.

Salida realizada: [acta F4](../evidence/S9_fase_4_2026-10-22.md), 18 requisitos de rúbrica y cero reglas numéricas habilitadas; composición conservadora sin P y trials explícitos de producto/orden/sensibilidad. 53 nuevas pruebas, 713 mismos casos backend por entorno y 34 frontend. No se acredita calibración S/E. [F5 preparada](S9_fase_5_integracion.md), pendiente de aprobación.

### Fase 5 — persistencia e integración

Migración v7 aditiva, transaccional y comprobada sobre copia de v6. Evaluación derivada por trabajo con referencias/huellas/versiones/fecha/vencimiento, sin duplicar crudos. Calcular después de verificar evidencia bajo consentimiento, lease/intento, cancelación y fencing existentes; el modelo no cambia cálculo ni política. Reintento no duplica evaluaciones. Si el cálculo no es posible, conservar evidencia y distinguir disponibilidad del estado de ejecución.

Proponer `GET /api/jobs/{id}/assessment`, de lectura, y anunciar versión experimental en health. No recalcular al consultar ni modificar históricos: evaluaciones anteriores no incluyen priorización. Perfil activo en huella de aprobación para nuevas revisiones; cambiarlo requiere consentimiento renovado. Purga coordinada de derivados al vencer referencias. Detalles de migración, esquema y compatibilidad deberán estar concretados en la propuesta de F5 antes de su aprobación.

Commits: `feat: persist versioned technical assessments` y `feat: integrate assessments with authorized review execution`.

Salida realizada: [acta F5](../evidence/S9_fase_5_2026-10-22.md), SQLite v7 aditiva, derivados sellados, consentimiento renovado PASSIVE y GET de lectura; 791 mismos casos backend por entorno (78 nuevos), 34 frontend y 33 revisiones HTTP aisladas. Desplegada en 8080 conservando nueve tablas históricas, sin números habilitados. [F6 preparada](S9_fase_6_presentacion.md), pendiente de aprobación.

### Fase 6 — presentación y comprensión

Resultados mostrará «Qué conviene revisar primero», aviso experimental, observación/motivo/qué falta y hasta tres elementos. Números, fórmulas y referencias en Vista técnica. Sin ranking válido: «No hay información suficiente para ordenar estas observaciones». No afirmar seguridad ante lista vacía. Mantener formulario, consentimiento, foco y descarte de respuestas obsoletas. Inspeccionar temas, móvil, teclado, reflujo y movimiento reducido; ronda conjunta, corrección en lote y confirmación.

Commit: `feat: present experimental review priorities in plain language`.

Salida verificada F6 en ensayo: [acta](../evidence/S9_fase_6_2026-10-22.md), 46 frontend, 791 backend Linux y 33 derivados/60 observaciones contrastados; lenguaje aprobado. Ronda visual completada y corregido cierre Radix con movimiento reducido; zoom/reflujo emulados documentados. Sin despliegue F6: requiere autorización explícita de 8080. [F7 preparada condicionalmente](S9_fase_7_evaluacion.md); no iniciarla hasta desplegar/cerrar F6 y recibir aprobación independiente.

### Fase 7 — evaluación congelada, despliegue y cierre

Ejecutar evaluación sin ajustar sobre sus etiquetas. Brier debe mejorar una constante calculada con prevalencia de desarrollo para habilitar C en demostración; acompañar cobertura/abstenciones y confiabilidad, no interpretar Brier aislado como calibración demostrada. Contrastar precisión ≥0.90, exhaustividad ≥0.80 y F1 ≥0.85 donde existan etiquetas aplicables; informar casos no puntuables/indefinidos y fallos. Sin aprobar gates, mantener capacidad experimental no validada, sin cifras aparentando validación.

Ejecutar regresión, compilación, aceptación API/worker, migración/retención/reinicio/permisos/fugas y comparación de tablas históricas. Desplegar sin borrar datos después de superar gates técnicos; preservar imagen y snapshot anterior. Documentar resultados reales, límites y revisión experta pendiente en Notion/docs/grafo; limpiar contenedores temporales sin eliminar volúmenes por defecto.

Commit: `test: verify and document S9 experimental assessments`.

## Matriz de aceptación

| Requisito | Fase | Evidencia exigida |
| --- | --- | --- |
| Recuperación y base verificadas | 0 | Suites, salud, snapshot/hash/integridad/FK, Git |
| Hallazgo no equivale automáticamente a riesgo | 1 | Contratos y casos de las seis capacidades |
| Sin filtración de etiquetas entre particiones | 2 | Manifest, hashes y auditoría de familias/procedencia |
| Dependencia y soporte estadístico explícitos | 3 | Duplicados no elevan confianza; estratos insuficientes se abstienen |
| Prioridad justificada y reproducible | 4 | Rúbricas, trazas, sensibilidad y empates estables |
| Evidencia/consentimiento/versiones preservados | 5 | Negativas, migración atómica, recuperación y retención |
| Explicación entendible sin certeza falsa | 6 | Pruebas de presentación, inspección y aprobación real |
| Demostración separada de validación real | 7 | Métricas congeladas, gates, limitaciones y despliegue |

Cada fase requiere aprobación independiente. No hacer push automático. El cierre distinguirá implementación, evaluación sintética y validación experta; B desconocida y bandas bloqueadas no deben ocultarse como cumplimiento total del anteproyecto. El benchmark de dos modelos y datos reales pertenece a incrementos posteriores, no se acredita con este corpus.

Referencias metodológicas de la planificación: [calibración](https://scikit-learn.org/1.1/modules/calibration.html) y [CVSS/severidad](https://www.first.org/cvss/v4.0/specification-document). No se adopta CVSS para puntuar universalmente las seis capacidades.


Actualización de entrega 22/10/2026: F6 desplegada y verificada en 8080 con autorización explícita; app/worker saludables, HTTP 200 y datos históricos conservados. El bloqueo de despliegue anterior está resuelto. F7 permanece preparada y requiere aprobación independiente; no se ha iniciado. Véase el cierre del acta F6.


## Cierre efectivo F7 — 22/10/2026

F7 autorizada y ejecutada: [acta](../evidence/S9_fase_7_2026-10-22.md). Evaluación final congelada: 76/90 cubiertos, 14 abstenciones; Brier modelo 0.146431 frente a baseline 0.144178 (no mejora), precisión 82.89% (no alcanza90%), exhaustividad100%, F1 90.65%. Gates estadísticos no superados; no se ajustó el método. S9 cierra como incremento conservador con pendientes explícitos, sin validar riesgo numérico. Producto F6 en8080 conservado; confianza/rúbricas/final_validated=false. Herramienta offline y evidencia F7 no requieren despliegue. 800backend Linux/46frontend/build, 33HTTP y84derivados tras reinicio correctos; 11tablas productivas intactas. No push. Evaluación v1 consumida: futuras mejoras requieren protocolo y evaluación nueva; revisión experta/S/E/B/proveedores siguen pendientes. Las propuestas anteriores se conservan como historial.
