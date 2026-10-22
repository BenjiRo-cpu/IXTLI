# S9 — recuperación y entorno de ensayo

Preparación ejecutada el 22/10/2026. [Acta F0](../evidence/S9_fase_0_2026-10-22.md) y [plan por fases](../requirements/S9_plan_desarrollo.md). Base funcional `89afaea8693d835112e74f56ed40bd3a6cbd27af`, SQLite v6. F0 sólo cambia documentación; no requiere revertir producto.

## Puntos preservados

| Elemento | Identificador |
| --- | --- |
| Imagen preservada | `ixtli:s9-f0-baseline-89afaea` |
| Image ID app/worker | `sha256:5417637c534ea576d7144c8de6786331ab15e4ae692380c6da9c35e50fd966f7` |
| Snapshot en volumen | `/data/backups/pre-s9-89afaea-20261022.sqlite3` |
| Copia host ignorada | `runtime/backups/pre-s9-89afaea-20261022.sqlite3` |
| SHA-256 ambas copias | `ee0d174e6c727961173ca9db9bda940a4ae0080be65514f57d1adf5e92b3dc1b` |
| Tamaño | 192512 bytes |
| Validación | integrity_check=ok, foreign_key_check=0; migraciones 1–6 |

La imagen se retaggeó desde su ID exacto, sin reconstruirla. El tag no protege ante una limpieza manual de imágenes; comprobar ID antes de usarlo. La copia SQLite no sustituye la preservación de la clave HMAC existente: no mostrar/copiar su contenido a documentos, logs o Git.

## Regresar de un incremento

1. Identificar el commit de la fase y revisar su diff. Para cambios documentales, usar revert selectivo del commit, nunca reset destructivo ni sobreescribir trabajo ajeno.
2. Antes de cambiar runtime, detener únicamente servicios IXTLI pertinentes y crear un nuevo snapshot consistente del estado que se va a retirar. Guardar imagen/digest y configuración actual sin secretos.
3. Hasta introducir v7, el snapshot de F0 es referencia de esquema, no una orden de restauración. La imagen base puede servir para volver al código S8 después de comprobar compatibilidad del esquema y datos.
4. A partir de F5/v7, no arrancar automáticamente código v6 sobre la base migrada: la versión anterior desconoce derivados/retención. Revisar reversión de código y compatibilidad; no ejecutar downgrade SQL ni restaurar una copia antigua por defecto.
5. Una restauración de base requiere decisión explícita, comparación de datos posteriores y conservación de la base retirada. Restaurar también puede perder evaluaciones/aprobaciones posteriores; no sustituir la base activa con `docker cp`.
6. Comprobar salud, migraciones, integridad/FK, compatibilidad de permisos y retención. Una huella diferente puede exigir aprobación nueva; no editar aprobaciones históricas.

## Ensayo único y limpieza

Reservar proyecto `ixtli-s9`, puerto local 8099 y volumen independiente sólo cuando una fase necesite integración. Comprobar disponibilidad antes de crearlo; F0 no crea ese proyecto ni abre ese puerto. Las suites F0 usan contenedores efímeros `--rm`, sin red y sin montar el volumen productivo.

Sembrar sólo fixtures propios en el ensayo; nunca crear pruebas de aceptación en producción. Si se usa una copia de SQLite, conservar sus restricciones y no añadir al corpus secretos, DB, runtime o identidad del operador. No relajar la política Origin del producto para automatizar UI; usar un mecanismo local de ensayo documentado si resulta necesario.

Al cerrar cada ensayo: registrar resultados sanitizados, detener/eliminar sólo sus contenedores, conservar volúmenes por defecto y revisar imágenes/backups antes de su eliminación. No usar `docker system prune`, `volume prune`, `down -v` ni borrado global. Los futuros checkpoints se registrarán con hash real en sus actas y Notion, sin editar retrospectivamente esta base.
