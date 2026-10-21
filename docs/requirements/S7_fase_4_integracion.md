# S7 — Fase 4: integración implementada

Fecha: 21/10/2026, America/Mexico_City. **Autorizada por el usuario e implementada.** Evidencia ejecutada en [acta de aceptación](../evidence/S7_fase_4_2026-10-21.md); lenguaje aprobado en la ronda conjunta. Los criterios siguientes conservan la especificación original. Prerrequisitos: contratos/permisos y adaptadores offline de identidades (`060281d`) y repositorios (`bc140b4`), verificados por separado.

## Resultado propuesto

Integrar seis capacidades sintéticas en el recorrido autorización → API → worker → evidencia → resumen/Vista técnica, conservando identidad visual, navegación, animaciones y lenguaje cotidiano. Cerrar S7 con F01–F18, controles negativos y comprobación visual. No incluye orquestador, IA, conectores reales ni funciones S8/S9.

## 1. Catálogo y despacho explícito

- Confirmar checkpoint y preservar imagen/backup nuevos antes de desplegar.
- Habilitar ambas operaciones juntas en el catálogo versionado, actualizar descripciones y huella; las aprobaciones anteriores se conservan pero deben rechazarse por configuración distinta. Laboratorio mantiene permiso independiente.
- Registrar identidad exacta y repositorio exacto sin ampliar los activos de descubrimiento ni conceder permisos desde dominios.
- Despachar identidades hacia su fixture y colector de metadatos. Para repositorios, usar la ruta dedicada archivos en memoria → detector → proyección/HMAC → sello → normalizador. **No pasar archivos crudos por el digest/serialización genéricos de `adapters.collect`: eso publicaría una huella del contenido antes de proyectarlo.**
- Mantener validación de permiso antes de despachar y antes de persistir, cancelación, lease y fencing. El sello de proyección no reemplaza aprobación, clasificación ni controles del worker.

## 2. Presentación comprensible

- Añadir «Exposición de identidades» y «Señales en repositorios» al vocabulario central, descripciones y selección de recursos de ejemplo.
- Resumen de identidades: explicar qué reportan los datos, sus fechas y qué no comprueban. Evitar presentar exposición histórica como compromiso actual.
- Resumen de repositorios: explicar patrón sustentado, ejemplo inocuo o incertidumbre; sin mostrar claves, fragmentos, HMAC, IDs o infraestructura en la vista ordinaria. Una negativa sigue limitada al conjunto y formatos cubiertos.
- Vista técnica conserva referencias simbólicas, fechas, cobertura, versiones y huellas privadas de la proyección; nunca contenido crudo o valores de coincidencias.
- Cambiar recurso/capacidad/escenario/modo sigue retirando consentimiento. Abrir controles, cambiar tema y navegar preservan formulario y selección.

## 3. Aceptación de extremo a extremo

| Área | Comprobación prevista |
| --- | --- |
| F01–F18 | Tres escenarios por cada capacidad mediante API y worker, no sólo llamadas directas |
| Autorización | Sin aprobación, expirada, huella anterior, activo/modo/operación ajenos y sin herencia |
| Repositorios | Sello/digest/resultado coherentes; clave rotada; canarios ausentes en SQLite, eventos, errores y vistas |
| Persistencia | Reinicio, reclamación exclusiva, fencing, cancelación y retención de ambas copias del resultado |
| Interfaz | Seis capacidades, estados/conclusiones, vacíos, errores y lectura histórica S5/S6 |
| Compatibilidad | Descubrimiento conserva su alcance; laboratorio y cuatro capacidades anteriores intactos |
| Movimiento | Polling no reinicia entradas; fondo estable, teclado y movimiento reducido |

Ejecutar pruebas Windows/Linux y presentación/UI, TypeScript/Vite y verificador Docker en entorno de prueba con datos temporales. No mezclar pruebas de aceptación con evaluaciones del operador en la base viva. Construir/desplegar sin borrar volúmenes y verificar salud, catálogo y datos preservados.

## 4. Ronda visual y cierre S7

Revisar claro/oscuro, escritorio/móvil/ventana baja, teclado, foco/cierre de menús, textos largos, zoom 200 % y ausencia de desbordamiento. Entregar capturas de los nuevos resultados y realizar una ronda conjunta de comprensión; corregir hallazgos en un lote y confirmar en segunda ronda. Conservar diseño aprobado; no renovar identidad visual.

Actualizar acta S7, matriz, vocabulario, arquitectura, `DESIGN.md` cuando corresponda, Notion técnico y grafo. Marcar S7 completa sólo cuando sus criterios estén verificados; la existencia de los seis módulos no equivale al cierre. Preparar Fase 5 para nueva aprobación.

Commits propuestos: `feat: expose six synthetic review capabilities` (catálogo/dispatcher y regresión), `feat: explain identity and repository results in plain language` (UI y pruebas), `test: verify and document S7 acceptance` (validación/correcciones/evidencias). No hacer push sin instrucción.
