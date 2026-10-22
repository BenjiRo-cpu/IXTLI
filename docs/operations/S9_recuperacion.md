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


## Checkpoint S9 Fase 5 — 22/10/2026

Persistencia: commit 4255f04. Integración: commit `feat: integrate assessments with authorized review execution` identificable por git log; sin push. [Acta F5](../evidence/S9_fase_5_2026-10-22.md).

Backup previo v6: /data/backups/pre-s9-f5-f34df9d-20261022.sqlite3 y copia host ignorada runtime/backups/pre-s9-f5-f34df9d-20261022.sqlite3. Ambos 192512 bytes, SHA-256 d3961572c576ca5f9da88376f9fcb6b3eaf436bb5e4767f3c8792d1faf875576, integridad ok/FK 0. Imagen anterior: ixtli:s9-f5-baseline-f34df9d, mismo ID S8/F0. Imagen nueva: ixtli:s9-f5/dev, sha256:472701878925ce7996f56fdc3c5d8177c65ac42559c188cf5b5ddcd59f9f798f.

Runtime v7 verificado y datos históricos idénticos; no arrancar ciegamente imagen v6 ni restaurar el backup por defecto. Si aparecen datos nuevos, respaldarlos y comparar antes de decidir una reversión compatible con purga de derivados y consentimiento. La clave existente no se imprime ni se copia a evidencias.

El ensayo se reproduce con `docker compose --project-directory . -p ixtli-s9 -f tests/compose.s9.yaml up -d`, imagen ixtli:s9-f5 y clave runtime/s9-f5-test.key estrictamente sintética (crear sólo en ensayo con al menos 32 bytes). Volumen ixtli-s9_data conservado con 33 revisiones, sin montar ixtli_data. tests/accept_s9_f5.py opera exclusivamente en 8099; sus tokens guiados permiten replay de aceptación dentro del mismo entorno. Al terminar usar down sin -v; contenedores y red retirados, datos de ensayo retenidos para F6. No usar esa clave o esa configuración para producción.


## Preparación S9 Fase 6 — validada, pendiente de autorización de despliegue

Checkpoint de implementación 7e2730e y corrección/cierre por commit `fix: complete reduced-motion overlay dismissal and verify S9 UI`, sin push. Imagen final ensayada ixtli:s9-f6 sha256:489267384de2fff71fd6a978f75efeff4a2fdaef13a5a9608ab2018e168e0547. La revisión automática rechazó desplegar en 8080 sin autorización explícita; no se ejecutó ni se intentó una vía alternativa. Producto permanece F5.

Preparación de recuperación permitida: tag ixtli:s9-f6-baseline-7e2730e preserva la imagen actual F5; snapshot consistente v7 /data/backups/pre-s9-f6-7e2730e-20261022.sqlite3 y copia host ignorada runtime/backups del mismo nombre. 204800 bytes, SHA-256 7d873749bda37b55a314ae70815631cde0e909d5d73f443e47b82d0feb3acc6f, integridad ok/FK cero. No se copió la clave. No hay migración o restauración nueva; retirar el frontend del ensayo no requiere restaurar datos.

Tras autorización explícita, comprobar servicios/trabajos en curso y actualizar snapshot si cambió el estado; recrear únicamente app/worker con imagen verificada y volumen conservado. Comparar tablas históricas y health/huella, sin pruebas que siembren producción. Retirar contenedores del ensayo sin -v después de su cierre y conservar el volumen por defecto.


## Despliegue autorizado de F6 — 22/10/2026

El usuario autorizó explícitamente el despliegue en 8080 tras la validación visual. Se recrearon únicamente app/worker con la imagen ensayada `sha256:489267384de2fff71fd6a978f75efeff4a2fdaef13a5a9608ab2018e168e0547`; ambos saludables. HTTP 200 y bundle `/assets/index-CynCmaVP.js` con texto F6 verificados desde el host. No se crearon evaluaciones de prueba en producción.

Respaldo consistente v7 nuevo: `/data/backups/pre-s9-f6-authorized-20261022.sqlite3`, copia host ignorada `runtime/backups/pre-s9-f6-authorized-20261022.sqlite3`, SHA256 `675a07c428ce59ffdba5a8c425a38a6513918267180eed822d8cf0f7ce9c07c2`. Integridad ok/FK cero. Todas las once tablas distintas de heartbeat conservan exactamente sus filas y hashes; 38 trabajos finalizados, sin trabajos activos antes del cambio. Heartbeat excluido de igualdad porque cambia normalmente. Volumen y clave existentes conservados; no hubo migración, restauración ni push. El rechazo anterior queda como antecedente resuelto mediante autorización humana. F6 entregada; F7 requiere aprobación independiente.


## Cierre F7 — 22/10/2026

Preregistro d0409db, evaluador/resultados d7ff858; cierre documental identificable por test: verify and document S9 experimental assessments. Sin cambios runtime ni nuevo despliegue: imagen F6 y respaldo autorizado conservados. Datos productivos comparados intactos. Ensayo ixtli-s9 retirado sin -v, volumen conservado. No restaurar SQLite para retirar herramientas offline. Gates estadísticos fallidos mantienen flags false; cualquier nuevo estimador necesita otro experimento no ajustado contra v1.
