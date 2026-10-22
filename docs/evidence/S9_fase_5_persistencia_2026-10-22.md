# S9 Fase 5 — primer punto de recuperación

Primer incremento autorizado: tabla assessments/v7, migración transaccional, composición conservadora sellada con dominio HMAC propio, lectura sin escritura y retención de derivados. Todavía sin conexión desde API/worker/política; el módulo es invocado directamente por pruebas. Perfil C y reglas numéricas deshabilitados.

Verificación Windows: 165 casos correctos, una advertencia Starlette/httpx existente; pruebas de persistencia y regresión de contratos/migraciones anteriores. La reconstrucción de esquemas antiguos en pruebas ahora retira también la tabla derivada v7; no se alteran datos de producto. Se corrigió tolerancia de un microsegundo por serialización ISO del tiempo de ingestión. El temporal general de pytest no tiene permisos; ensayo ejecutado con directorio exclusivo runtime/test-s9-f5-stage1b, sin cacheprovider. Sin modificar ACL ni borrar directorios ajenos.

Commit: feat: persist versioned technical assessments. Base f34df9d; sin push ni despliegue en este incremento. El [acta final de F5](S9_fase_5_2026-10-22.md) documentará la integración y aceptación completa.
