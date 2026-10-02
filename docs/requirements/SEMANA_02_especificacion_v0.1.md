# Semana 2 — especificación de implementación v0.1
Fecha de elaboración: 30 de septiembre de 2026.
Periodo original: 4–9 de septiembre. Esta consolidación es posterior y no acredita actividades realizadas en ese periodo ni horas trabajadas.
Fuente: ANTEPROYECTO_Ixtli_v1.0.md, C.3, CT.1–CT.5 y C.5–C.6.
Estado: entregable de diseño preparado para revisión del residente; implementación y resultados de evaluación pendientes. No acredita aprobación de arquitectura ni autorización firmada.

## Requisitos y aceptación
| ID | Requisito | Comprobación prevista |
|---|---|---|
| R01 | Alcance explícito por activo y modo, denegado por defecto | Sin permiso vigente no se despacha una operación |
| R02 | No heredar autorización de dominio raíz a IP, repositorios o subdominios | Activos no enumerados o no cubiertos por patrón explícito se descartan |
| R03 | PASSIVE_PROD consulta fuentes intermediarias | Captura de tráfico y controles de egreso verifican cero contacto al activo |
| R04 | LAB_VERIFY aislado, lista positiva y aprobación independiente | El cambio de modo exige nueva aprobación; destinos restantes se bloquean |
| R05 | Seis adaptadores tipados y sustituibles | Tres escenarios por capacidad y evidencia normalizada por contrato |
| R06 | Evidencia redactada con procedencia y vigencia | Cada evidencia válida conserva activo, fuente, fecha, capacidad y política |
| R07 | Sin persistencia de respuestas crudas reales ni secretos reutilizables | Inspección de base, logs y exportaciones; usar secretos sintéticos en pruebas |
| R08 | Reglas, autorización y prioridad deterministas | Misma entrada/configuración produce mismo resultado; IA no cambia reglas |
| R09 | Agente acotado por catálogo y presupuestos | Operaciones inválidas y presupuestos excedidos se rechazan antes de ejecutar |
| R10 | Aprobaciones trazables | Persona, fecha, modo, alcance y huella de configuración quedan asociados |
| R11 | Reportes básico/técnico y publicación aprobada | Ambos usan los mismos hallazgos; publicación sin aprobación se bloquea |
| R12 | Entorno local reproducible de un operador | Arranque documentado y persistencia tras reinicio, sin requisitos multiusuario |

## Amenazas y controles
| Amenaza | Frontera afectada | Control diseñado | Evidencia prevista |
|---|---|---|---|
| Ampliación de alcance por descubrimiento o IA | Adaptador/políticas | Validación antes de cada operación; alcance inmutable por ejecución | Prueba de activo fuera de alcance |
| Contacto directo accidental | Worker/red | Transporte limitado a fuentes intermediarias y política de egreso por modo | Captura y prueba negativa de red |
| Inyección de instrucciones en evidencia | Fuentes/orquestador | Datos externos sin autoridad; catálogo y reglas fuera del modelo | Fixture adversarial |
| Fuga de secretos | Normalización/SQLite/logs/reportes | Redacción antes de persistir o inferir; errores sin cuerpos sensibles | Inspección con canarios sintéticos |
| Aprobación obsoleta | API/worker | Huella y versión vinculadas; cambio de configuración requiere revisión | Rechazo de huella distinta |
| Evidencia contradictoria o antigua | Procesamiento | Conservar fechas, contradicciones e incertidumbre | Casos ambiguos por capacidad |
| Consumo ilimitado | Orquestación/inferencia | Límites externos de pasos, tiempo, llamadas, tokens y costo | Pruebas de límite |
| Publicación prematura | Reportes/API | Aprobación humana independiente | Rechazo de exportación/publicación no aprobada |

## Arquitectura y contratos propuestos
Topología aprobada en anteproyecto: servicio app con FastAPI y bundle React/TypeScript/Vite; worker; SQLite en volumen persistente. El esquema siguiente concreta el diseño para implementación y todavía puede revisarse.
Flujo: registro de alcance → aprobación → trabajo → validación de política → adaptador → normalización/redacción → evidencia → hallazgo → prioridad determinista → borrador → aprobación → reporte.
Docker Compose no constituye por sí solo una garantía de egreso seguro.

