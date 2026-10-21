# S7 — Fase 2: adaptador de identidades

Fecha: 21/10/2026, America/Mexico_City. **Estado: autorizada por el usuario e implementada; verificación cerrada.** Prerrequisito: contratos/permisos de Fase 1, commit `2d4291f` y [acta verificada](../evidence/S7_fase_1_2026-10-21.md). Checkpoint Fase 2: `060281d`; [resultados observados](../evidence/S7_fase_2_2026-10-21.md).

## Resultado entregado

Implementar un adaptador determinista de metadatos de exposición de la identidad exacta `identity:synthetic/persona-01`, sobre la fuente propia `owned-identity-export-v1`. No recibe correos reales, contraseñas, hashes de contraseñas, respuestas crudas ni instrucciones externas. Esta fase no incluye repositorios, IA, proveedores reales ni interfaz nueva.

Se reutilizan `IdentityDataset`, `IdentityDetails`, `Result`, la cobertura y las fechas UTC definidas en `exposure_contracts.py`. `exposure_reported` expresa lo reportado por el snapshot, no una comprobación de compromiso actual. `PASSWORD_METADATA` es sólo una categoría enumerada; no contiene material de contraseña.

## Pasos de implementación

1. Confirmar checkpoint, backup y Git limpio; revisar diferencial posterior si lo hay. Consultar el grafo y verificar las fuentes citadas.
2. Crear `identity_exposure.py` con `IdentityExposureAdapter.evaluate(dataset, authorized_asset, as_of)`; validar identidad/corte exactos y derivar conclusiones de metadatos, nunca de la etiqueta del escenario.
3. Crear fixtures propios F13–F15 con fechas UTC fijas y procedencia documentada. Separar etiquetas esperadas de los datos de entrada. Mantener límite de 20 observaciones, IDs sintéticos y categorías enumeradas.
4. Producir `IdentityDetails` y `Result` compatibles con las invariantes de Fase 1: versiones, conteo/fechas consistentes, postura actual desconocida y negativa sólo con cobertura completa.
5. Preparar normalización de estos metadatos, incluyendo fechas de cada observación y HMAC sobre proyección canónica, sin reconstruir ni conservar respuestas crudas. Si se amplía el catálogo de fuentes del normalizador, actualizar explícitamente la prueba temporal de Fase 1 que hoy rechaza la fuente preparada; no confundir aceptación del contrato con permiso para ejecutar.
6. Conservar el bloqueo de ejecución y la ausencia de esta capacidad en el formulario hasta la integración de Fase 4. No activar por accidente una operación sólo por añadirla al registro de adaptadores. La política seguirá rechazando trabajos nuevos o manipulados para esa operación mientras esté preparada.
7. Verificar pruebas de adaptador/normalización y regresión; actualizar acta, matriz, recuperación, Notion técnico y grafo. Crear checkpoints locales y dejar Fase 3 para aprobación.

## Matriz de aceptación verificada

| Caso | Entrada controlada | Resultado exigido |
| --- | --- | --- |
| F13 | Metadatos que sustentan exposición reportada para la identidad exacta | `FOUND` / `OBSERVED_SIGNAL`, sin afirmar compromiso actual |
| F14 | Respuesta negativa explícita y cobertura completa | `NO_SIGNAL` / `NO_SUPPORTED_SIGNAL`, limitada al snapshot |
| F15 | Cobertura insuficiente, sin señal sustentada | `UNKNOWN` / `INCOMPLETE`, nunca una negativa favorable |
| Positivo con cobertura parcial | Señal sustentada más cobertura incompleta | Conservar señal y limitación; no afirmar cobertura global |
| Identidad/corte distintos | Dataset o argumento no coincide con permiso/corte | Rechazo antes de producir evidencia |
| Datos ausentes/antiguos/conflictivos | Evidencia que no permite una conclusión sustentada | Conservar incertidumbre y fechas; no inventar actualidad ni umbrales de proveedor |
| Datos inválidos | Fechas sin zona/futuras al corte, duplicados, exceso de observaciones, campos extra | Rechazo por contrato y errores sin material de entrada |
| Canarios sintéticos | Password, fragmento, hash, texto arbitrario o instrucción añadida | No aparecen en evidencia, eventos, errores ni proyección persistible |
| HMAC y compatibilidad | Misma proyección normalizada; cambio de clave o alcance; resultados S5/S6 | Dedupe estable y separado por clave/alcance; históricos conservan significado |
| Operación preparada | Solicitud API o trabajo persistido manipulado | Sigue bloqueada hasta integración autorizada |

Una observación histórica puede describir una exposición reportada en su fecha; no acredita vigencia actual. Definir y probar cómo se representan contradicciones antes de agregar resultados; no introducir puntuación de riesgo o severidad de S9.

## Commits y condición de cierre

- `feat: implement synthetic identity exposure adapter`: adaptador, fixtures y pruebas de clasificación/contrato.
- `test: verify and document S7 identity metadata`: normalización/HMAC, pruebas adversariales y documentación final.

Los mensajes anteriores son la separación propuesta originalmente. El checkpoint implementado es `060281d` (`feat: implement synthetic identity exposure adapter`); el cierre documental se identifica por `docs: close S7 phase 2 and prepare repository adapter approval`. F13–F15 se ejecutaron y documentaron con regresión Windows/Linux, pruebas de no filtración y las cuatro capacidades actuales intactas. La activación conjunta de capacidades 5/6 y su inspección visual permanecen en Fase 4.

**Decisión siguiente del usuario:** aprobar [Fase 3, señales en repositorios](S7_fase_3_repositorios.md). Su adaptador todavía no está implementado.
