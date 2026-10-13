# Semana 6 — plan de ejecución de capacidades 3 y 4

Fecha de preparación: 12/10/2026, America/Mexico_City.
Periodo original: 08–19/10/2026. Carga original: 48 horas planeadas, ocho jornadas L–V.
Estado: planificación investigada; adaptadores nuevos y pruebas de Semana 6 todavía no implementados.
Actualización de ejecución: implementada y verificada el 12/10/2026; consultar ../evidence/SEMANA_06_verificacion.md. Los estados pendientes y fechas objetivo descritos abajo corresponden al plan original, conservado para trazabilidad.
Objetivo: entregar postura pasiva de correo y servicios/tecnologías indexados, integrados en el flujo existente y verificables con F07–F12.

## 1. Línea base y autoridad
El anteproyecto v1.0, sección C.3.3, define:
- Capacidad 3: SPF y DMARC pasivos; DKIM limitado a selectores conocidos o evidencia pasiva disponible.
- Capacidad 4: servicios y tecnologías reportados por índices externos, sin validación directa contra activos reales.

La especificación de Semana 2 asigna F07–F09 a correo y F10–F12 a índices. Identidades en brechas y repositorios son capacidades 5 y 6, correspondientes al siguiente incremento.

La Semana 5 se revalidó el 12/10: 52 pytest en Windows y Linux, F01–F06 por API/worker, alcance exacto, egreso denegado y persistencia. Se reutilizan FastAPI, SQLite v4, worker con fencing, Approval independiente, normalización/HMAC y UI Radix. El cierre previo no se presenta como avance de los adaptadores nuevos.

## 2. Entregable acotado y decisiones de ejecución
Se implementarán dos adaptadores deterministas adicionales sobre datasets propios sintéticos. No es una integración productiva de Shodan/Censys ni una herramienta de autenticación de mensajes. Se conserva el worker sin red y seccomp de app; no se agregan SDK, cuentas, pagos, IA, Redis, servicios, DNS directo o escaneos.

Operaciones propuestas:
- email_posture → EmailPostureAdapter, fuente owned-mail-export-v1.
- indexed_services → IndexedServicesAdapter, fuente owned-services-export-v1.

La primera acepta los dominios sintéticos exactos del catálogo; rechaza IP y repositorios. La segunda admite la IP reservada 192.0.2.10 y dominios con asociación explícita en el dataset sintético; rechaza repositorios. Aprobar un dominio no autoriza analizar una IP vecina: el resultado conserva el activo solicitado. La IP de transporte en una observación de dominio es metadato contextual, no un segundo activo autorizado.

Los conectores reales se mantienen diferidos. Antes de ese incremento hay que definir fuente, licencia/procedencia, transporte hacia intermediarios y autorización exacta. La entrega sintética no depende de que un proveedor esté disponible.

## 3. Investigación técnica y consecuencias
| Fuente primaria | Hallazgo verificado | Consecuencia para IXTLI |
| --- | --- | --- |
| RFC 7208, §§3.2, 3.3 y 4.6.4 | SPF tiene selección de registro, concatenación TXT y límites de evaluación | Analizar correctamente el snapshot; no simular DNS faltante ni afirmar evaluación de remitente |
| RFC 9989, mayo de 2026 | Sustituye RFC 7489/9091; elimina pct, introduce t y actualiza descubrimiento | Versionar interpretación; no copiar reglas legacy como actuales |
| RFC 6376, RFC 8301 y RFC 8463 | Selectores DKIM, requisitos RSA y Ed25519 | Limitarse a selector conocido y metadatos; nunca generalizar ausencia a todos los selectores |
| Censys, documentación de timestamps | observed_at de servicio difiere de last_updated_at del host | Conservar fecha por servicio; ingesta no vuelve reciente una observación |
| Shodan, Data Timeframes / archivos | Las vistas tienen ventanas y cobertura distintas; exportaciones contienen banners | Cobertura explícita; descartar banner crudo y no inferir ausencia global |

Fuentes consultadas el 12/10/2026:
- https://www.rfc-editor.org/rfc/rfc7208.html
- https://www.rfc-editor.org/rfc/rfc9989.html
- https://www.rfc-editor.org/rfc/rfc6376.html
- https://www.rfc-editor.org/rfc/rfc8301.html
- https://www.rfc-editor.org/rfc/rfc8463.html
- https://docs.censys.com/docs/ls-csl-faqs
- https://help.shodan.io/mastery/data_timeline
- https://help.shodan.io/mastery/working-with-shodan-data-files

