# S9 Fase 6 — presentación y comprensión

Propuesta preparada el 22/10/2026 tras [integración F5](S9_fase_5_integracion.md). **Autorizada, implementada y validada en ensayo; despliegue en 8080 pendiente de autorización explícita exigida por revisión automática.** [Acta y cierre visual](../evidence/S9_fase_6_2026-10-22.md). Lenguaje aprobado y ronda visual/confirmación completadas con límites de emulación documentados. [Plan S9](S9_plan_desarrollo.md), [acta F5](../evidence/S9_fase_5_2026-10-22.md). La API está disponible en 8080; este incremento no activará puntuaciones ni modificará backend/consentimiento.

## Resultado y vocabulario

Añadir en Resultados «Qué conviene revisar primero» y aviso visible «Evaluación experimental con datos de demostración». Consumir assessment-read-v1, separando disponibilidad del derivado de estado de ejecución. Una revisión Finalizada puede carecer de evaluación derivada sin estar fallida.

| Respuesta | Presentación propuesta |
| --- | --- |
| AVAILABLE / INSUFFICIENT_INFORMATION | «No hay información suficiente para ordenar estas observaciones». Explicar que faltan criterios validados; mostrar observaciones informativas y pendientes con motivo y qué falta, sin numeración de prioridad. |
| AVAILABLE / NOT_APPLICABLE | «Estas observaciones aportan contexto; no permiten asignar una prioridad». Nunca «sin riesgo» o «todo seguro». |
| UNAVAILABLE / NOT_RECORDED | «Esta evaluación se realizó antes de incorporar este resumen». No recalcular ni sugerir que falló el trabajo. |
| UNAVAILABLE / EXPIRED | «La información ya no está disponible por su periodo de conservación». No reutilizar la respuesta anterior. |
| UNAVAILABLE / DERIVATION_UNAVAILABLE o RECORD_UNVERIFIABLE | «No pudimos preparar este resumen con la información disponible». Ofrecer consultar la evidencia original sólo si sigue disponible. |
| UNAVAILABLE / CONSENT_UNAVAILABLE | «No podemos comprobar la autorización original de este resumen». No ampliar permisos ni lanzar nueva ejecución al consultar. |
| NOT_APPLICABLE / OPERATION_NOT_SUPPORTED | «Este tipo de revisión no incluye este resumen». Laboratorio y operación histórica mantienen presentación anterior. |
| Carga, desconexión, versión o motivo desconocido | Estado neutral, sin mostrar un resumen del trabajo anterior ni error interno. |

El backend actual mantiene C/S/E/P/B null, cero recomendaciones calculables y perfil final_validated=false. Por eso no habrá Top 3 inventado, porcentajes, bandas, semáforo de gravedad o mensajes de seguridad. Si en el futuro se habilita otro contrato, exigir su validación; no interpretar cualquier número recibido como aprobado.

## Implementación por pasos

1. Auditar componentes reales de Resultados/Vista técnica y textos compartidos, con Impeccable y Emil pertinentes del proyecto; conservar identidad y flujo.
2. Definir tipos/validador de respuesta cerrado en frontend: versión, recurso, trabajo, referencias, descriptor/flags, disponibilidad y estado. Motivos conocidos traducidos; desconocidos neutrales. Las respuestas contradictorias no se promueven a conclusión favorable.
3. Consultar GET /api/jobs/{id}/assessment para trabajo seleccionado; AbortController y generación de solicitud para descartar respuestas obsoletas en navegación rápida/polling. No hacer POST, purga o recálculo. No reiniciar selección, formulario o aprobación.
4. Mostrar observación/motivo/qué falta con lenguaje cotidiano para los 18 códigos, respetando información frente a pendientes. Reutilizar las conclusiones actuales; no duplicar el detalle de evidencia ni confundir fecha de ejecución, snapshot y cálculo derivado.
5. Reservar versiones, identificadores, fechas precisas, referencias y componentes ausentes para Vista técnica. Explicar null como «No calculado», nunca cero. Preservar elección resumen/técnica entre actualizaciones.
6. Anunciar cambios efectivos una vez con aria-live moderado. Mantener foco, teclado, navegación fija, barrido SVG estable y movimiento reducido; nada de animar de nuevo en cada polling.
7. Ensayar en el único entorno ixtli-s9, volumen retenido con 33 revisiones sintéticas de F5; no sembrar 8080 para capturas. Recrear únicamente sus contenedores cuando se requiera. Incluir estados vacíos, histórico, caducado, alterado, desconectado, respuesta tardía y no compatible.
8. Ejecutar pruebas de presentación/SSR y backend, TypeScript/Vite; inspeccionar claro/oscuro, móvil, ventana baja, zoom 200 %, teclado y reduced-motion. Hacer ronda conjunta real de comprensión y corregir sus hallazgos en un lote antes de confirmación.
9. Actualizar DESIGN.md, vocabulario, acta, Notion y grafo; commit local `feat: present experimental review priorities in plain language`, sin push. Preparar F7 con evaluación congelada; no consumir sus etiquetas ni ajustar perfiles durante F6.

## Puerta de salida

Los estados conservan significado; histórico no se recalcula, lista vacía no implica seguridad, no se muestran números sin gates, no hay solicitudes privilegiadas por abrir Resultados y ninguna respuesta ajena o caducada queda visible. Ronda visual y de comprensión acreditada sólo después de realizarla. F7 requiere aprobación independiente; F6 no cierra S9 ni valida rúbricas/experto.
