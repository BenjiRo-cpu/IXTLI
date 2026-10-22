# S9 Fase 3 — motor de confianza experimental

Propuesta preparada el 22/10/2026 tras [F2](../evidence/S9_fase_2_2026-10-22.md). **Pendiente de aprobación; ningún ajuste/PAVA ejecutado.** Aplicar el [protocolo congelado](S9_corpus_protocolo.md), sin cambiar sus etiquetas/semilla/particiones por resultados.

## Incremento y autoridad

Implementar motor puro de confianza y herramienta offline de ajuste, sin API/worker/UI/migración ni dependencias nuevas. El predictor recibe sólo una entrada experimental cerrada y un perfil versionado; no recibe oráculo, IDs de caso/familia/partición, texto libre o argumentos de autoridad. Los grupos de independencia siguen siendo supuestos sintéticos; no inventarlos a partir de registros de producción. Conserve scope synthetic-only y current_posture UNKNOWN.

La herramienta verifica la congelación F2 y construye vistas separadas de desarrollo y calibración mediante manifest. Las filas de evaluación no son argumentos de fit ni calibración. El auditor puede comprobar su estructura/hash, no se ejecutan predicciones sobre evaluación en F3.

## Algoritmo y perfil

1. Usar el inspector de elegibilidad: expirado, parcial/no disponible, informe desconocido o contrario a la afirmación => abstención con motivo. Agrupar copias por dependence_group; no usar número bruto de informes.
2. Obtener estrato capacidad × single/corroborated. Ajustar Laplace con desarrollo; exigir diez familias y ambas clases. Los estratos corroborated de identidad/servicios están expresamente no estimables en v1: abstenerse, sin fallback a otra capacidad o estrato. Estratos ausentes también se abstienen.
3. Representar conteos/pesos, probabilidades Laplace y operaciones PAVA mediante Fraction de biblioteca estándar. V1 tiene pesos uno; aceptar variantes sólo si una futura versión de protocolo define pesos auditados. Agrupar entradas iguales, ordenar por fracción exacta y fusionar bloques con media descendente.
4. Ajustar un mapa global isotónico con calibración elegible de estratos soportados; falta de filas o de ambas clases => no generar perfil utilizable. Interpolar exactamente entre los puntos agrupados y limitar extremos según protocolo, convirtiendo a float finito sólo al construir el componente público.
5. Guardar artefacto experimental reservado s9-experimental-v1 con versión de esquema/método, freeze_sha256, huellas de particiones/perfil, conteos de soporte, estratos abstencionistas y nudos racionales serializados como numerador/denominador enteros. Ninguna etiqueta individual, datos crudos, secreto o alegación de validación final.
6. Cargar perfiles estrictamente: versiones/tipos/cotas, denominadores positivos, orden/monotonía, hashes y corpus compatibles. Perfil inválido o ausente => sin C; no continuar con parámetros arbitrarios. El perfil es resultado de ajuste sintético, no validación externa ni gate F7 superado.

La función pública retorna confianza opcional y motivo cerrado, sin S/E/P. No modifica Components ni el catálogo de F1 para incluir autoridad del proveedor. El artefacto se conserva como evidencia offline; su activación productiva es futura y queda sujeta a F5/F7, no forma parte de F3.

## Pruebas y salida

- Casos manuales pequeños con resultados racionales conocidos, mínimos de familias/clases y ausencia de estratos; cero distinto de null.
- PAVA: empates, fusiones encadenadas, secuencia monótona, interpolación/extremos, clases ausentes y perfiles malformados. No ajustar comportamiento según el conjunto final.
- Duplicados dependientes no aumentan corroboración; conflictos/fechas/cobertura fuera de contrato no producen C.
- Doble ejecución genera perfil idéntico. En copias de prueba, cambiar sólo etiquetas de evaluación y actualizar sus hashes no modifica el perfil ajustado; particiones equivocadas se rechazan.
- Baseline de desarrollo registrada, sin Brier ni ranking finales. Cobertura teórica/soporte se distingue de rendimiento observado y calibración real.
- Regresión backend/frontend/build, integridad de datos/imagen productiva, documentación/Notion/grafo y commit `feat: implement reproducible experimental evidence confidence`.
- F4 preparada para aprobación; sin severidad, exposición, multiplicación C×S×E ni nueva pantalla.