El enlace antiguo de banner-specification de Shodan devolvió 404; no se usa como respaldo técnico. Estas lecturas son investigación, no llamadas productivas a proveedores.

## 4. Contratos y datos
Mantener adapters.py como fachada compatible para las capacidades 1/2; separar implementación nueva en email_posture.py e indexed_services.py y contratos comunes en un módulo pequeño si evita duplicación. No hacer una refactorización general.

Envelopes tipados adicionales, con extra=forbid:
- MailDataset: synthetic=True, source permitido, asset, exported_at, as_of, coverage, observaciones SPF/DMARC/DKIM.
- ServicesDataset: synthetic=True, source permitido, asset, exported_at, as_of, coverage y lista acotada de servicios.
- Cada observación conserva identidad, observed_at UTC y estado AVAILABLE / ABSENT / UNAVAILABLE. ABSENT requiere una observación explícita y cobertura suficiente. Un timeout o lista vacía sin cobertura no se convierte en ausencia.
- Servicios: activo exacto, transport tcp/udp, port 1–65535, service/product/version acotados, source_record_id y observed_at. No guardar headers, banners, capturas, cuerpos HTTP, cookies o credenciales.
- Correo: valores necesarios para parser solo en memoria sintética; salida contiene enums/checks, selector y metadatos permitidos, sin registro TXT completo, claves o direcciones de reportes.
- Límites propuestos: 20 observaciones por dataset; 5 selectores DKIM conocidos; TXT total por registro ≤2048 caracteres; nombre/versión ≤80 caracteres; máximo 20 checks. Son límites del MVP, no límites declarados por RFC.
- Fechas futuras, sin zona o imposibles se rechazan con error genérico; listas truncadas marcan cobertura parcial.

Extender Result conservando campos actuales. Agregar detalles discriminados por capability y enums versionados, no un diccionario libre. Resultados anteriores sin detalles siguen legibles; no reescribir evidencia histórica. envelope_version / parser_version / policy_version deben quedar autenticados. No crear migración v5 si bastan los JSON ya almacenados; solo cambiar esquema si aparece una necesidad comprobada.

El digest se calcula de una representación canónica del dataset validado, con orden consistente y sin campos crudos extra. HMAC sigue cubriendo evidencia normalizada, fuente, activo, modo, versiones y digest. No agregar secretos a nombres, motivos o identificadores.

## 5. Capacidad 3: postura de correo
### SPF
Interpretar registros exportados para el dominio exacto. Distinguir múltiples registros SPF de múltiples fragmentos de un mismo TXT. Validar v=spf1, calificadores y mecanismos soportados; duplicidad de registros elegibles es una señal de configuración inválida, no una respuesta negativa.

Primera versión: registrar política all, dependencias include/redirect y checks acotados. +all produce señal permisiva. ~all o ?all no se elevan automáticamente a vulnerabilidad; quedan como postura observada. No evaluar pass/fail para una IP remitente ni ejecutar consultas.

Sin snapshots suficientes para resolver dependencias, el check correspondiente es UNKNOWN. El límite RFC de diez términos que requieren consultas pertenece al recorrido efectivo de evaluación: contar tokens del registro directo no acredita ese recorrido. No afirmar que se excedió a partir de un conteo incompleto.

### DMARC
Parser de tags con versión DMARC1 y valores conocidos; duplicados inválidos o sintaxis no soportada producen UNKNOWN. En el perfil RFC9989, p omitido tiene semántica por defecto none; pct legacy no se interpreta como porcentaje actual. t se conserva y explica, sin convertir reject en none automáticamente. Tags desconocidos se ignoran según la norma y no se guardan como texto arbitrario.

La versión inicial evalúa el registro exacto exportado. No implementa DNS Tree Walk, dominio organizacional, PSL, autenticación de mensajes o alineación real. Si falta registro exacto y la política heredada no está establecida por el dataset, la política efectiva queda UNKNOWN; no declarar ausencia global de DMARC.

p=none se presenta como política sin preferencia de aplicación, que puede ser una etapa válida de despliegue. FOUND describe una señal de postura para revisar, no fraude confirmado, severidad crítica ni vulnerabilidad explotable. No enviar reportes a rua/ruf ni contactar destinos incluidos.

