# S7/S8 — checkpoints y recuperación

Preparación: 21/10/2026. Los procedimientos de restauración siguientes son una guía para una decisión posterior del operador; no se ejecutaron en Fase 0.

## Puntos de recuperación

| Punto | Contenido y uso |
| --- | --- |
| `402cefa` | Referencia remota observada antes de Fase 0 |
| `d3fd300` | Línea base local funcional: cuatro capacidades, lenguaje simplificado y Morphicons |
| `48d9af0` | Fase 0 cerrada; base previa a los contratos S7 |
| `2d4291f` | Contratos y permisos Fase 1; catálogo v4, cuatro capacidades ejecutables y dos preparadas |
| `11cf811` | Cierre documental Fase 1 y base previa a identidades |
| `060281d` | Adaptador offline de identidad, normalización/HMAC y F13–F15; operación aún bloqueada |
| `7e89f93` | Cierre documental Fase 2 y base previa a repositorios |
| `bc140b4` | Detector/proyección/normalización de repositorios y F16–F18; operación aún bloqueada |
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

## Checkpoint adicional de Fase 1

Antes de desplegar Fase 1 se preservó la imagen `ixtli:s7-f1-baseline-48d9af0` y un segundo snapshot consistente. Copia host: `runtime/backups/pre-s7-f1-48d9af0-20261021.sqlite3`; copia volumen: `/data/backups/pre-s7-f1-48d9af0-20261021.sqlite3`. Tamaño: 192512 bytes; SHA-256: `bcfc45957514a3d71cdd50dbb7b79d0b83f7094457c8860111285dfc2dc16170`. Integridad correcta, cero violaciones FK. Sigue fuera de Git.

Fase 1 no cambia el esquema SQLite v4. Para retirar sólo este incremento, tras conservar trabajo posterior y revisar estado, `git revert 2d4291f` revierte contratos/política/pruebas; después reconstruir app y arrancar app/worker con el volumen existente. No se ejecutó esa reversión durante la entrega. La documentación puede conservarse como registro histórico. La imagen preservada permite un retorno temporal con override local del mismo modo que la [guía S6](SEMANA_06_recuperacion.md), usando el tag S7 indicado y comprobando compatibilidad antes de arrancar.

El catálogo cambia de huella: las aprobaciones pasivas anteriores se rechazan en Fase 1 sin alterar sus filas. Revertir a la política anterior puede hacerlas válidas otra vez si siguen vigentes; renovar consentimiento después de una recuperación y no utilizar rollback para ampliar permisos. No restaurar datos automáticamente al revertir código.

## Checkpoint adicional de Fase 2

Imagen anterior preservada: `ixtli:s7-f2-baseline-11cf811`. Snapshot consistente en `/data/backups/pre-s7-f2-11cf811-20261021.sqlite3` y `runtime/backups/pre-s7-f2-11cf811-20261021.sqlite3` (host ignorado), 192512 bytes. SHA-256: `0e3b880125996f0b66c51faa607662d393eca68eacf43a4ff16f8b869c5d8b4d`; integridad correcta y cero violaciones FK.

Para retirar sólo Fase 2, tras conservar trabajo posterior y revisar conflictos, `git revert 060281d` revierte adaptador/fixtures/normalización/pruebas; reconstruir y arrancar app/worker sin borrar volumen. No se ejecutó esa reversión. Esquema y catálogo de ejecución permanecen en v4 y no requieren restaurar datos. El retorno a la imagen preservada usa override local como en S6; revisar compatibilidad y renovar consentimientos si corresponde.

## Checkpoint adicional de Fase 3

Imagen previa: `ixtli:s7-f3-baseline-7e89f93`. Snapshot consistente en `/data/backups/pre-s7-f3-7e89f93-20261021.sqlite3` y `runtime/backups/pre-s7-f3-7e89f93-20261021.sqlite3`, copia host ignorada. Tamaño 192512 bytes; SHA-256 `df793933944245687cd4b61b2fd4d5d131d1b6580309cbb6f0df52fcac0da198`; integridad correcta y cero violaciones FK.

