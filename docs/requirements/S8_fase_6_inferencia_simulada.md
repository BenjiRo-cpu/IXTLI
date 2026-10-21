# S8 — Fase 6 implementada

Autorizada mediante «Fase 6» y ejecutada el 21/10/2026. **Implementada y verificada:** [acta técnica](../evidence/S8_fase_6_2026-10-21.md), 469 casos backend por entorno y 22 frontend. Simulación integrada, conector probado sólo con stubs; AWS real deshabilitado. El plan y criterios originales se conservan abajo como trazabilidad del incremento.

## Resultado propuesto

Una interfaz de inferencia con proveedor guionado dependiente de contexto normalizado, integrada en el orquestador sin entregar autoridad al modelo. Preparar un conector Bedrock Converse inyectable probado con stubs, sin credenciales, egreso ni llamadas AWS reales. El frontend guiado se incorpora en Fase 7.

## Pasos

1. Confirmar checkpoint, salud y suites de Fase 5. Preservar nueva imagen/backup antes del cambio. No reabrir ni cambiar las fechas originales del cronograma.
2. Definir contratos estrictos de entrada/salida: recurso exacto, referencias a evidencia redactada, siguiente operación permitida o finalización, motivos enumerados y uso simulado. No comandos, URLs, archivos crudos, secretos ni parámetros libres.
3. Separar la propuesta del proveedor de la autorización externa. Cada propuesta vuelve a validar alcance, plan compatible, consentimiento, fencing y presupuesto. Respuestas del modelo nunca amplían permisos ni ejecutan directamente herramientas.
4. Implementar proveedor guionado con respuestas dependientes de evidencia/cobertura/conflictos. Añadir fixtures adversariales: instrucciones insertadas en datos, recurso ajeno, operación desconocida, repetición, referencias inexistentes y salida malformada. Usar sólo metadatos propios sintéticos.
5. Integrar reservas de proveedor antes de llamar: límite de cuatro llamadas, tokens y coste entero simulados; consumo declarado debe validarse contra la reserva. Consumo/precio desconocidos fallan de forma cerrada. Abandono no reembolsa presupuesto dudoso. Probar reintentos y recuperación sin doble gasto.
6. Verificar documentación oficial vigente de Bedrock Converse/SDK al implementar. Definir cliente inyectable y stubs de request/response/errores, timeouts y reintentos automáticos desactivados o estrictamente contabilizados. No elegir región o modelo real por suposición ni instalar SDK sin justificarlo y fijarlo en lockfile.
7. Mantener proveedor real deshabilitado por defecto. Una configuración errónea no debe activar red ni caer automáticamente en AWS. Worker conserva `network_mode: none`; no solicitar claves ni introducir gastos.
8. Probar selección de proveedor, contratos, contexto mínimo, límites individuales/combinados, errores, timeout, cancelación y permiso revocado durante inferencia. No guardar cuerpos arbitrarios de excepción o respuesta del proveedor.
9. Ejecutar regresión Windows/Linux, frontend histórico, compilación y aceptación en Compose aislado. Desplegar sólo después de verificar que los históricos y el flujo individual se conservan.
10. Documentar contratos y límites reales, actualizar Notion técnico y grafo, guardar commits locales y preparar Fase 7 para aprobación. No declarar S8 cerrada antes de integrar y verificar el flujo completo.

## Aceptación

| Área | Evidencia exigida |
| --- | --- |
| Autoridad | Modelo sólo propone; control determinista rechaza alcance/herramientas ajenos |
| Contexto | Sólo proyección normalizada y referencias existentes; sin valores originales |
| Presupuesto | Reserva previa, consumo validado y recuperación sin duplicar gastos |
| Robustez | Fixtures adversariales, respuestas malformadas, timeout/cancelación y errores neutros |
| Conector | Converse inyectable probado con stubs; ningún acceso AWS real |
| Compatibilidad | Workflow persistente y seis capacidades individuales conservan sus controles |
| Entrega | Acta verificable, commits de recuperación y propuesta Fase 7 |

Commits locales `0746399` y `b7add18`; cierre en `test: verify inference boundaries and recovery` (resolver hash con git log). Contrato guiado v2 y SQLite v6; reservas previas, consumo validado y decisiones confirmadas reutilizables. Activación real de un proveedor requerirá decisión posterior sobre red, región, modelo, privacidad, consentimiento y presupuesto.

[Fase 7](S8_fase_7_integracion.md) preparada para aprobación; sin cambios de UI en Fase 6. S8 sigue en curso.