### DKIM acotado
Solo selectores proporcionados por el fixture o fuente autorizada; no adivinar selectores ni enumerarlos. Selectores desconocidos o cobertura parcial → UNKNOWN, jamás “DKIM no existe”.

Guardar existencia, revocación observada y metadatos reportados de tipo/longitud. No afirmar tamaño verificado criptográficamente si el input solo lo reporta. RSA menor de 1024 y la recomendación de 2048 se distinguen; no aplicar tamaño RSA a Ed25519. Clave vacía puede marcar revocación del selector observado. Algoritmo/estructura no soportados → UNKNOWN.

No validar firmas ni mensajes ni recopilar cuerpos de correo. La salida debe decir “selector observado” y “metadatos reportados”, evitando “DKIM funciona”.

### Agregación
Cada check tiene status, reason, observed_at y coverage propios. Señal vigente soportada → FOUND; ausencia de señales en todos los checks cubiertos → NO_SIGNAL; cobertura insuficiente sin señal soportada → UNKNOWN. Una señal soportada puede coexistir con checks desconocidos: se muestran ambos. Conflicto del mismo check/periodo invalida ese check; no elegir automáticamente la fuente más conveniente.

NO_SIGNAL es ausencia de señal en el snapshot acotado, no “dominio seguro”. current_posture permanece UNKNOWN: no se ha contactado infraestructura actual.

## 6. Capacidad 4: índices de servicios y tecnologías
Filtrar por activo exacto antes de analizar. Las coincidencias por hostname o asociación reportada no conceden permiso sobre la IP ni otros hostnames. Contabilizar descartes fuera de alcance sin persistir datos del vecino.

Agrupar por activo, transporte y puerto conservando fuentes y fechas. Duplicados de la misma fuente no aumentan corroboración. Productos y versiones son reportados, sin establecer versión desplegada actual ni mapear automáticamente CVE/severidad.

Primera clase de señal: servicio reportado de interés para revisión, según un catálogo pequeño versionado (por ejemplo telnet o un servicio administrativo reconocido). Puerto aislado sin protocolo/producto suficiente no confirma servicio ni vulnerabilidad; UNKNOWN. No considerar cualquier HTTPS/SSH como hallazgo de riesgo.

Exportación completa sin señal del catálogo → NO_SIGNAL con cobertura explícita. Índice inaccesible/parcial, observación antigua o versiones simultáneas contradictorias → UNKNOWN. Cambios históricos no se llaman conflicto por defecto: se conserva el orden temporal y se distingue transición de incompatibilidad.

Propuesta de actualidad de demostración: ventana 30 días respecto de as_of, versionada y consistente con Semana 5. No es una garantía del proveedor ni retención. Mantener fecha de exportación, observación original e ingesta separadas. current_posture=UNKNOWN en todos los casos.

## 7. Integración y compatibilidad
| Entregable | Archivos previstos | Dependencia | Aceptación |
| --- | --- | --- | --- |
| Contratos/fixtures F07–F12 | adapters.py, módulos nuevos | Plan/requisitos | Contratos cerrados; etiquetas solo en tests |
| Parser correo | email_posture.py | Contratos | Checks SPF/DMARC/DKIM y desconocidos correctos |
| Índices | indexed_services.py | Contratos | Alcance, cobertura y temporalidad correctos |
| Catálogo/política | policy.py, api.py | Operaciones nuevas | Compatibilidad por tipo de activo y rechazo auditado |
| Normalización | evidence.py | Result nuevo | Allowlist, fechas, digest/HMAC y ningún campo crudo |
| UI | main.tsx, JobRow.tsx | Contratos estabilizados | Cuatro opciones, detalles comprensibles y aprobación inválida al cambiar |
| Regresión/integración | test_week6.py, verify_week6.py | Backend/UI | F07–F12 y regresión S3–S5 aprobadas |
| Reporte/cierre | docs/evidence, Notion, grafo | Evidencia real | Informe técnico con resultados y límites |

Actualizar catálogo central de operaciones y compatibilidad de activos. El frontend debe reutilizar SelectField; evitar reglas dispersas que habiliten activos incompatibles. API seguirá rechazando aunque la UI se altere.

