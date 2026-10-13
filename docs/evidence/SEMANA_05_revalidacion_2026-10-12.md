## Revalidación y cierre operativo de Semana 5 — 12 de octubre de 2026

### 1. Ficha de control
- Periodo planificado conservado: 28 de septiembre–7 de octubre de 2026; 48 horas planeadas.
- Implementación inicial documentada: 30 de septiembre de 2026.
- Revalidación efectiva: 12 de octubre de 2026, America/Mexico_City. El JSON registra 2026-10-13T03:05:49.715882+00:00, equivalente al 12/10 a las 21:05.
- Estado técnico: cerrado para capacidades 1 y 2 con datasets sintéticos offline. Revisión académica pendiente.
- Este cierre confirma el incremento existente. No presenta las capacidades como desarrolladas por primera vez hoy ni lo mezcla con Semana 6.

### 2. Objetivo y criterio de cumplimiento
El objetivo de Semana 5 es implementar descubrimiento/correlación de activos y evidencia histórica de certificados/CT, con contratos tipados, resultados normalizados, procedencia y fixtures reproducibles. El plan local exige F01–F06, autorización exacta, conservación de incertidumbre y ausencia de tráfico directo hacia objetivos.

Se consultaron el anteproyecto v1.0, el plan SEMANA_05_capacidades_1_2, la decisión S5_adaptadores_pasivos, el informe histórico y el código actual. Los dos adaptadores ya estaban implementados. El trabajo de recuperación consistió en reproducir su aceptación, comprobar la instancia activa y conciliar sus reportes.

### 3. Ejecución verificada y resultados
La suite acumulada aprobó 52 pruebas en Windows y 52 en Linux; estos son dos entornos para la misma suite, no 104 escenarios distintos. Linux se ejecutó con network none, raíz de solo lectura, todas las capacidades Linux retiradas y no-new-privileges. El target test de Docker se construyó correctamente; el frontend TypeScript/Vite se reutilizó de la capa de compilación válida. No se atribuye una nueva compilación sin caché.

La primera corrida Windows no alcanzó las pruebas: falló la preparación de temporales por permisos de pytest-of-romer. Se utilizó una carpeta temporal propia bajo runtime y la ejecución con permisos adecuados pasó. No fue necesario modificar algoritmos, autorización ni contratos. La advertencia de deprecación httpx/Starlette permanece y no impidió aprobar la suite.

La integración real de API y worker agregó seis trabajos sintéticos. Cada uno alcanzó COMPLETED y conservó el resultado normalizado esperado:
- F01, descubrimiento positivo: FOUND / CORROBORATED.
- F02, descubrimiento negativo: NO_SIGNAL / NO_CORROBORATION.
- F03, descubrimiento ambiguo: UNKNOWN / STALE_OR_CONFLICT.
- F04, certificados positivo: FOUND / HISTORICAL_EXPIRY.
- F05, certificados negativo: NO_SIGNAL / NO_HISTORICAL_SIGNAL.
- F06, certificados ambiguo: UNKNOWN / STALE_OR_CONFLICT.

Los seis conservan current_posture=UNKNOWN, fechas de observación y digest SHA-256 del dataset. La fecha del conjunto permanece 30/09 porque el fixture es fijo; ejecutar de nuevo el 12/10 no convierte una observación histórica en información reciente. La interfaz muestra esa diferencia, el origen y la advertencia de que la evidencia histórica no acredita el estado actual.

### 4. Autorización, aislamiento y persistencia
El intento de usar la aprobación del dominio raíz para api.demo.example.test fue rechazado con HTTP 403. El resultado de descubrimiento se restringe al activo aprobado; un candidato vecino no hereda permisos. La suite cubre además IP y repositorios independientes, rechazo de CT sobre repositorio, fuente duplicada, wildcard y salida normalizada que intenta ampliar el alcance.

Los probes de kernel hacia la dirección de documentación 192.0.2.1:443 fueron denegados: app mediante seccomp y worker sin red. La prueba no consultó objetivos reales, proveedores ni credenciales externas. Estos probes comprueban esa ruta de salida; no constituyen una auditoría exhaustiva de todos los canales del sistema.

Después de Docker Compose Stop/Start los seis trabajos conservaron todos sus campos y resultados. Ambos servicios volvieron a healthy. Se preservó el volumen; no se utilizó down -v. La captura del navegador muestra los resultados nuevos junto con los anteriores y API/worker disponibles.

### 5. Mejora de reproducibilidad
Se agregó --output al verificador de Semana 5 para guardar una revisión fechada sin sobrescribir semana-5-integration.json del cierre original. El comportamiento anterior se conserva cuando no se especifica la opción. El cambio pertenece a la herramienta de verificación, no a la API ni a las capacidades del producto.

Reproducción Windows:
```powershell
$env:PYTHONPATH='backend/src'
.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider --basetemp=runtime/pytest-s5-recheck-20261012 tests
.venv/Scripts/python.exe tests/verify_week5.py --output docs/evidence/semana-5-revalidacion-2026-10-12-integration.json
```
El segundo comando agrega fixtures y realiza Stop/Start del grupo principal conservando su volumen.

### 6. Conciliación de Timeline
Semana 3 no estaba eliminada: su página original existía fuera de la colección del Timeline. Se movió de vuelta conservando identidad, contenido y portada; se restauraron periodo 10–17/09, 36 horas planeadas/declaradas y cierre técnico histórico. El enlace del Hub utiliza una mención, evitando volver a sacar la página de su base.

Semana 6 figuraba En curso, aunque trabajo y evidencias estaban vacíos. Conforme a la indicación del residente de seguir en el cierre de Semana 5, se corrigió a Sin empezar. Se conserva el periodo 08–19/10 y su objetivo de capacidades 3 y 4; sus fechas efectivas se registrarán cuando se inicie ese incremento. No se renumeraron semanas ni se copiaron resultados de Semana 5 como evidencia de Semana 6.

### 7. Evidencias y límites
Repositorio C:/Users/romer/Desktop/Ixtly:
- docs/evidence/semana-5-revalidacion-2026-10-12-windows.txt.
- docs/evidence/semana-5-revalidacion-2026-10-12-linux.txt.
- docs/evidence/semana-5-revalidacion-2026-10-12-integration.json.
- docs/evidence/semana-5-revalidacion-2026-10-12-ui.png.
- tests/verify_week5.py, tests/test_week5.py y backend/src/ixtli/adapters.py.

Ingesta real, conectores externos, caso DS, IA, benchmark final y capacidades 3–6 siguen fuera de este cierre. NO_SIGNAL no demuestra ausencia de exposición real; CT histórico no confirma el certificado servido hoy. El pulido UI anterior se conserva y su auditoría tiene límites propios; no se declara que se hayan resuelto hoy las pruebas pendientes de toque, lector de pantalla o zoom de texto.

### 8. Horas y siguiente incremento
Se conserva el ritmo objetivo de seis horas L–V y el cronograma original. La tarjeta tenía 24 horas declaradas al corte del 01/10; no se aumentaron automáticamente a 48 ni se inventaron jornadas por la revalidación. La actualización de horas posteriores requiere un corte confirmado; las fechas de ejecución técnica y las horas de residencia se registran por separado.

La Semana 5 queda revalidada y cerrada técnicamente dentro del alcance acordado. El siguiente incremento operativo corresponde a Semana 6: capacidades 3 y 4, después de revisar su especificación y las dependencias. El desfase señalado por el residente queda registrado sin alterar retrospectivamente el calendario.

