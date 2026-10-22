# S9 Fase 1 — contratos de hallazgos y evaluación

Propuesta preparada el 22/10/2026, autorizada mediante «Fase 1» e implementada ese día. **Verificada; Fase 2 pendiente de aprobación.** Depende de [F0](../evidence/S9_fase_0_2026-10-22.md) y sigue el [plan S9](S9_plan_desarrollo.md). Los criterios propuestos se conservan abajo; [acta de resultados](../evidence/S9_fase_1_2026-10-22.md).

## Incremento propuesto

Crear `backend/src/ixtli/assessment_contracts.py`, `tests/test_s9_contracts.py` y catálogo de interpretación documental `docs/requirements/S9_interpretacion.md`. Reutilizar Pydantic instalado y validadores de fechas existentes, sin nuevas dependencias. No modificar `adapters.Result`, salidas firmadas ni modelos de entrada de evidencia actuales.

Contrato propuesto `assessment-synthetic-v1`, con `extra='forbid'`, valores numéricos finitos/estrictos, `synthetic=true`, `current_posture=UNKNOWN` y `business_criticality=null`. Una confianza sobre una afirmación histórica no se renombra como confianza en el estado actual.

| Entidad | Contenido y regla |
| --- | --- |
| Reference | Trabajo, operación conocida, ordinal sólo para paso guiado, fecha observada, vencimiento y digest de entrada; no payload libre |
| Finding | ID estable dentro de la evaluación, recurso exacto, capacidad conocida, código de afirmación del catálogo, clasificación informativa/revisable/incierta y referencias acotadas |
| Components | C/S/E/P opcionales en [0,1], motivo codificado de ausencia y versión de perfil; B sólo null |
| Assessment | Trabajo/recurso/modo PASSIVE_PROD, versión, fecha de referencia, estado y hasta 80 hallazgos (cuatro pasos de hasta veinte observaciones) |

Estados de la evaluación: `CALCULABLE`, `INSUFFICIENT_INFORMATION`, `NOT_APPLICABLE`, `UNAVAILABLE`. Si no es calculable, P debe ser null; sin C/S/E completos, nunca P. Fase 1 sólo definirá estructura y coherencia, no generará componentes. Usar pruebas construidas explícitamente, sin afirmar que sus números son resultados del motor futuro.

Fechas UTC canónicas: observación no posterior a referencia; vencimiento posterior a referencia para una entrada utilizable. No reutilizar el vencimiento de retención como prueba de frescura de la observación. No aceptar NaN/infinito/bool como número, campos extra ni códigos/versiones desconocidos. Las referencias sintácticamente válidas todavía requieren verificación contra evidencia/HMAC/alcance en F5; los contratos no conceden autorización.

ID de hallazgo derivado de código/capacidad/recurso y referencias normalizadas, sin etiqueta de escenario, secretos, UUID aleatorio u orden de llegada. Limitar textos a códigos/enumeraciones y referenciar descripciones del catálogo; no admitir explicaciones arbitrarias del proveedor.

## Tabla de interpretación que debe concretar F1

| Capacidad | Interpretación permitida | Inferencia prohibida |
| --- | --- | --- |
| Descubrimiento | Asociación observada; normalmente informativa | Activo asociado = vulnerabilidad o permiso heredado |
| Certificados/CT | Señal/expiración en información histórica | TLS actual comprometido o certificado activo vencido |
| Correo | Observación tipada del registro y cobertura exactos | Entrega real fraudulenta, DMARC global o compromiso actual |
| Servicios indexados | Servicio/versión reportados en snapshot | Puerto abierto ahora, CVE o explotación confirmados |
| Identidades | Metadatos de exposición reportada y sus límites | Contraseña válida o cuenta actualmente comprometida |
| Repositorios | Patrón/contexto sintéticos redactados | Credencial real utilizable o acceso confirmado |

La tabla final enumerará códigos soportados y campos normalizados que los justifican, no asignará pesos, severidades o prioridades. Repositorios/identidades permanecen en recurso exacto. Datos antiguos/incompletos/contradictorios preservan incertidumbre. Un `NO_SIGNAL` no significa seguridad; un `FOUND` no establece por sí solo S/E.

## Pruebas y salida

- Modelos y referencias correctos para seis capacidades y resultados individual/guiado construidos como fixtures.
- Rechazo de ampliación de recurso entre hallazgo/evaluación, operaciones incompatibles, referencias duplicadas y ordinales mal formados.
- Estados/valores coherentes, null distinto de cero, fechas límite/futuras, NaN/infinito/bool, campos extra y versiones desconocidas.
- Tabla completa de interpretación; pruebas no dependen de HMAC real, red, DB o etiquetas futuras.
- Suite backend actual, 34 frontend y compilación sin regresiones; inspección de diff confirma ausencia de cambios API/worker/DB/UI.
- Acta, grafo y commit `feat: define versioned finding and assessment contracts`; F2 se prepara, no se ejecuta sin aprobación.

F1 no incorpora C estadística, PAVA, corpus de 360 casos, rúbricas numéricas, migración v7, endpoint, cambios de consentimiento ni pantalla nueva. Se preserva el producto 8080 y su comportamiento S8.

Salida realizada: contratos y 18 interpretaciones cerradas, 107 pruebas nuevas; 576 casos backend correctos en Windows y los mismos en Linux, 34 frontend, build Docker con caché y nueve tablas productivas intactas. [Catálogo implementado](S9_interpretacion.md). [Fase 2](S9_fase_2_corpus.md) preparada sin comenzar el corpus. Commit identificable por `feat: define versioned finding and assessment contracts`.