Para retirar exclusivamente Fase 3, después de conservar trabajo posterior y revisar conflictos, `git revert bc140b4` revierte detector/fixtures/normalización/pruebas; reconstruir y arrancar app/worker con volumen existente. No se ejecutó esa reversión. Esquema y catálogo de ejecución siguen en v4; no restaurar datos automáticamente. Los sobres efímeros de repositorio dejan de ser aceptados al retirar el normalizador, sin reescribir evidencia histórica. La imagen preservada se puede usar con override local según el procedimiento S6, verificando compatibilidad antes de arrancar.

## Checkpoint adicional de Fase 4

Imagen anterior preservada: `ixtli:s7-f4-baseline-2e67619`. Backup consistente `/data/backups/pre-s7-f4-2e67619-20261021.sqlite3` y `runtime/backups/pre-s7-f4-2e67619-20261021.sqlite3` ignorado en host: 192512 bytes, SHA-256 `679c58e59354dcb380a11a9e4805ff6dd74c27ed062a08296ed3faec395e70da`; integridad correcta y cero violaciones FK. Las tablas de datos permanecieron idénticas tras desplegar Fase 4.

Commits de recuperación: `0ff28bd` backend, `9f47a54` UI y commit de cierre `test: verify and document S7 acceptance` (resolver hash con git log). Para retirar el incremento, preservar primero cambios posteriores, revisar conflictos y revertir los tres en orden inverso; reconstruir y arrancar conservando volumen. No se ensayó ni ejecutó esa reversión. El esquema conserva migraciones 1–4 y no requiere restauración automática. Evidencia posterior puede conservarse como histórica, sin volver a ejecutarla con adaptadores anteriores.

Revertir catálogo v5 a v4 puede volver a admitir aprobaciones v4 todavía vigentes: renovar consentimientos y no usar rollback para ampliar permisos. La imagen preservada permite retorno mediante override local según S6, verificando compatibilidad y estado antes de arrancar. Clave HMAC y datos no se publican.

## Checkpoint adicional de Fase 5

Fase 5 implementada con migración SQLite v5. Imagen previa preservada `ixtli:s8-f5-baseline-0d8523b`. Backup v4 consistente `/data/backups/pre-s8-f5-0d8523b-20261021.sqlite3` y `runtime/backups/pre-s8-f5-0d8523b-20261021.sqlite3`, 192512 bytes, SHA-256 `4b4dbc529e8f443bd5bb1951c68f3bfd02e44c9373331d89007886c793625726`. Integridad correcta y cero violaciones FK; copia host ignorada.

Commits: `634fafd` (contrato/migración) y `f343d28` (orquestador/API/worker); cierre en `test: verify orchestration recovery and budgets` (consultar hash con git log). Respaldar estado nuevo antes de revertir código. Revertir no ejecuta una migración descendente ni borra runs/pasos/reservas; no eliminar tablas ni sustituir SQLite automáticamente.

Una imagen anterior puede ignorar ledger/retención guiados y no procesará correctamente trabajos nuevos de workflow. No considerar rollback de imagen equivalente a recuperación de datos o compatibilidad completa. Preferir corrección hacia delante o un procedimiento de recuperación ensayado y aprobado sobre una copia; conservar los datos posteriores. Sólo restaurar snapshot v4 tras decisión explícita, deteniendo escritores y evaluando pérdida de registros nuevos, según el procedimiento general de esta guía. Reglas individuales y de laboratorio siguen compatibles; consentimiento guiado permanece separado.

La migración v4→v5 se ensayó primero sobre otra copia/volumen: las cinco tablas históricas quedaron idénticas, y luego se comprobó lo mismo en producción. [Acta Fase 5](../evidence/S8_fase_5_2026-10-21.md).

## Preparación para Fase 6

[Propuesta de inferencia simulada](../requirements/S8_fase_6_inferencia_simulada.md), pendiente de aprobación explícita. No hay proveedor ni SDK nuevos. Antes de implementar, confirmar checkpoint limpio y otro respaldo; no confundir preparación con ejecución.
