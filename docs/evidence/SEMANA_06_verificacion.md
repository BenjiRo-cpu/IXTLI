# Reporte técnico de Semana 6 — capacidades 3 y 4

## 1. Ficha de control
Periodo original: 8–19 de octubre de 2026; 48 horas planeadas, ocho jornadas L–V.
Preparación e implementación efectiva: 12 de octubre de 2026, America/Mexico_City.
Estado técnico: implementado y verificado en el alcance sintético offline. Revisión académica pendiente.
La integración conserva timestamp UTC 2026-10-13T03:35:58.550802+00:00, equivalente al 12/10 a las 21:35. No se atribuye esta ejecución a las jornadas planificadas 13–19/10 ni se acredita automáticamente su carga horaria.

## 2. Objetivo y resultado
Se agregaron dos capacidades al MVP: postura de correo SPF/DMARC con DKIM acotado y servicios/tecnologías reportados por índices sintéticos. El producto ofrece cuatro capacidades operativas sobre conjuntos propios, con selección de activo, escenario y consentimiento explícito.

El flujo continúa siendo navegador → FastAPI → SQLite → worker → normalización/HMAC → consulta de evidencia. No se añadieron proveedores, inferencia, servicios, SDK, DNS/HTTP/TLS directo o sondeos. PASSIVE_PROD permanece offline en este incremento y LAB_VERIFY conserva su catálogo independiente.

## 3. Contratos y organización
Los módulos nuevos son passive_contracts.py, email_posture.py, indexed_services.py y week6_fixtures.py. adapters.py mantiene la fachada y el registro. MailDataset y ServicesDataset exigen synthetic=True y la fuente literal explícita; no deducen procedencia del contenido. Los modelos rechazan campos extra y limitan observaciones, registros, selectores y textos.

Result conserva los campos de Semana 5 y agrega detalles discriminados por capacidad, envelope_version=1 y policy_version=passive-snapshot-v1. Correo conserva checks tipados; servicios conserva puerto, transporte, nombre/producto permitidos, versión numérica reportada, fecha e identificador acotado. No hay un diccionario libre de datos del proveedor.

La normalización valida correspondencia operación/fuente/capacidad, alcance exacto y fechas; rechaza detalles desconocidos y observaciones posteriores a exportación/ingesta. Los registros TXT se usan solo en memoria sintética y no se guardan. Tampoco persisten claves, banners, HTML, cuerpos HTTP o instrucciones. Digest SHA-256 y HMAC incluyen la representación validada y versiones.

No fue necesaria una migración SQLite v5: la v4 ya almacena los resultados JSON. Los registros históricos y sus approvals se conservan. La nueva huella de catálogo, fixture_version=3, exige consentimiento nuevo; un permiso anterior no se reescribe para hacerlo válido.

## 4. Capacidad 3 — postura de correo
SPF distingue varios registros elegibles de fragmentos TXT de un registro. Identifica política all y valida el subconjunto admitido de mecanismos. Un mecanismo +all o varios SPF elegibles genera una señal de configuración para revisar. Dependencias include/redirect no resueltas producen UNKNOWN; no se inventa un recorrido DNS ni se afirma el límite de consultas desde un conteo incompleto.

El perfil DMARC se identifica como mail-snapshot-rfc9989-v1. Interpreta el registro exacto, p omitido como none, t explícito, alineación declarada y pct legacy ignorado. Tags desconocidos no se guardan; duplicados, versión o sintaxis fuera del perfil producen UNKNOWN. No implementa DNS Tree Walk ni autentica/alinea mensajes.

DKIM evalúa únicamente selectores conocidos del dataset. Sin selector, evidencia parcial o formato no soportado produce UNKNOWN; no concluye que DKIM esté ausente en todo el dominio. Se muestran existencia/revocación y metadatos reportados de tipo/longitud. RSA menor de 1024 se distingue de la recomendación de 2048; Ed25519 usa su formato propio. La clave RSA del fixture es material público sintético ilustrativo: el tamaño proviene del metadato reportado, no de validación DER o firma real.

La agregación conserva señales soportadas junto con checks desconocidos. NO_SIGNAL indica ausencia de señal en el perfil soportado; no significa correo seguro. current_posture=UNKNOWN porque no se comprueba infraestructura actual.

