# S8 — Fase 5: orquestador implementado

Preparada el 21/10/2026. **Autorizada por el usuario e implementada.** Ver [acta de verificación](../evidence/S8_fase_5_2026-10-21.md). Los pasos siguientes conservan los criterios de la propuesta original. Depende del cierre técnico de [Fase 4](../evidence/S7_fase_4_2026-10-21.md). Las seis capacidades individuales se conservan. La revisión guiada está disponible en API; la interfaz guiada corresponde a Fase 7.

## Resultado propuesto

Un orquestador determinista, persistente y acotado para `guided_review`, sobre un solo recurso exacto autorizado. Sin IA real, SDK de AWS, proveedores externos ni cambios visuales todavía. La interfaz guiada corresponde a Fase 7; el proveedor simulado y los stubs Bedrock a Fase 6.

## Pasos de implementación

1. Confirmar checkpoint limpio, salud, datos y pruebas; preservar otra imagen y backup SQLite consistente antes de migrar.
2. Definir contrato de workflow separado de las seis capacidades del catálogo. Publicar workflows por separado en salud, versionar su política/huella y exigir consentimiento compatible. Rechazar permisos anteriores, modo LAB y recursos ajenos sin reescribir aprobaciones históricas.
3. Planear sólo capacidades compatibles con el recurso exacto: dominio hasta cuatro, IP hasta tres, repositorio hasta dos e identidad una. Ningún candidato descubierto se añade al alcance. El plan no contiene URLs, comandos, herramientas o argumentos libres.
4. Modelar observar → planear → validar → ejecutar → evaluar → finalizar, además de fallo/cancelación. Cada propuesta pasa por validador determinista independiente; comprobar permiso antes de ejecutar y antes de persistir. La disponibilidad de un adaptador no constituye autorización.
5. Preparar migración SQLite v5 transaccional para ejecución y pasos: alcance/huella, estados, presupuesto reservado/consumido, timestamps, clave de idempotencia y token de reclamación. No reescribir trabajos/evidencias anteriores ni borrar datos. Ensayar migración v4 con históricos y recuperación ante interrupción.
6. Implementar reclamación exclusiva, heartbeat, lease y fencing. Una clave de idempotencia se vincula al mismo alcance/plan; reutilizarla con datos distintos se rechaza. Un worker obsoleto no puede guardar pasos tras recuperación o estado terminal. No prometer exactamente-una-ejecución externa: en esta fase sólo hay colectores offline.
7. Aplicar límites del MVP: 12 pasos, 6 llamadas a herramientas, 4 al proveedor, 60 segundos, 8192 tokens y USD 0.05 **simulados**. Un paso es una unidad planificada validable; las transiciones de estado son acontecimientos, no llamadas adicionales. Reservar presupuesto atómicamente antes de actuar, incluyendo reintentos; rechazar costes o consumos desconocidos. Fase 5 no llama al proveedor y deja su consumo en cero.
8. Mantener cancelación persistente y terminal, timeout con reloj apropiado y verificación al recuperar. No continuar tras vencimiento, presupuesto agotado, permiso inválido o contrato rechazado. Resultado final conserva incertidumbre y referencias a evidencia redactada, sin cálculo nuevo de riesgo/confianza S9.
9. Probar API/worker con bases temporales: límites individualmente y combinados, doble worker, carreras de cancelación, revocación, duplicados, caída antes/después de persistir y recuperación de lease. Verificar que el presupuesto reservado no pueda gastarse dos veces.
10. Ejecutar suites Windows/Linux, presentación histórica, compilación, migración de ensayo y aceptación en Compose aislado. Sólo después desplegar conservando volumen; comparar históricos, integridad y permisos. Actualizar arquitectura, reporte técnico, Notion, grafo y recuperación.

## Criterios de salida

| Área | Evidencia exigida |
| --- | --- |
| Alcance | Ninguna herramienta fuera del recurso/modo/plan autorizado; permiso reevaluado |
| Persistencia | Migración v5 ensayada; históricos intactos; recuperación e idempotencia verificadas |
| Concurrencia | Claim exclusivo y fencing, sin efectos tras cancelación o estado terminal |
| Límites | Reservas previas y atómicas; cada agotamiento falla de forma cerrada |
| Privacidad | Sólo metadatos redactados; sin cuerpos crudos, secretos o parámetros libres |
| Compatibilidad | Seis capacidades individuales y laboratorio conservan sus controles |
| Entrega | Commit por incremento verificado, acta y propuesta de Fase 6 para aprobación |

Commits sugeridos, aún inexistentes: `feat: define bounded review workflow and migration`, `feat: add bounded persistent review orchestration`, `test: verify orchestration recovery and budgets`. No push automático. La restauración de datos exige decisión explícita; una migración v5 no se revierte sustituyendo ciegamente el archivo SQLite.
