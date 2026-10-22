# S9 Fase 7 — evaluación congelada y cierre experimental

Propuesta preparada tras la implementación F6. **No autorizada ni iniciada.** Requiere primero autorizar y ejecutar el despliegue pendiente de [F6](S9_fase_6_presentacion.md). [Plan S9](S9_plan_desarrollo.md), [acta F6](../evidence/S9_fase_6_2026-10-22.md), [protocolo congelado](S9_corpus_protocolo.md).

## Pasos y evidencia de salida

1. Cerrar el despliegue F6: su ronda visual y comprensión ya están verificadas; no repetirlas salvo cambios/hallazgos nuevos. Obtener la autorización explícita de 8080 exigida por revisión automática, revisar snapshot/trabajos en curso, desplegar imagen verificada conservando volumen y comparar datos/salud. No sembrar 8080.
2. Verificar freeze/digests/particiones, perfil F3 y método F4 sin reajustar. Preservar copias de recuperación y separar el evaluador offline del producto. No modificar el corpus congelado para mejorar el resultado.
3. Escribir herramienta reproducible que entregue exclusivamente los inputs de evaluación al predictor, sin etiquetas/IDs de familia/partición. El evaluador los vinculará después con el oráculo/manifest; ningún dato del oráculo entra al predictor. Los 90 casos finales sólo se consumen en esta fase autorizada, no durante F6.
4. Registrar antes de leer etiquetas cualquier detalle clasificatorio faltante mediante adenda versionada/hash, sin reescribir el protocolo F2. Propuesta explícita para métricas binarias: C>=0.5 estima la afirmación observada como válida; abstenciones no se imputan a cero ni como acierto. Este umbral es criterio del ensayo, no banda de riesgo ni probabilidad de incidente. Informar también cobertura total y por capacidad/estrato y casos excluidos/indefinidos.
5. Calcular Brier de predicciones elegibles y constante de prevalencia de desarrollo sobre exactamente el mismo subconjunto puntuable; informar numerador/denominador y cobertura. Diagrama de confiabilidad con diez intervalos fijos y extremos según F2, sin ocultar bins vacíos. Precisión>=0.90, exhaustividad>=0.80 y F1>=0.85 sólo donde las etiquetas y soporte hagan aplicable la comparación; declarar gate fallido cuando ocurra, no cambiar método/umbral después de verlo.
6. Rúbricas S/E siguen sin reglas habilitadas. No acreditar métricas de ranking sobre vectores aritméticos como riesgo validado; no inventar etiquetas S/E o revisión experta. Separar gates de confianza sintética, ausencia de rúbricas y compatibilidad real de las proyecciones de evidencia.
7. Aunque un gate estadístico pase, no activar C operacional mientras los exports actuales no demuestren la proyección/procedencia compatible. Mantener C/S/E/P ausentes y final_validated=false en el producto conservador cuando falte ese requisito. Una futura activación requiere descriptor/versiones/huella de consentimiento nuevos y pruebas; nunca un toggle oculto ni recálculo de históricos.
8. Regresión backend/frontend/build, integración HTTP/worker, migración/retención/reinicio/permisos/fugas y comparación de históricos. Despliegue conservador sin borrar datos sólo después de gates técnicos y F6 visual cerrada. Clave no se expone; ensayo único ixtli-s9 y limpieza sin -v/prune.
9. Acta, métricas/figuras con denominadores, resultados adversos, limitaciones, recuperación, Notion y grafo; commit local `test: verify and document S9 experimental assessments`, sin push. Distinguir implementación, evaluación sintética y validación experta pendiente. No modificar horas/periodo administrativo ni declarar cumplimiento total del anteproyecto por este ensayo.

## Puerta de salida

F6 visual cerrada, cálculos reproducibles sin contaminación del conjunto final, gates informados honestamente, datos conservados y límites visibles. Fallar un gate no autoriza ajustar contra la misma evaluación; proponer versión/experimento separado si hace falta. S/E/B, datos externos/proveedores reales y revisión experta permanecen explícitos como pendientes cuando correspondan.


Actualización de entrega 22/10/2026: F6 desplegada y verificada en 8080 con autorización explícita; app/worker saludables, HTTP 200 y datos históricos conservados. El bloqueo de despliegue anterior está resuelto. F7 permanece preparada y requiere aprobación independiente; no se ha iniciado. Véase el cierre del acta F6.


## Cierre efectivo F7 — 22/10/2026

F7 autorizada y ejecutada: [acta](../evidence/S9_fase_7_2026-10-22.md). Evaluación final congelada: 76/90 cubiertos, 14 abstenciones; Brier modelo 0.146431 frente a baseline 0.144178 (no mejora), precisión 82.89% (no alcanza90%), exhaustividad100%, F1 90.65%. Gates estadísticos no superados; no se ajustó el método. S9 cierra como incremento conservador con pendientes explícitos, sin validar riesgo numérico. Producto F6 en8080 conservado; confianza/rúbricas/final_validated=false. Herramienta offline y evidencia F7 no requieren despliegue. 800backend Linux/46frontend/build, 33HTTP y84derivados tras reinicio correctos; 11tablas productivas intactas. No push. Evaluación v1 consumida: futuras mejoras requieren protocolo y evaluación nueva; revisión experta/S/E/B/proveedores siguen pendientes. Las propuestas anteriores se conservan como historial.