## 5. Capacidad 4 — servicios y tecnologías indexados
El adaptador filtra el activo exacto antes del análisis y cuenta candidatos descartados. No concede autorización a IP o hostnames vecinos. Agrupa observaciones por puerto/transporte y conserva fechas originales.

El catálogo services-review-v1 identifica telnet/rdp como servicios reportados de interés para revisión. Un puerto sin identificación suficiente produce UNKNOWN; un servicio web/SSH no se eleva automáticamente a riesgo. Los productos y versiones son reportados, sin validación directa ni asociación automática de CVE.

Observaciones antiguas, parciales o simultáneas incompatibles producen UNKNOWN. La transición histórica entre versiones se conserva y no invalida por sí sola una observación posterior coherente. La ventana de 30 días se calcula respecto de as_of del snapshot; no representa la antigüedad relativa al momento de consulta ni una garantía de actualidad del proveedor.

La salida está acotada a enums y versiones numéricas de esta demostración. Exportaciones productivas o nombres arbitrarios de productos necesitarán un incremento de contrato, procedencia y licencia; no se presenta como un conector genérico Shodan/Censys.

## 6. Matriz de aceptación integrada
| Fixture | Resultado observado | Lectura |
| --- | --- | --- |
| F07 correo positivo | FOUND / OBSERVED_SIGNAL | SPF +all y DMARC none requieren revisión en el snapshot |
| F08 correo negativo | NO_SIGNAL / NO_SUPPORTED_SIGNAL | Sin señal en los checks soportados; metadatos DKIM reportados |
| F09 correo ambiguo | UNKNOWN / INCOMPLETE | Fechas antiguas y selectores desconocidos |
| F10 índices positivo | FOUND / OBSERVED_SIGNAL | Servicio telnet reportado; candidato vecino descartado |
| F11 índices negativo | NO_SIGNAL / NO_SUPPORTED_SIGNAL | Sin señal del catálogo en la cobertura disponible |
| F12 índices ambiguo | UNKNOWN / INCOMPLETE | Observación antigua; postura actual desconocida |

Los seis trabajos alcanzaron COMPLETED por API/worker. COMPLETED describe procesamiento exitoso, no certeza ni ausencia de exposición. Los seis conservaron current_posture=UNKNOWN, procedencia, fechas, digest y detalles. El verificador también reprodujo F01–F06 para detectar regresiones; son doce escenarios integrados, no el benchmark final de modelos.

Las etiquetas esperadas viven en tests. Los algoritmos leen datos y checks, no el nombre de escenario; se probó modificar entradas conservando el mismo fixture y obtener una salida distinta.

## 7. Pruebas, seguridad y persistencia
Suite acumulada: 113 pruebas aprobadas en Windows y 113 en Linux. Son las mismas pruebas en dos entornos: 52 anteriores y 61 casos añadidos, no 226 escenarios independientes.

Cobertura nueva: F07–F12, tipos de activo, aprobación exacta y rechazo de herencia; dependencias SPF y TXT fragmentado; perfil DMARC p/pct/t/duplicados; selector DKIM conocido/desconocido, RSA reportado y Ed25519/revocación; cobertura parcial/no disponible; antigüedad, futuro y conflictos; límites/contratos; exclusión de datos crudos y canarios; errores genéricos; permisos históricos conservados/bloqueados; cancelación; dedupe/HMAC/retención. La regresión conserva pruebas de lease/fencing, aprobación vencida, aislamiento de modos y migraciones anteriores.

Linux se ejecutó con network none, raíz de solo lectura, cap-drop ALL, no-new-privileges y tmpfs. TypeScript/Vite y Docker runtime compilaron; app y worker quedaron healthy. La advertencia httpx/Starlette sigue presente y no impidió la suite.

La integración rechazó reutilizar permiso de dominio para subdominio y ejecutar correo sobre IP, ambos con 403. Los probes de kernel a 192.0.2.1:443 devolvieron DENIED en app/worker. No se realizaron contactos a objetivos reales ni proveedores.

Stop/Start conservó sin cambios los doce trabajos nuevos y sus resultados. No se borraron volúmenes ni se restauró la base. Los canarios y campos crudos comprobados no aparecen en la evidencia normalizada.

## 8. Interfaz y revisión visual
La versión visual 0.4 obtiene el catálogo y activos compatibles de health. Mantiene el selector Radix, los temas y la identidad. Cambiar de capacidad incompatible reajusta el activo y reinicia la aprobación; el operador se conserva. Apariencia no invalida consentimiento.

