# Semana 6 — checkpoints y recuperación

Los cambios se guardaron por etapas. Estos procedimientos son para una reversión decidida por el operador; no se ejecutaron durante la entrega.

## Puntos disponibles
| Commit | Contenido |
| --- | --- |
| b6e876d | Base anterior a S6: UI aprobada, revisión S5 y plan S6 |
| fb3bb72 | Backend de correo/índices, catálogo y aceptación |
| 7542a8f | Procedencia explícita y pruebas portables |
| c075159 | UI de cuatro capacidades y detalles |
| Commit final de documentación | Verificador Docker, evidencia, reporte y esta guía; consultar git log |

La imagen ixtli:s6-baseline-b6e876d conserva el runtime previo.
SQLite tiene una copia consistente en /data/pre-s6-20261012.sqlite3 dentro del volumen ixtli_data, con integrity_check=ok.
El backup contiene datos locales: no se versiona ni publica. El archivo HMAC actual sigue en runtime, fuera de Git.

## Revertir el incremento de código
Primero inspeccionar git status y guardar cualquier trabajo posterior. Para retirar solo UI y backend S6 preservando historia:
```powershell
git revert c075159 7542a8f fb3bb72
docker compose build app
docker compose up -d app worker
docker compose ps
```
Revisar conflictos si hay commits posteriores. El commit documental puede quedar como evidencia histórica del intento. El esquema SQLite sigue en v4; no se necesita migración inversa ni eliminar trabajos existentes. Autorizaciones cuya huella ya no corresponde seguirán rechazadas; registrar aprobación nueva cuando proceda.

## Volver temporalmente a la imagen base
Crear un override local, sin modificar Compose principal:
```yaml
services:
  app:
    image: ixtli:s6-baseline-b6e876d
  worker:
    image: ixtli:s6-baseline-b6e876d
```
Guardarlo como runtime/compose.s6-rollback.yaml y ejecutar:
```powershell
docker compose -f compose.yaml -f runtime/compose.s6-rollback.yaml up -d --no-build app worker
docker compose ps
```
El volumen permanece; trabajos S6 existentes conservan historia y los despachos fuera del catálogo se rechazan. Para volver al código actual, construirlo y ejecutar Compose sin el override.

## Recuperación de datos
La copia previa existe para una restauración explícita; no restaurarla automáticamente al revertir código. Sustituir la base por el backup excluiría los trabajos añadidos después de la copia. Antes de hacerlo, detener app/worker y conservar otro backup del estado actual. La restauración de datos se trata como una operación separada del rollback de código.

No usar down -v sobre este grupo. Al finalizar cualquier recuperación verificar integrity_check, API, worker, permisos y el flujo sintético. Mantener las fechas y resultados históricos identificados; no presentar una reversión como aprobación de pruebas nuevas.