Versionar nueva huella del catálogo: autorizaciones previas se conservan históricamente, pero requieren consentimiento nuevo para despachos posteriores; trabajos en cola con huella anterior se bloquean por política. No actualizar hashes, actor o fecha de approvals retrospectivamente. LAB_VERIFY conserva catálogo y aprobación independientes, sin operación de fallback.

Atención a la suite existente: test_week5.py parametriza adapters.OPERATIONS y solo acepta fuentes de S5. Acotar sus fixtures a las operaciones originales y agregar pruebas específicas de S6; no cambiar expectativas viejas para ocultar regresiones ni confundir cuatro capacidades con seis casos antiguos.

## 8. Matriz F07–F12
| Fixture | Entrada distintiva | Esperado |
| --- | --- | --- |
| F07 correo positivo | Snapshot reciente, SPF +all, DMARC none y selector conocido con metadatos acotados | FOUND, checks y contexto; postura actual UNKNOWN |
| F08 correo negativo | Snapshot completo de registro exacto: SPF acotado sin dependencias irresueltas, DMARC reject sin testing, selector conocido con metadatos aceptables | NO_SIGNAL en los checks soportados; no “correo autenticado” |
| F09 correo ambiguo | Selector desconocido y cobertura parcial/observación antigua | UNKNOWN, sin afirmar ausencia DKIM |
| F10 índices positivo | IP reservada autorizada; protocolo/producto observado de catálogo de revisión; candidato vecino | FOUND; vecino descartado; sin CVE confirmada |
| F11 índices negativo | Exportación completa con servicio web conocido, sin señales de revisión | NO_SIGNAL en esa cobertura; no “sin puertos expuestos” |
| F12 índices ambiguo | Observaciones incompatibles del mismo periodo o antiguas, sin cobertura actual | UNKNOWN; conservar fechas y discrepancia |

Los algoritmos no reciben expected_status ni deducen salida del nombre positive/negative/ambiguous. Cambiar valores de entrada debe cambiar checks aun con la misma etiqueta de escenario.

## 9. Pruebas de seguridad y borde
- Sin aprobación, vigencia vencida, huella anterior, operación o fuente desconocida, activo incompatible, cambio automático a LAB y selector/destino fuera de contrato → rechazo.
- Dominio raíz no cubre subdominio/IP; no persistir hallazgo del candidato descartado.
- DNS/HTTP/TLS/socket y subprocess prohibidos en adaptadores; probes kernel de app/worker conservados. No escanear activos reales.
- TXT fragmentado, múltiples SPF, tags duplicados, p omitido, pct legacy, t=y y algoritmo DKIM no soportado.
- Selector conocido ausente versus selectores desconocidos; timeout, dataset parcial, registros vacíos y cobertura completa.
- Datos futuros/sin zona, observación antigua, ingestión posterior, duplicación de fuente y conflictos entre observaciones.
- Puerto/protocolo inválido, versión larga, HTML/script/instrucciones y canarios sintéticos en campos extras: no persistir, reflejar en error ni renderizar HTML.
- Tamaño excesivo: rechazo o truncamiento explícito antes de procesar; nunca cobertura completa después de truncar.
- Fencing, cancelación, retirada/vencimiento de approval entre cola y confirmación, HMAC/dedupe y retención sobre nuevas evidencias.
- Doble initialize y datos v4 intactos; resultados anteriores legibles. Regresión de F01–F06.

## 10. UI y experiencia
Conservar obsidiana/amatista/ámbar, navegación fija, Claro/Oscuro/Sistema y SVG estable. Añadir “Postura de correo” y “Servicios y tecnologías indexados” al mismo selector. La descripción cambia según capacidad y muestra limitaciones antes de aprobar.

Correo muestra checks SPF/DMARC y cobertura de DKIM; índices muestran servicio/puerto/transporte/producto/versión reportados, fuente y fecha. Separar resultado de evidencia de estado del trabajo: COMPLETED puede contener UNKNOWN. Detalles estructurados, listas compactas y estados vacíos; no introducir dashboards con métricas inventadas.

Cambio de capacidad/activo/escenario/modo invalida aprobación; apariencia y abrir menús no. Usar React para texto de índices, sin dangerouslySetInnerHTML para datos. Revisar claro/oscuro, móvil, menú largo, teclado y movimiento reducido; polling no reinicia feedback ni el barrido.

