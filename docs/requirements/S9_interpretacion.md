# S9 — catálogo de interpretación v1

Implementado el 22/10/2026 en `assessment_contracts.INTERPRETATIONS`. Es un vocabulario validado, no un extractor, un clasificador estadístico ni una rúbrica de severidad. Ninguno de estos códigos afirma la situación actual del recurso. Su integración sobre evidencia verificada queda para F5.

## Códigos cerrados

| Código | Capacidad | Conclusión existente | Clasificación |
| --- | --- | --- | --- |
| ASSET_ASSOCIATION | asset_correlation | FOUND | INFORMATIONAL |
| ASSET_NO_CORROBORATION | asset_correlation | NO_SIGNAL | INFORMATIONAL |
| ASSET_UNCERTAIN | asset_correlation | UNKNOWN | UNCERTAIN |
| CT_HISTORICAL_SIGNAL | certificates_ct | FOUND | INFORMATIONAL |
| CT_NO_HISTORICAL_SIGNAL | certificates_ct | NO_SIGNAL | INFORMATIONAL |
| CT_UNCERTAIN | certificates_ct | UNKNOWN | UNCERTAIN |
| MAIL_RECORD_SIGNAL | email_posture | FOUND | REVIEWABLE |
| MAIL_NO_SUPPORTED_SIGNAL | email_posture | NO_SIGNAL | INFORMATIONAL |
| MAIL_UNCERTAIN | email_posture | UNKNOWN | UNCERTAIN |
| SERVICE_INDEX_SIGNAL | indexed_services | FOUND | REVIEWABLE |
| SERVICE_NO_INDEXED_SIGNAL | indexed_services | NO_SIGNAL | INFORMATIONAL |
| SERVICE_UNCERTAIN | indexed_services | UNKNOWN | UNCERTAIN |
| IDENTITY_REPORTED_EXPOSURE | identity_exposure | FOUND | REVIEWABLE |
| IDENTITY_NO_SUPPORTED_SIGNAL | identity_exposure | NO_SIGNAL | INFORMATIONAL |
| IDENTITY_UNCERTAIN | identity_exposure | UNKNOWN | UNCERTAIN |
| REPOSITORY_REDACTED_SIGNAL | repository_signals | FOUND | REVIEWABLE |
| REPOSITORY_NO_SUPPORTED_SIGNAL | repository_signals | NO_SIGNAL | INFORMATIONAL |
| REPOSITORY_UNCERTAIN | repository_signals | UNKNOWN | UNCERTAIN |

REVIEWABLE significa que la observación puede merecer revisión, no que tenga severidad/exposición determinadas o prioridad calculable. INFORMATIONAL y UNCERTAIN nunca pueden llevar prioridad técnica. NO_SIGNAL conserva su alcance al snapshot y cobertura; no significa seguridad.

## Campos que deberá verificar la integración

| Fuente normalizada actual | Justificación y límites |
| --- | --- |
| Descubrimiento | Result.status/reason CORROBORATED, NO_CORROBORATION, INCOMPLETE o STALE_OR_CONFLICT; matched_assets/observation_dates y envelope exacto. El resumen no conserva toda la asociación cruda: no inventar observaciones atómicas o independencia. Asociación corroborada no es vulnerabilidad ni amplía permisos. |
| Certificados/CT | Result.status/reason HISTORICAL_EXPIRY, NO_HISTORICAL_SIGNAL o incertidumbre; certificate_expiries/observation_dates y fuente CT. Describe información histórica, no conexión TLS actual; la señal queda informativa. |
| Correo | details.checks: kind/status/reason/coverage/observed_at y metadatos permitidos. Verificar también cobertura agregada y scope EXACT_RECORD_ONLY. Un motivo de revisión no prueba suplantación real, éxito de ataque ni postura global del dominio. |
| Servicios | details.services: status/reason/observed_at/source_record_id y campos tipados de servicio/producto/versión; cobertura y catálogo. El índice no demuestra puerto abierto ahora ni vulnerabilidad por versión. |
| Identidad | details.observations: exposure_reported/categories/observed_at/source_record_id; coverage, identidad exacta y proyección verificada. Conflictos o cobertura insuficiente no se borran. No contiene contraseña ni demuestra compromiso actual. |
| Repositorio | details.observations: pattern/context/file_ref/line/observed_at y HMAC del detector cuando proceda; cobertura y repositorio exacto. La huella no se publica como hash de una credencial. DOCUMENTATION_EXAMPLE no se convierte en exposición; no se persiste el contenido original. |

Para los seis grupos se comprueban recurso, operación, procedencia, versión, fechas, HMAC/proyección y vigencia antes de construir hallazgos desde datos persistidos. La mera aceptación de un modelo Pydantic no hace ninguna de estas verificaciones de autenticidad. Los campos vacíos o insuficientes no se rellenan con inferencias del proveedor.

## Identidad, referencias y componentes

`Reference` permite un localizador individual o guiado, operación/recurso compatibles con catálogo, ordinal guiado 0–3, índice atómico opcional 0–19, fechas UTC y digest de entrada normalizada segura. Un localizador repetido se rechaza aunque cambie su digest, observación o vencimiento. Índices no crean observaciones inexistentes; su resolución real corresponde a F5.

`finding_id` calcula SHA-256 de versión/recurso/capacidad/código y proyecciones de referencias ordenadas. Excluye job_id, kind, ordinal y vencimiento para no depender de UUID de ejecución, orden del plan o retención. Distingue observaciones mediante índice/digest/fecha. No es sello de integridad, deduplicación HMAC ni hash de secretos. El digest de entrada tampoco admite material crudo: la integración deberá producirlo de una proyección segura y excluir variaciones de ingesta que no cambien la afirmación.

`Components` admite C/S/E/P en [0,1] finitas, sin coerción de strings o booleanos; null significa desconocido y cero es un valor presente. Un número requiere perfil `s9-experimental-v1`; una ausencia requiere motivo cerrado. P exige C/S/E completos. El contrato no calcula ni comprueba C×S×E: eso corresponde al motor futuro, no se atribuye calibración a fixtures de valores construidos. `business_criticality` sólo admite null.

`Assessment` identifica trabajo/recurso/operación/modo y reference_at; hasta 80 hallazgos únicos y hasta cuatro referencias por hallazgo. Rechaza referencias ajenas, ordinal que no coincide con el plan actual, fechas futuras y referencias vencidas. Retención no es frescura: el contrato no inventa ventanas de actualidad.

CALCULABLE requiere al menos un hallazgo con P; los otros estados no admiten P. NOT_APPLICABLE exige observaciones informativas no vacías; UNAVAILABLE exige lista vacía. INSUFFICIENT_INFORMATION puede conservar observaciones parciales sin prioridad. Todos mantienen synthetic=true, current_posture=UNKNOWN y B desconocida. Los contratos son preparatorios, no están conectados al producto.