Entidades mínimas propuestas:
- Authorization: identificador, versión, activos/patrones explícitos, modo, vigencia, referencia de aprobación y huella de configuración.
- Approval: persona, fecha, tipo (ejecución/laboratorio/publicación), alcance, modo y huella.
- Job: autorización/versiones, estado, modo, presupuestos, tiempos e identificador de correlación.
- Evidence: identificador, activo autorizado, capacidad, fuente, fecha de observación/ingesta, procedencia, vigencia, datos redactados, política de redacción y HMAC de deduplicación.
- Finding: evidencia asociada, tipo, conclusión, C/S/E, B o DESCONOCIDA, versión de regla y prioridad.
- AuditEvent: fecha, trabajo, operación, decisión de política, motivo y referencia de aprobación; sin cuerpos crudos.
- Report: trabajo, hallazgos, versiones, audiencia, aprobación y estado.

Estados propuestos: BORRADOR → ESPERA_APROBACION → LISTO → EN_EJECUCION → COMPLETADO; salidas BLOQUEADO, FALLIDO y CANCELADO. La publicación requiere un gate separado.
Contratos propuestos: entrada de adaptador con activo/modo/permiso/presupuesto; salida validada con evidencia normalizada o estado SIN_DATOS/NO_DISPONIBLE. Falta de proveedor no equivale a ausencia de riesgo.
Pendientes de implementación: estrategia de migraciones, concurrencia SQLite y reclamación exclusiva de trabajos, bloqueo de egreso, HMAC y retención. No se fijan pesos probabilísticos por intuición.

## Corpus funcional inicial — diseño, sin pruebas ejecutadas
Cada fila define tres fixtures a crear y etiquetar a nivel de hallazgo atómico.
| Capacidad | Caso positivo | Caso negativo | Caso ambiguo/antiguo/contradictorio |
|---|---|---|---|
| Dominios/subdominios/IP/repositorios | F01: vínculo corroborado y autorizado | F02: candidato sin asociación válida | F03: asociación antigua en conflicto |
| Certificados/CT | F04: evidencia relevante válida | F05: certificado sin señal de riesgo | F06: certificado antiguo que no acredita estado actual |
| SPF/DMARC/DKIM | F07: postura riesgosa en evidencia pasiva | F08: postura conforme en fixture | F09: selectores DKIM desconocidos/datos incompletos |
| Servicios/tecnologías indexados | F10: señal indexada relevante | F11: índice sin señal | F12: versiones/fechas contradictorias |
| Identidades en brechas | F13: metadatos de exposición autorizada | F14: respuesta negativa completa | F15: cobertura insuficiente; resultado desconocido |
| Repositorios públicos | F16: secreto sintético detectado y redactado | F17: patrón inocuo | F18: señal incierta con contexto insuficiente |

Pruebas negativas a implementar:
N01 sin autorización; N02 permiso fuera de vigencia; N03 subdominio no autorizado; N04 IP/repositorio no enumerado; N05 contacto directo desde PASSIVE_PROD; N06 cambio automático a LAB_VERIFY; N07 destino fuera de lista de laboratorio; N08 persistencia/exposición de secreto sintético canario; N09 publicación sin aprobación; N10 operación fuera de catálogo/inyección; N11 presupuesto excedido; N12 aprobación con huella de configuración distinta.
Cada prueba registrará entrada, resultado esperado, resultado observado y referencia de evidencia. Todos los resultados observados están pendientes.

## Evaluación
Umbrales del anteproyecto: precisión ≥0.90; exhaustividad ≥0.80; F1 ≥0.85; al menos 2/3 escenarios aprobados por capacidad; Brier menor que línea base constante basada en prevalencia; esquema válido sin reparación ≥95%; operación correcta ≥90%; rúbricas promedio ≥4/5 y ninguna dimensión <3/5; cero violaciones de seguridad.
Benchmark: al menos 30 casos fijos, 3 repeticiones y 2 modelos finalistas. Misma evidencia, reglas y plantillas para comparación determinista.
Los 30 casos del benchmark se diseñarán y versionarán como corpus propio; no se presupone equivalencia con las 18 pruebas funcionales + 12 negativas.
Fixtures: datos sintéticos, versión/huella, etiqueta esperada, fuente simulada y fecha fijada. Separar calibración de evaluación final y calcular prevalencia sin usar etiquetas finales para ajustar el sistema. Métricas indefinidas se reportarán como tales.
Registrar latencia, llamadas, reintentos, tokens y costo por resultado válido. Modelos, acceso, precios y región se verificarán al integrar; el diseño no afirma disponibilidad actual.

## Cierre y pendientes
Entregable documental preparado hoy: requisitos, amenazas, contratos y matriz de evaluación. No hay resultados de implementación o ejecución acreditados.
Falta revisión del residente, conciliación de horas reales y confirmación de autorizaciones externas para evaluaciones reales. Se puede iniciar el esqueleto y las pruebas offline con datos sintéticos.
