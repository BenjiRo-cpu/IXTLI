# S8 — Fase 7 implementada y verificada

Autorizada mediante «Fase 7» y verificada el 21/10/2026. Usuario aprobó comprensión: «Sí, se entiende; conservarlo». [Acta técnica](../evidence/S8_fase_7_2026-10-21.md): 469 casos backend por entorno, 34 frontend y 15 guiados/18 individuales Docker con históricos intactos. **S8 cerrada técnicamente dentro de su alcance sintético.** Se conservan abajo los criterios originales como trazabilidad.

## Resultado

Integrar la revisión guiada sintética en la interfaz existente de 8080, conservando las seis revisiones individuales, lenguaje cotidiano, obsidiana/amatista/ámbar, navegación fija, accesibilidad y consentimiento específico. No habilitar AWS, nuevos proveedores ni cálculo de riesgo de S9.

## Pasos y aceptación

1. Confirmar Git/salud, preservar imagen y backup consistente v6; no borrar volúmenes ni sembrar pruebas en producción.
2. Añadir elección individual/guiada con explicación breve. Consultar el catálogo/contrato de salud; no duplicar permisos del backend en una supuesta autorización frontend. Cambiar recurso, modo, revisión o flujo invalida aprobación; apariencia y apertura de menús no.
3. En guiada, pedir consentimiento `workflow=guided_review`; enviar `operation=guided_review` con clave opaca de idempotencia estable para la misma solicitud. Una intención nueva recibe otra clave. No enviar prompts, planes, argumentos, presupuestos o nombres de herramientas libres.
4. Mostrar avance y cancelación desde estados reales, sin fabricar porcentajes ni pasos completados. Polling conserva selección, foco y formulario; no repite animaciones por cada consulta.
5. Presentar una explicación sustentada en referencias vigentes. Distinguir finalización de conclusión; evidencia ausente, expirada, antigua o malformada no equivale a ausencia de problemas. Explicar que son datos de demostración y decisiones simuladas, sin diagnóstico actual.
6. Reservar pasos, códigos, reservas y unidades simuladas para Vista técnica. No mostrar estimaciones como gasto AWS ni afirmar que el modelo autorizó una acción. Permitir cambiar resumen/técnica sin reiniciar selección.
7. Añadir pruebas de presentación/SSR y API/worker para las cinco clases de recurso, tres escenarios, permisos negativos, contrato antiguo, idempotencia, cancelación, límites y recuperación. Verificar históricos de Fase 5 con inferencia deshabilitada y v2 con inferencia simulada; tolerar datos ausentes.
8. Probar teclado, Escape/foco, temas, escritorio/móvil, ventana baja, zoom 200 %, movimiento reducido y navegación rápida. Mantener barrido estable de siete segundos. Inspección visual en copia aislada; ronda conjunta de comprensión, correcciones en lote y confirmación posterior.
9. Regresión Windows/Linux, frontend y build; aceptación Docker sobre copia v6. Desplegar sin pruebas sembradas en producción, comparar históricos, salud/red y persistencia. No restaurar backups como parte de despliegue.
10. Actualizar DESIGN.md, vocabulario, arquitectura, README, acta/reporte técnico Notion y grafo. Crear commits locales por cambios verificables, sin push. Declarar S8 cerrada sólo al cumplir aceptación y registrar los límites de verificación.

Commits locales: `cb80c0b` UI, `b45696e` parche Vite y cierre `test: verify and document bounded S8 reviews` (resolver hash con git log). Sin push. Un proveedor AWS real requiere otro alcance explícito: transporte/SDK fijado, modelo/región, precio vigente y tokenización, privacidad, IAM, egreso y consentimiento.
