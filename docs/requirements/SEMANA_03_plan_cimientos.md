## Semana 3 — cimientos ejecutables
## Control de fechas y estado
Periodo original: 10–17 de septiembre de 2026. Preparación e implementación efectiva: 30 de septiembre. Cierre técnico verificado; revisión académica pendiente. El calendario original se conserva para medir el desfase.
Carga original: 36 horas. Las horas reales se registrarán con fechas efectivas. Objetivo de recuperación: comenzar el 30 de septiembre con un primer flujo vertical verificable.
## Resultado esperado
Docker Compose inicia app y worker; FastAPI sirve la API y el bundle React/TypeScript/Vite; SQLite conserva un trabajo sintético y su bitácora tras reiniciar. La prueba offline rechaza ejecutar un trabajo sin autorización. El aislamiento completo de modos se consolidará en Semana 4.
## Orden de implementación — seis bloques de 6 horas
1. Repositorio y entorno: localizar o crear el repositorio de código; estructura backend/frontend/tests/docs; versiones fijadas, configuración de ejemplo y arranque documentado.
2. Docker Compose y FastAPI: app/worker, volumen y chequeo de salud; frontend compilado servido por app. Verificar arranque limpio y configuración inválida.
3. Contratos y SQLite: migración inicial de autorización, aprobación, trabajo y eventos; relaciones e índices; persistencia y transacciones.
4. Worker: reclamación exclusiva de trabajo, estados y cancelación; ejecutar adaptador sintético sin red y registrar resultados; evitar doble ejecución.
5. Interfaz mínima: mostrar salud, trabajos y bitácora; crear y consultar el flujo sintético; errores comprensibles. Sin reportes definitivos.
6. Integración: arranque desde copia limpia, reinicio sin perder datos, rechazo sin autorización y sin contactos externos; capturas, pruebas y README técnico.
## Primer bloque de recuperación — 30 de septiembre, 6 horas objetivo
- Primera hora: comprobar repositorio y herramientas disponibles; fijar alcance del primer flujo.
- Siguientes dos horas: app/worker mínimos, FastAPI y Docker Compose.
- Siguientes dos horas: SQLite y trabajo sintético con evento persistente.
- Última hora: verificar arranque/reinicio y rechazo sin autorización; registrar evidencia y ajustar el plan.
Es una estimación para empezar; si falta instalación o aparecen fallas, se registra el avance parcial. La interfaz mínima y los bloques restantes pueden requerir jornadas adicionales.
## Criterios de aceptación y evidencias
- [x] Arranque reproducible desde copia limpia, build sin caché y volumen nuevo independiente.
- [x] API de salud y frontend compilado servidos desde app.
- [x] Trabajo sintético y bitácora persistentes tras reinicio.
- [x] Worker confirma un único resultado; reclamación y fencing probados.
- [x] Intento sin autorización rechazado y auditado.
- [x] Pruebas offline sin credenciales, Bedrock ni activos reales.
- [x] Comandos, resultados, capturas y versiones guardados localmente.
- [x] Horas declaradas por fecha registradas aparte en Notion; validación escolar pendiente.
## Dependencias y decisiones
Confirmar ubicación del código y disponibilidad de Docker, Python y Node al iniciar. El plan define el orden y los criterios; no declara herramientas instaladas ni pruebas aprobadas.
Mantener la topología del anteproyecto; Redis/Celery/PostgreSQL no son dependencias iniciales. Probar reclamación y concurrencia SQLite antes de ampliar.
## Transición a Semana 4
Endurecer autorización, políticas, redacción y controles de egreso; completar separación de PASSIVE_PROD y LAB_VERIFY antes de conectar adaptadores a fuentes reales.

## Ejecución efectiva — 30 de septiembre de 2026
Flujo vertical sintético implementado y cierre técnico comprobado; ver ../evidence/SEMANA_03_verificacion.md y ../../README.md. Las casillas muestran comprobaciones efectivas del 30/09. Build sin caché, volumen vacío independiente, Play nativo y Approval independiente verificados. Horas declaradas por Javier registradas aparte en Notion; validación escolar pendiente. No se declara cierre académico de Semana 3 ni ejecución histórica de estos cimientos en el periodo original.
