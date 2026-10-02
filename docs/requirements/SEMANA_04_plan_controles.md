# Semana 4 — políticas, evidencia segura y separación de modos

Investigación e implementación efectiva:30/09/2026. Plan inicial conservado debajo; cierre técnico del alcance sintético verificado en docs/evidence/SEMANA_04_verificacion.md.36 pruebas Windows/Linux e integración principal/laboratorio aprobadas. No acredita horas adicionales ni validación académica.
Periodo académico original: 18–25/09/2026, 36 horas. Recuperación propuesta: 01–08/10/2026, seis jornadas L-V de 6 horas. No acredita horas futuras ni actividades históricas.

## Fuentes y estado comprobado

- Notion: Semana 4, https://app.notion.com/p/3d54b4023e9181e1b965f5e1d1500013; actividad del cronograma, https://app.notion.com/p/3ba4b4023e9181d8bfa7e449a8b4654d.
- ANTEPROYECTO_Ixtli_v1.0.md: C.3.4, C.3.5, CT.1–CT.3 y fase 2. SEMANA_02_especificacion_v0.1.md: R01–R04, R06–R10 y pruebas negativas.
- compose.yaml: worker sin red; app en bridge con egreso posible. No existe aislamiento completo por modo.
- backend/src/ixtli/policy.py: activo y operación sintéticos únicos; solo PASSIVE_PROD. LAB_VERIFY se rechaza, todavía no es un flujo implementado.
- storage.py: migración v2, Authorization/Approval EXECUTION, trabajos y eventos; evidence conserva job/source/observed_at/payload. Faltan contrato completo de evidencia, HMAC y retención.
- worker.py: fixture sin comunicación externa; revalida permiso antes de persistir. No hay pipeline general de normalización/redacción.
- tests/test_foundations.py y evidencia de Semana 3: 18 pruebas de cimientos reportadas; no son pruebas de aceptación de Semana 4 ni el benchmark funcional.

## Entregable y aceptación

Los criterios siguientes se definieron antes de implementar. Quedan comprobados para el catálogo sintético de dos fixtures, conforme a S4_controles_sinteticos.md: modos/aprobaciones independientes, worker/fixture sin red, app seccomp, evidencia por lista positiva, HMAC/dedupe/retención y migración. Las fuentes intermediarias externas y verificaciones TCP reales requieren futuras integraciones y no se declaran implementadas. No se cuenta este plan como pruebas del producto completo.

Persistencia trazable de evidencia normalizada y redactada, con autorización explícita por activo/modo, separación PASSIVE_PROD/LAB_VERIFY y restricciones de red verificadas.

- [ ] Alcance explícito por activo y operación, vigencia y huella; sin herencia automática de dominio a subdominio, IP o repositorio. Revalidación al despachar y confirmar resultados.
- [ ] PASSIVE_PROD solo usa fuentes intermediarias permitidas. Prueba de red demuestra bloqueo hacia el activo, incluyendo resoluciones/redirecciones fuera de alcance; una validación Python por sí sola no acredita aislamiento.
- [ ] LAB_VERIFY requiere aprobación específica y lista positiva independiente. Sin cambio automático de modo ni reutilización de aprobación pasiva; destinos no permitidos bloqueados.
- [ ] Evidence tipada: activo, capacidad, fuente, fechas de observación/ingesta, procedencia, vigencia y versión de política de redacción. Datos ausentes o antiguos conservan su incertidumbre.
- [ ] Redacción antes de persistencia, logs, errores y futura inferencia; canarios sintéticos ausentes en SQLite, respuestas API y bitácora. Revisar también jobs.result para evitar duplicar contenido sensible.
- [ ] Deduplicación mediante HMAC con clave externa a la base; versiones y política de retención explícitas. Sin plazo aprobado, bloquear ingreso real; no inventar autorización ni una duración institucional.
- [ ] Bitácora de decisiones y referencias a aprobación, sin cuerpos crudos ni secretos reutilizables.
- [ ] Migración preserva los datos sintéticos existentes; arranque limpio y reinicio verificables. Regresión de Semana 3 y pruebas negativas de los controles nuevos documentadas.

## Orden propuesto — 36 horas

| Fecha | Horas objetivo | Trabajo | Evidencia esperada |
|---|---:|---|---|
| 01/10 | 6 | Contratos de alcance/evidencia y política determinista | Matriz de permisos y casos de rechazo |
| 02/10 | 6 | Diseño y aplicación de separación de modos/egreso | Pruebas positivas y negativas de red en laboratorio sintético |
| 05/10 | 6 | Normalización, redacción y migración de evidencia | Canarios ausentes y contrato válido |
| 06/10 | 6 | Procedencia, vigencia, HMAC y retención configurable | Deduplicación, caducidad y trazabilidad verificadas |
| 07/10 | 6 | Gate de laboratorio y lista positiva independiente | Rechazo por aprobación/modo/destino incorrectos |
| 08/10 | 6 | Integración, regresión, capturas y documentación | Informe de aceptación y revisión del desfase |

Es una estimación: si el control de red requiere más trabajo, registrar avance y ajustar ejecución sin cambiar el calendario original. El hito de capacidades 1/2 al 07/10 tiene una dependencia en riesgo.

## Decisiones a concretar durante implementación

Resolver la frontera de transporte/egreso sin introducir servicios por comodidad; conservar la topología mínima salvo necesidad demostrada y decisión de Javier. La aprobación LAB_VERIFY debe ser semánticamente independiente de EXECUTION actual. Definir clave HMAC, rotación y retención sin guardarlas en Git ni adjudicar aprobación institucional. Las demostraciones usan fixtures y destinos de laboratorio aislado; no conectan activos reales.

Las seis capacidades completas, Bedrock, benchmark, reportes finales y publicación corresponden a fases posteriores. Este plan no acredita que esos controles ya funcionen.