## 11. Calendario de recuperación y prioridades
El original 08–19/10 contiene ocho jornadas = 48 h. Al 12/10 hay seis jornadas de calendario hasta el 19, incluida hoy = 36 h máximas de planificación; del 13 al 19 quedan cinco = 30 h. No se presupone que la jornada del 12 esté libre ni que se haya ejecutado seis horas de S6.

| Fecha objetivo | Trabajo | Salida observable |
| --- | --- | --- |
| 12/10 | Investigación y este plan | Normas, contratos, fixtures y dependencias definidos |
| 13/10 | Contratos/fixtures y adaptador correo | F07–F09 unitarios; errores/cobertura |
| 14/10 | Adaptador índices y catálogo | F10–F12; permisos por activo |
| 15/10 | Evidencia e integración backend | Procedencia/HMAC/fechas; consentimiento renovado |
| 16/10 | UI, regresión y revisión | Cuatro capacidades seleccionables; negativas |
| 19/10 | Docker, reproducción y documentación | Integración F07–F12, persistencia, capturas y reporte |

Estimación de implementación posterior: 30 h objetivo, bloques de 6 h desde el 13; investigación del 12 contabilizable solo con horas reales confirmadas. Es un objetivo de recuperación, no compromiso de 100% ni reemplazo de las 48 h originales.

Prioridad P0 para cerrar: contratos, dos adaptadores sintéticos, F07–F12, autorización, normalización, UI y verificación.
P1 si queda tiempo: ampliar formatos admitidos sin reducir UNKNOWN conservador.
Diferido: proveedores reales, descubrimiento DMARC completo, verificador SPF por remitente, firma DKIM, CVE, IA y capacidades 5/6. Si falla un P0, registrar avance parcial y corregir; no cerrar por llegada de la fecha.

## 12. Validación, evidencia y criterio de salida
1. Pytest Windows en temporal propio y Linux sin red/solo lectura; sin regresiones S3–S5.
2. TypeScript/Vite; Docker runtime reconstruido y app/worker healthy, sin borrar volúmenes.
3. verify_week6.py ejecuta F07–F12 mediante API/worker con salida JSON fechada; compara esperado/observado, fuente, fechas, checks, digest/HMAC y alcance.
4. Nuevas ejecuciones no deben usar aprobación histórica; rechazo 403 y auditado comprobados.
5. Stop/Start conserva todos los trabajos nuevos; evidencia sensible ausente de SQLite/eventos/salida y errores.
6. Prueba de navegador del flujo completo, claros/oscuros y selección incompatible; captura de correo y servicios.
7. Revisión del informe contra resultados reales. Cierre exige seis fixtures correctos, negativas y regresión; no inventar conteos de pruebas antes de ejecutarlas.

Evidencias propuestas: SEMANA_06_verificacion.md, semana-6-<fecha>-windows.txt/linux.txt/integration.json y capturas.
Reporte académico: REPORTE_SEMANA_06_TECNICO.md con ficha, objetivo, implementación, resultados por fixture, pruebas, problemas resueltos, fuentes, límites y horas. Notion recibe el mismo cierre y se actualiza el grafo local.

Las pruebas nuevas quedan pendientes hasta implementar S6; no marcar criterios cumplidos antes de ejecutarlas. La tarjeta puede reflejar planificación realizada, pero no cierre técnico ni horas reales adicionales.

## 13. Riesgos y contingencias
| Riesgo | Tratamiento |
| --- | --- |
| Confundir estándar legacy DMARC con el actual | Parser/profile versionados y fixtures p omitido/pct/t |
| Falta de selector/dataset | UNKNOWN por check; no enumerar ni desbloquear red |
| Índice parcial o antiguo | Cobertura y fecha por servicio; no postura actual |
| Dos fuentes del mismo origen | No contar como corroboración independiente |
| Cambio de catálogo invalida approvals | Conservar historia, pedir consentimiento nuevo; mostrarlo en UI |
| Formato externo trae secretos/instrucciones | Proyección allowlist, límites y errores genéricos antes de persistencia |
| Calendario reducido | Entregable P0 offline; documentar desfase si pruebas no pasan |
| Confusión de cierre sintético con caso real | Fuente/procedencia synthetic visibles; conectores diferidos |

Este plan queda preparado para implementación. Revisión académica, validación institucional de horas y cualquier fuente real continúan registrándose por separado.

