# Semana 5 — verificación del incremento offline

Ejecución efectiva: 30/09/2026, hora de México. El registro automático de integración usa UTC (01/10). Periodo original: 28/09–07/10, 48 h planeadas.

Se implementaron descubrimiento/correlación de activos y certificados/CT sobre exportaciones sintéticas propias. Ambos calculan resultados desde datos de entrada; no toman una etiqueta esperada como resultado. No se consultaron proveedores ni activos reales.

## Resultado comprobado

- 52 pruebas pasan en Windows y Linux; logs semana-5-windows.txt y semana-5-linux.txt.
- F01–F06 pasan mediante API y worker en Docker: positivo, negativo y ambiguo para ambas capacidades. Evidencia: semana-5-integration.json.
- Alcance exacto: aprobar dominio raíz no autoriza subdominio; IP y repositorio requieren aprobación propia. CT no admite repositorios.
- Normalización conserva procedencia, fechas originales, digest del conjunto, HMAC y distinción FOUND / NO_SIGNAL / UNKNOWN. No almacena texto libre del proveedor ni instrucciones embebidas.
- Evidencia histórica de certificado no confirma postura TLS actual. Datos viejos, contradictorios, incompletos o wildcard devuelven UNKNOWN.
- Egreso del app y worker bloqueado en las pruebas de kernel. Stop/Start conserva los seis trabajos y sus resultados.
- Migración v4 agrega escenario y conserva autorizaciones previas; la nueva huella del catálogo invalida permisos anteriores para nuevas ejecuciones.
- Interfaz permite capacidad, activo y escenario; muestra fecha del conjunto separada de las fechas observadas.

## Reproducción

Ejecutar pytest tests desde el entorno Python con PYTHONPATH=backend/src, o usar el target test del Dockerfile. Con Compose principal saludable, ejecutar python tests/verify_week5.py. Este último agrega fixtures y reinicia solo el grupo Ixtli; conserva su volumen.

## Límites y horas

Incremento técnico completo en el alcance offline con fixtures. Ingesta de exportaciones reales, conectores a proveedores y evaluación de activos reales siguen pendientes; no se afirma que estén implementados. No hay tráfico DNS/HTTP/TLS hacia objetivos.

18 h declaradas del 28–30/09 ya incluidas en el acumulado de 138 h. Las 30 h restantes del 01, 02, 05, 06 y 07/10 son planeadas, a 6 h L–V. La ejecución del incremento hoy no añade horas duplicadas ni acredita validación institucional. La revisión académica permanece pendiente.
