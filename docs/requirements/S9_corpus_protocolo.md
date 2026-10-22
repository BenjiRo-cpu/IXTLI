# S9 — protocolo de corpus v1, congelado en Fase 2

Preparado y auditado el 22/10/2026. [Plan S9](S9_plan_desarrollo.md), [acta F2](../evidence/S9_fase_2_2026-10-22.md). Sin ajuste de probabilidades, PAVA, selección de modelos ni evaluación de predicciones. No acredita revisión experta.

## Datos separados y unidad de estudio

`tests/fixtures/s9/v1` contiene `inputs.json`, `oracle.json`, `manifest.json`, `protocol.json`, `supplemental.json` y `freeze.json`. Este último registra los SHA-256 de los cinco archivos anteriores; su propia huella es `39c7b3245b5995d783c77b9dcea40b0e3df65c4055618d594cbebc264af2e7a1`. Git es el ancla externa de esta congelación: los hashes detectan cambios frente a una copia confiable, no autentican un freeze reescrito.

- Inputs: sólo proyección experimental cerrada `s9-confidence-input-v1`: recurso/capacidad/afirmación observada, fechas, cobertura e informes tipados de fuentes sintéticas. Sin etiqueta de validez, ID de caso, familia, partición, valor empresarial, probabilidad o texto libre. Nombres/IDs de fuente opacos y orden mezclado determinísticamente, sin codificar la partición en la posición.
- Oráculo: validez de la afirmación en el mundo sintético y estado del mundo que la sustenta; soporte de S/E por separado. La etiqueta no procede de un predictor. S/E no tienen valores numéricos: NOT_APPLICABLE para asociación/CT y NOT_ESTABLISHED para las otras capacidades.
- Manifest: índice de entrada, ID opaco de caso/familia, partición, digest y procedencia. No se entrega al predictor como entrada.
- Protocol: procedimiento fijado y supuestos; no parámetros aprendidos. Supplemental: casos ajenos al corpus puntuable, con expectativas explícitas de elegibilidad o rechazo.

Las seis capacidades representan seis afirmaciones observadas ya permitidas por el catálogo F1, usando sus códigos positivos para todos los casos: el código describe lo reportado, no la verdad. No se intenta clasificar seguridad actual. F01–F18 siguen probando la semántica funcional; este corpus genérico estudia la validez experimental de afirmaciones reportadas, no sustituye pruebas end-to-end de los seis adaptadores.

## Construcción y particiones

360 casos, 360 familias distintas, un caso y peso uno por familia. Por capacidad: 30 desarrollo, 15 calibración y 15 evaluación; totales 180/90/90. Las familias y las procedencias se mantienen separadas; v1 rechaza reutilizarlas entre casos, incluso dentro de la misma partición. Una futura versión con variantes necesita agrupación/pesos auditados, no contar copias como muestras nuevas.

El generador usa semilla fija versionada, Python 3.12 y un mundo binario equiprobable. Cada informe simulado coincide con ese mundo con probabilidad de diseño 3/4, con errores de grupos generados independientemente dado el mundo. Se conservan los escenarios cuyos informes apoyan la afirmación candidata; algunos son informes erróneos y la etiqueta sigue siendo el estado del mundo. Esa selección condicional y la calidad 3/4 son **supuestos de simulación**, no estimaciones de proveedores. El generador no invoca adaptadores, modelo de confianza o motor de prioridad para obtener etiquetas.

Cada conjunto de desarrollo tiene 15 familias con un grupo y 15 con dos. Calibración/evaluación tienen 8/7 por capacidad. Los grupos son metadatos declarados del experimento, no campos nuevos atribuidos a exports productivos ni prueba de independencia real. Los errores observacionales, las familias y su procedencia tienen el alcance definido por esta simulación; la auditoría no detecta parentesco semántico arbitrario ocultado al reescribir IDs y contenido.

El input no permite declaraciones de criticidad, parámetros del predictor, secretos ni respuestas libres. Todos los recursos son los fixtures autorizables ya existentes. Referencia UTC fija 22/10/2026 12:00; observaciones fechadas y retención explícita. Retención no demuestra frescura: una afirmación histórica puede tener validez sobre su fecha sin probar situación actual. El auditor no inventa ventanas de actualidad para cada fuente.

## Soporte de desarrollo observado

