# S9 — requisitos de rúbrica y aplicabilidad v1

Implementado el 22/10/2026 en `priority.RUBRICS`, versión `rubric-requirements-v1`. **18 códigos y cero reglas numéricas habilitadas.** Esta tabla especifica información necesaria; no asigna coeficientes, bandas ni severidad real. [Acta F4](../evidence/S9_fase_4_2026-10-22.md).

| Código F1 | Aplicabilidad | Requisito S | Requisito E |
| --- | --- | --- | --- |
| ASSET_ASSOCIATION | Informativo | NOT_APPLICABLE | NOT_APPLICABLE |
| ASSET_NO_CORROBORATION | Informativo | NOT_APPLICABLE | NOT_APPLICABLE |
| ASSET_UNCERTAIN | Pendiente | RESOLVE_UNCERTAINTY | RESOLVE_UNCERTAINTY |
| CT_HISTORICAL_SIGNAL | Informativo | NOT_APPLICABLE | NOT_APPLICABLE |
| CT_NO_HISTORICAL_SIGNAL | Informativo | NOT_APPLICABLE | NOT_APPLICABLE |
| CT_UNCERTAIN | Pendiente | RESOLVE_UNCERTAINTY | RESOLVE_UNCERTAINTY |
| MAIL_RECORD_SIGNAL | Revisable | VERIFIED_MAIL_CONSEQUENCE | VERIFIED_MAIL_EXPOSURE |
| MAIL_NO_SUPPORTED_SIGNAL | Informativo | NOT_APPLICABLE | NOT_APPLICABLE |
| MAIL_UNCERTAIN | Pendiente | RESOLVE_UNCERTAINTY | RESOLVE_UNCERTAINTY |
| SERVICE_INDEX_SIGNAL | Revisable | VERIFIED_SERVICE_CONSEQUENCE | VERIFIED_SERVICE_EXPOSURE |
| SERVICE_NO_INDEXED_SIGNAL | Informativo | NOT_APPLICABLE | NOT_APPLICABLE |
| SERVICE_UNCERTAIN | Pendiente | RESOLVE_UNCERTAINTY | RESOLVE_UNCERTAINTY |
| IDENTITY_REPORTED_EXPOSURE | Revisable | VERIFIED_IDENTITY_CONSEQUENCE | VERIFIED_IDENTITY_EXPOSURE |
| IDENTITY_NO_SUPPORTED_SIGNAL | Informativo | NOT_APPLICABLE | NOT_APPLICABLE |
| IDENTITY_UNCERTAIN | Pendiente | RESOLVE_UNCERTAINTY | RESOLVE_UNCERTAINTY |
| REPOSITORY_REDACTED_SIGNAL | Revisable | VERIFIED_REPOSITORY_CONSEQUENCE | VERIFIED_REPOSITORY_EXPOSURE |
| REPOSITORY_NO_SUPPORTED_SIGNAL | Informativo | NOT_APPLICABLE | NOT_APPLICABLE |
| REPOSITORY_UNCERTAIN | Pendiente | RESOLVE_UNCERTAINTY | RESOLVE_UNCERTAINTY |

NOT_APPLICABLE no significa riesgo cero ni recurso seguro. RESOLVE_UNCERTAINTY exige resolver cobertura/antigüedad/conflicto mediante evidencia autorizada, sin cambiar modo o ampliar alcance. VERIFIED_* son requisitos pendientes, no pruebas de verificación ya realizadas.

## Qué falta para habilitar números

Correo: una observación de registro no demuestra daño o entrega de mensajes; servicio indexado: registro/versionado no confirma vulnerabilidad o acceso actual; identidad: exposición reportada no demuestra contraseña válida; repositorio: patrón redactado no acredita credencial usable. Para cada regla se necesita una consecuencia potencial definida y exposición observable sustentadas, método de normalización y evidencia de calibración/revisión del perfil. No se requiere ni autoriza obtener contraseñas, explotar o contactar activos para completar esas casillas.

No existe todavía un perfil numérico aceptado. `compose` no acepta uno proporcionado por un cliente o proveedor ni lo crea a partir de FOUND/C alta. C puede conservarse sólo si se recalcula con el perfil F3 confiable y una proyección consistente con recurso/capacidad/código/digest/fecha/vencimiento/referencias. Esa vinculación estructural no reemplaza HMAC/permiso: F5 deberá comprobarlos contra persistencia.

## Interfaces de F4

`compose(finding, reference_at, confidence_input, confidence_profile, rubric_profile)` revalida Finding y vigencia, descarta Components entrantes y devuelve componentes sin S/E/P, referencias y códigos. Perfil numérico ausente/inválido da `RUBRIC_PROFILE_NOT_AVAILABLE`/`RUBRIC_PROFILE_INVALID`; falta de C conserva su motivo (incluidos los dos estratos no soportados). Información => NOT_APPLICABLE; incertidumbre => INSUFFICIENT_INFORMATION. Components usa los motivos de ausencia del contrato F1, sin modificarlo. Valores externos aparentemente completos no se reutilizan.

`rank_assessment` revalida Assessment, comprueba que las entradas C pertenezcan a sus IDs y recompone desde cero. Devuelve informativos/pendientes, todos los códigos y referencias, sin recomendaciones calculadas porque no hay rúbrica habilitada. Conserva UNKNOWN y B=null; fechas o recursos/trabajos mezclados se rechazan con errores fijos, sin reflejar payload. No se anuncia CALCULABLE con P ajena.

`product`, `decimal_unit`, `ArithmeticVector`, `arithmetic_trial` y `sensitivity_trial` son herramientas del ensayo aritmético. Fraction valida [0,1]; el adaptador decimal rechaza bool/strings/no finitos. Trial devuelve marcador CONSTRUCTED_ARITHMETIC_ONLY, prioridades racionales, orden/Top 3/empates; no Findings ni evidencia. Desempate por ID ascendente, sin redondear. Sensibilidad cambia una dimensión de un vector a la vez por 19/20 y 21/20 y limita a uno. No ajusta el método después de observar inversiones.

Separación deliberada: el ensayo puede producir 3/32 para C=1/2, S=3/4, E=1/4 y ordenar cuatro vectores; la composición de hallazgos puede y debe seguir sin P. Probar aritmética no valida el significado de S/E ni el producto como método de riesgo. Bandas y uso productivo permanecen bloqueados.
