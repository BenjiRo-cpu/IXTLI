# S7 — Fase 3: señales en repositorios

Fecha: 21/10/2026, America/Mexico_City. **Autorizada por el usuario e implementada; verificación cerrada.** Prerrequisitos: contratos `RepositoryDataset`/`RepositoryDetails` de Fase 1 y cierre de identidades de Fase 2 (`060281d`). Checkpoint implementado: `bc140b4`; [acta y límites de lo verificado](../evidence/S7_fase_3_2026-10-21.md).

## Resultado y límites

Implementar detección determinista de señales sobre archivos propios sintéticos del repositorio exacto `repo:synthetic/demo`. Fuente: `owned-repository-export-v1`. No clonar repositorios reales, contactar GitHub, verificar credenciales, usar IA o añadir dependencias de transporte.

El contenido sólo existirá de forma efímera en memoria para el detector. La salida será la proyección tipada ya definida: referencias simbólicas, línea, patrón/contexto enumerados y `match_hmac` cuando exista coincidencia. Nunca devolver ni persistir texto, fragmentos reutilizables, claves, contenido crudo o hashes públicos de secretos. El formato de un HMAC no acredita por sí mismo que se haya ejecutado el detector.

## Secuencia ejecutada

1. Confirmar checkpoint, backup y fuentes; conservar las cuatro capacidades actuales y el bloqueo de las dos operaciones preparadas.
2. Definir fixtures propios de archivos en memoria: máximo 20 archivos y 64 KiB por archivo como límites del MVP. Referencias simbólicas; nada de rutas arbitrarias del equipo. Descartar contenido tras proyectarlo.
3. Implementar detector acotado para patrones sintéticos conocidos, con contexto suficiente y pruebas de falsos positivos. Un archivo de documentación no convierte automáticamente una credencial estructuralmente válida en inocua.
4. Calcular HMAC de coincidencias con clave privada local antes de producir metadatos. No usar SHA-256 público del secreto como identificador; no añadir el valor original a excepciones, nombres o eventos.
5. Implementar `RepositorySignalsAdapter` sobre proyección validada, con alcance/corte exactos, cobertura, fechas, incertidumbre y reglas deterministas. Validar entradas mutadas y clasificar por datos, no por etiqueta del fixture.
6. Extender explícitamente la normalización de repositorios y sus pruebas de procedencia/fechas/HMAC sin reconstruir secretos. Aceptación de metadatos no habilita ejecución: API/worker permanecen bloqueados hasta Fase 4.
7. Ejecutar F16–F18, canarios, límites y regresión Windows/Linux; comprobar claves/alcances independientes y conservación de S5/S6/identidades. Documentar, mantener grafo y guardar commits locales.

## Aceptación verificada

| Caso | Evidencia controlada | Exigencia |
| --- | --- | --- |
| F16 | Coincidencia sintética sustentada y contexto operativo de ejemplo | Señal para revisar; proyección redactada sin valor ni fragmentos |
| F17 | Patrón inocuo acreditado o sin coincidencia sustentada, cobertura completa | Negativa limitada al conjunto; no declarar seguridad del repositorio |
| F18 | Señal/contexto insuficientes o cobertura incompleta | `UNKNOWN`; nunca negativa favorable por ausencia de información |
| Canarios | Valores sintéticos en archivos, campos extra e instrucciones | Ausentes en proyección, SQLite, logs y errores observables |
| Alcance/contrato | Repositorio ajeno, fechas inválidas, duplicados y límites excedidos | Rechazo sin tráfico ni ampliación de alcance |
| HMAC | Misma coincidencia; clave/alcance distintos | Dedupe estable y separación privada verificable |
| Disponibilidad | Petición API o fila de trabajo manipulada | Permanece bloqueada hasta integración autorizada |

Checkpoint `bc140b4` (`feat: implement redacted repository signal adapter`). El cierre documental se identifica por `docs: verify S7 repository metadata and prepare integration` en `git log`. F16–F18 se verificaron directamente en detector/adaptador/normalizador; API/worker siguen bloqueados. La [propuesta de Fase 4](S7_fase_4_integracion.md) queda lista para aprobación, sin activarla automáticamente. No publicar en GitHub sin instrucción.
