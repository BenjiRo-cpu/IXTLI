# S9 F7 — adenda previa a la evaluación v1

Registrada el 22/10/2026 después de autorizar F7 y antes de calcular predicciones o métricas finales. No sustituye ni modifica el protocolo F2 o el perfil F3. Freeze: 39c7b3245b5995d783c77b9dcea40b0e3df65c4055618d594cbebc264af2e7a1. Perfil: 72aabc3576404105107093c22a6f69e2af27f65f9eac1ec44c89c8f2cfe86e78.

- Clasificación positiva si C >= 0.5, exclusivamente para validez de afirmación observada sintética. Sin optimizar umbral, perfil, corpus o partición tras ver resultados.
- Los 90 casos finales se seleccionan por manifest. El predictor recibe únicamente el input cerrado y perfil congelado; sin oráculo, ID/familia/partición. Se calculan todas las predicciones antes de cargar el oráculo en el evaluador. Auditoría previa inspecciona estructura/etiquetas para integridad, no ajuste: estudio no ciego.
- Abstenciones fuera de denominadores de Brier y matriz binaria; se reportan número, motivo, cobertura, etiquetas excluidas y distribución por capacidad/estrato. No se imputan como cero/acierto. Cada familia pesa uno.
- Baseline constante 79/90 de desarrollo, sobre exactamente las mismas filas cubiertas que el modelo. Brier = suma (p-y)^2 / n, sin escala adicional; gate estricto modelo < baseline. Sin filas elegibles: indefinido, no aprobado.
- Matriz TP/FP/TN/FN, precisión TP/(TP+FP), exhaustividad TP/(TP+FN), F1=2TP/(2TP+FP+FN). Denominador cero => null, nunca cero artificial. Gates >=0.90, >=0.80, >=0.85; comparación aplicable sólo con ambas clases cubiertas y denominadores definidos. Reportar global, seis capacidades y doce estratos, incluso vacíos. Soporte pequeño se declara y no implica validación externa.
- Diez bins [i/10,(i+1)/10), último incluye 1. Media de predicción y fracción positiva por bin; bins vacíos null/n=0. Brier no demuestra calibración por sí solo.
- No calcular ranking validado, S/E/P/B ni bandas: faltan rúbricas/etiquetas numéricas/revisión experta. C operacional permanece deshabilitada aunque gates sintéticos pasen; exports actuales no acreditan proyección/procedencia compatible. Ningún recálculo histórico.
- Herramienta offline reproducible, sin red/DB/clave/runtime. Resultados agregados, hashes, figura y limitaciones versionados. Reproducir no es una evaluación independiente nueva. Errores finales no se usan para reajustar v1.

Referencia metodológica primaria: https://scikit-learn.org/1.8/modules/calibration.html ; se implementa con biblioteca estándar, sin añadir dependencia sklearn.