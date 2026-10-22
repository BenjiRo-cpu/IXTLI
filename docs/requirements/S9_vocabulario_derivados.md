# S9 — vocabulario de los resúmenes derivados

Presentación implementada y validada F6 en ensayo; despliegue pendiente de autorización. No cambia evidencia, permisos o conclusiones del backend. «Sí, se entiende; conservarlo» es la respuesta real del usuario sobre observación/abstención/qué falta.

| Concepto técnico | Lenguaje de la interfaz |
| --- | --- |
| assessment | Resumen de esta evaluación |
| orden no calculable | No hay información suficiente para ordenar estas observaciones |
| observación informativa | Aporta contexto; no permite asignar una prioridad |
| severidad/exposición sin rúbrica | Faltan criterios validados para valorar sus consecuencias y ordenar su revisión |
| null | No calculado; nunca cero |
| business_criticality=null | Criticidad empresarial desconocida |
| NOT_RECORDED | Esta evaluación se realizó antes de incorporar este resumen |
| EXPIRED | La información ya no está disponible por su periodo de conservación |
| DERIVATION_UNAVAILABLE/RECORD_UNVERIFIABLE | No pudimos preparar este resumen con la información disponible |
| CONSENT_UNAVAILABLE | No podemos comprobar la autorización original de este resumen |
| OPERATION_NOT_SUPPORTED | Este tipo de revisión no incluye este resumen |
| error de conexión/timeout | No podemos consultar este resumen en este momento; volveremos a intentarlo automáticamente |
| estado terminal sin completar | Esta revisión no terminó; no hay un resumen adicional disponible |

Los 18 códigos de interpretación se explican en assessment.ts con observación/significado/qué falta. Sitios relacionados no heredan permisos, certificados son históricos, correo no prueba mensajes, servicios no se sondean, identidades no se declaran comprometidas y señales de repositorio no prueban que una credencial funcione. No mostrar identificadores, siglas o perfiles en el resumen cotidiano. No concluir «todo seguro» por ausencia de señales o recomendaciones.
