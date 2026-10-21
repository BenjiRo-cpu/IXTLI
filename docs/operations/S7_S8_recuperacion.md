# S7/S8 — checkpoints y recuperación

Preparación: 21/10/2026. Los procedimientos de restauración siguientes son una guía para una decisión posterior del operador; no se ejecutaron en Fase 0.

## Puntos de recuperación

| Punto | Contenido y uso |
| --- | --- |
| `402cefa` | Referencia remota observada antes de Fase 0 |
| `d3fd300` | Línea base local funcional: cuatro capacidades, lenguaje simplificado y Morphicons |
| Commit `docs: define S7 and S8 implementation and recovery plan` | Plan, matriz, acta y esta guía. Consultar hash con `git log` |
| Backup `pre-s7-d3fd300-20261021.sqlite3` | Snapshot consistente SQLite v4, conservado en volumen y host ignorado |

No confundir volver al código de un commit con restaurar datos. Fase 0 no cambia el runtime ni el esquema, por lo que retirar sus documentos no exige restaurar SQLite.

## Verificar y preservar el respaldo

Ruta host desde la raíz del repo: `runtime/backups/pre-s7-d3fd300-20261021.sqlite3`. Ruta en volumen: `/data/backups/pre-s7-d3fd300-20261021.sqlite3`.

Hash esperado: `15c6d0763183cd50652b5e1b6df2e22350f256f6919fdada6dc6d80630ff2b9a` (192512 bytes). La creación usó SQLite Online Backup API, con `integrity_check=ok` y cero violaciones de claves foráneas. El [acta](../evidence/S7_S8_fase_0_2026-10-21.md) detalla conteos y limitaciones.

```powershell
Get-FileHash -Algorithm SHA256 runtime/backups/pre-s7-d3fd300-20261021.sqlite3
git check-ignore runtime/backups/pre-s7-d3fd300-20261021.sqlite3
git status --short --branch
```

Conservar ambas copias y la clave HMAC original de `runtime/evidence-hmac.key` por canales privados locales. No versionar bases, claves ni logs. No imprimir la clave. No recrearla para «reparar» validaciones de evidencia histórica. La copia contiene cero evidencias y no puede recuperar resultados eliminados previamente por retención.

## Recuperación de código después de nuevos incrementos

1. Inspeccionar `git status` y `git log`; conservar trabajo posterior antes de cualquier reversión.
2. Identificar el commit concreto que introdujo el fallo. Revertir únicamente incrementos pertinentes con `git revert <hash>`, revisando conflictos y dependencias entre contratos, adaptadores y UI. No usar `reset --hard`.
3. Revisar compatibilidad con esquema y datos actuales antes de reconstruir y ejecutar app/worker. Una migración futura v5 no se revierte automáticamente con código v4.
4. Ejecutar pruebas del incremento y regresión, comprobar salud y flujo sintético autorizado. Revertir código no revalida aprobaciones cuya huella cambió.

Las imágenes `ixtli:dev` y `ixtli:test` y sus digests de Fase 0 están en el acta. Los tags pueden cambiar y no constituyen un archivo de recuperación duradero; no reconstruir una imagen histórica desde una carpeta con código posterior creyendo que conserva el checkpoint.

## Restauración de datos, solo con decisión explícita

1. Detener app y worker antes de sustituir la base. No borrar volúmenes ni ejecutar `docker compose down -v`.
2. Conservar primero otro respaldo consistente del estado más reciente y su clave HMAC; registrar qué trabajos nuevos quedarían fuera del snapshot anterior.
3. Comprobar hash, integridad y claves foráneas del backup elegido. Ensayar su apertura en una base temporal antes de restaurar producción local.
4. Restaurar mediante procedimiento SQLite compatible con el esquema elegido, preservando permisos y evitando mezclar archivos WAL/SHM de otra instancia. No copiar únicamente el archivo principal mientras haya escritores activos.
5. Reiniciar únicamente con código compatible, verificar migraciones, salud, autorizaciones, persistencia y cancelación. No presentar los resultados recuperados como pruebas nuevas.

La restauración al snapshot de Fase 0 descartaría cambios posteriores. No se proporcionan comandos destructivos automáticos: la elección de datos y esquema debe revisarse con el estado real al momento de la recuperación.

## Preparación para Fase 1

La siguiente fase está descrita en el [plan S7/S8](../requirements/S7_S8_plan_desarrollo.md). Requiere aprobación explícita. Confirmar Git limpio, respaldo disponible y runtime compatible al comenzar. Registrar hashes reales al cerrar cada incremento; los mensajes de commit propuestos en el plan aún no son checkpoints existentes.