EvidenceDetails muestra checks de correo y servicios estructurados, con cobertura, motivo y fecha, separados del estado del trabajo. El texto se renderiza con React, sin interpretar HTML externo. Se preservan SVG estable, polling y reglas de movimiento anteriores.

Se verificaron ejecución de correo y servicios desde el navegador, teclado en el selector, rechazo visual de IP/repositorio para correo y ausencia de desbordamiento horizontal a 390 px. La revisión independiente encontró una frase SPF demasiado general; se corrigió a “Se observó un mecanismo SPF +all; requiere revisión.” La segunda revisión resolvió ese hallazgo. Las capturas adicionales muestran SPF/DMARC/DKIM completos.

Límites de UI: no prueba de lector de pantalla físico, toque real ni certificación completa de contraste/zoom. Las pruebas pendientes de la auditoría anterior siguen separadas; no se declaran resueltas por este incremento.

## 9. Problemas resueltos
- La parametrización de S5 usaba todo OPERATIONS; se fijó a S5_OPERATIONS para conservar seis casos históricos, con S6 en su suite propia.
- Una prueba estática usaba ruta del checkout y falló en Linux. Se corrigió a la ubicación del módulo instalado; ambos entornos pasaron.
- Los contratos exigieron procedencia y synthetic explícitos en vez de asumirlos por defecto.
- Se corrigió la generalización del copy SPF tras revisión visual.
- No se copiaron datos reales ni se hicieron aprobaciones retrospectivas para superar pruebas.

## 10. Commits y recuperación
Checkpoints creados:
- b6e876d: UI aprobada y cierre S5 antes del incremento.
- fb3bb72: adaptadores/contratos/políticas S6 y pruebas.
- 7542a8f: procedencia explícita y regresión portable.
- c075159: interfaz de cuatro capacidades y detalles.
- El cierre documental/verificador se registra en un commit adicional al terminar.

Imagen anterior conservada: ixtli:s6-baseline-b6e876d.
Backup SQLite previo: /data/pre-s6-20261012.sqlite3, dentro del volumen de Docker; integrity_check=ok. No se versiona ni se exporta con secretos.
Guía: docs/operations/SEMANA_06_recuperacion.md. Los commits son locales; no se publicó a GitHub.

## 11. Evidencias y reproducción
Fuentes principales: backend/src/ixtli/{adapters,passive_contracts,email_posture,indexed_services,week6_fixtures,policy,evidence,api}.py; frontend/src/{main,JobRow,EvidenceDetails}.tsx; tests/test_week6.py y verify_week6.py.

Artefactos:
- docs/evidence/semana-6-2026-10-12-integration.json.
- docs/evidence/semana-6-2026-10-12-windows.txt y linux.txt (logs locales no versionados).
- semana-6-correo-claro.png y correo-detalles.png.
- semana-6-servicios-oscuro.png, servicios-movil.png y selector-movil.png.

Reproducción:
```powershell
$env:PYTHONPATH='backend/src'
.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider --basetemp=runtime/pytest-s6-reproduction tests
.venv/Scripts/python.exe tests/verify_week6.py --output docs/evidence/semana-6-reproduction.json
```
El verificador agrega fixtures sintéticos y realiza Stop/Start preservando el volumen. El build no instaló dependencias nuevas en el producto; permanecen los locks vigentes.

Normas consultadas en el plan: RFC7208, RFC9989, RFC6376/8301/8463; referencias Censys/Shodan sobre temporalidad y exportaciones. Este es un perfil de interpretación acotado, no conformidad completa de esos protocolos.

## 12. Cierre, horas y límites
Cierre técnico de Semana 6 en el alcance offline acordado. Se conserva el periodo 08–19/10 y 48 h planeadas; la implementación/verificación se fecha el 12/10. No se imputan 30/48 horas por finalizar entregables ni se inventa detalle de jornadas. Horas reales de esta tarjeta permanecen pendientes de un corte confirmado; validación académica independiente.

Diferidos: conectores reales, caso DS, descubrimiento DMARC completo, evaluación SPF por remitente, verificación de firmas DKIM, CVE, inferencia y capacidades 5/6. La siguiente semana técnica corresponde a identidades en brechas y señales en repositorios públicos, con sus propias restricciones de metadatos/redacción.