| Capacidad | Un grupo: positivos/negativos | Dos grupos: positivos/negativos | Limitación |
| --- | --- | --- | --- |
| Asociación de activos | 12/3 | 14/1 | Ambos estratos con soporte mínimo |
| Certificados/CT | 13/2 | 13/2 | C de afirmación histórica; no prioridad |
| Correo | 10/5 | 14/1 | Ambos estratos con soporte mínimo |
| Servicios indexados | 13/2 | 15/0 | Dos grupos no estimable por clase ausente |
| Identidad | 12/3 | 15/0 | Dos grupos no estimable por clase ausente |
| Repositorios | 13/2 | 14/1 | Ambos estratos con soporte mínimo |

Son conteos, no valores de confianza ni métricas de calidad. No se modificó semilla, generador o corpus para completar las dos clases ausentes. F3 deberá abstenerse en esos dos estratos; no extrapolar desde otra capacidad ni interpretar 15/0 como certeza. El umbral de diez familias es un gate experimental de soporte, no garantía estadística de buena calibración.

## Procedimiento preregistrado para F3 y F7

1. Deduplicar por procedencia declarada; copias dependientes no añaden grupos. Datos no disponibles, incompletos, desconocidos, vencidos o contrarios a la afirmación se abstienen. Una conclusión sobre postura actual sigue UNKNOWN.
2. Ajustar exclusivamente con desarrollo: estrato = capacidad × uno/al menos dos grupos independientes conocidos; Laplace `(positivos ponderados + 1)/(familias ponderadas + 2)`. Exigir diez familias y ambas clases; estrato ausente/no soportado se abstiene.
3. Calibrar un único mapa isotónico global sólo con las filas de calibración de estratos soportados. Agrupar probabilidades de entrada idénticas antes de PAVA ponderado; fusionar bloques adyacentes sólo cuando violen monotonía. Si falta una clase de calibración, no emitir perfil calibrado.
4. Consulta del mapa: limitar al primer/último punto en extremos, interpolación lineal entre medias de entrada agrupadas, con salida acotada a [0,1]. Usar aritmética reproducible y empates exactos; F3 concretará serialización racional y pruebas antes de ajustar, sin etiquetas finales.
5. Baseline constante: prevalencia de desarrollo, congelada antes de evaluación. En F7 comparar Brier sobre el mismo subconjunto cubierto por modelo y baseline; informar además cobertura, abstenciones y total de casos. Sin contar abstención como acierto o cero.
6. Diagrama de confiabilidad con diez intervalos de igual amplitud; 1 pertenece al último; intervalos vacíos no estimables. Informar soporte por capacidad/estrato y métricas indefinidas; no afirmar calibración por Brier aislado. Rúbricas/prioridad y sensibilidad son F4, no F2.

La evaluación final queda reservada al procedimiento de F7, sin usar sus etiquetas para ajustar o elegir parámetros. Los archivos de etiquetas son públicos/versionados: es separación de uso y datos, **no estudio ciego**. La auditoría de integridad inspecciona estructura y alineación de todas las filas pero no calcula predicciones ni métricas finales. Si se usan etiquetas finales para analizar errores y ajustar, el experimento pasa a exploratorio; una validación nueva exige evaluación no utilizada para ese ajuste.

## Auditoría y reproducción

Desde raíz, con PYTHONPATH=backend/src: `.venv/Scripts/python.exe scripts/build_s9_corpus.py` audita sin modificar archivos. Para reproducir, `--write` exige un directorio nuevo explícito; falla si ya existe. No sobrescribe el corpus congelado. Las pruebas comparan los seis archivos byte a byte, también en Linux.

El auditor usa sólo biblioteca estándar: esquema cerrado, recursos/códigos, UTC/fechas, no datos futuros, límites, tipos exactos, hash y unicidad, familias/procedencias, conteos, oráculo, protocolo y supplemental. Rechaza claves JSON repetidas, NaN/Infinity y archivos mayores de 5 MB. Los errores son mensajes fijos sin imprimir entradas rechazadas. No es un detector general de secretos ni puede autenticar un experimento malicioso reescrito por completo.

Supplemental: ocho casos de elegibilidad (uno/dos grupos, copia dependiente, parcial, no disponible, desconocido, contradicción y vencimiento), más ocho inválidos (etiqueta/campo sensible, recurso, synthetic, negocio, versión, fecha futura y número usado como bool). Están fuera de los 360 y no entran al ajuste o métricas. La prueba adicional de fecha histórica comprueba que retención no se renombra como actualidad.
