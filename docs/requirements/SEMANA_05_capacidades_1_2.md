# Semana 5 — descubrimiento/correlación y certificados/CT

Periodo original:28/09–07/10/2026,48h (8 jornadas L-V). Inicio de ejecución efectiva:miércoles30/09/2026. No atribuir a días anteriores este desarrollo ni sumar horas por cada entregable producido hoy.

Entregable del cronograma:dos capacidades con evidencia normalizada y fixtures. Implementar primero la ruta gratuita/local reproducible, sin DNS/HTTP/TLS a activos reales. Mantener worker sin red y controles de Semana4.

## Incremento offline

- Adaptadores sustituibles y tipados: AssetAdapter y CTAdapter; entradas Dataset y salida Result. Datos externos no tienen autoridad para modificar permisos.
- Dominio, subdominio, IP reservada y repositorio sintético son activos diferentes; cada uno necesita autorización exacta. Los candidatos vecinos se descartan y se cuentan; no se heredan permisos por descubrimiento.
- Correlación:dos fuentes distintas del conjunto propio; duplicar una misma fuente no corrobora. Conflicto o antigüedad devuelve UNKNOWN; evidencia negativa acotada devuelve NO_SIGNAL.
- Certificados:identidad exacta, fechas y observación histórica; expiración registrada en una observación reciente es una señal histórica. CT no demuestra qué certificado sirve hoy un activo. Wildcards no amplían alcance; si no se interpretan, devolver UNKNOWN.
- Evidencia conserva fuente, observaciones/expiraciones canónicas, huella de dataset, versión/política, HMAC y estados FOUND/NO_SIGNAL/UNKNOWN. No recolectar contraseñas ni realizar verificaciones de TLS.

## Corpus de aceptación

| Fixture | Capacidad | Entrada distintiva | Salida esperada |
|---|---|---|---|
| F01 | Activos | Asociación vigente con dos fuentes distintas | FOUND/CORROBORATED, solo activo aprobado |
| F02 | Activos | Candidato sin corroboración válida | NO_SIGNAL/NO_CORROBORATION |
| F03 | Activos | Asociación antigua en conflicto con observación actual | UNKNOWN/STALE_OR_CONFLICT |
| F04 | Certificados/CT | Certificado expirado en observación reciente | FOUND/HISTORICAL_EXPIRY; postura actualUNKNOWN |
| F05 | Certificados/CT | Evidencia disponible sin señal histórica | NO_SIGNAL/NO_HISTORICAL_SIGNAL; postura actualUNKNOWN |
| F06 | Certificados/CT | Observación antigua | UNKNOWN/STALE_OR_CONFLICT |

Etiquetas en tests; los adaptadores no reciben una etiqueta esperada ni deciden por el nombre del escenario. Fechas/datos sintéticos fijados para reproducibilidad. No es el benchmark de30 casos/2 modelos.

## Plan de trabajo de48h y trazabilidad

Al30/09 hay3 jornadas del periodo original (28,29,30):18h de residencia ya incluidas en las138h declaradas. Del01/10 al07/10 quedan5 jornadas L-V:30h objetivo. No son horas futuras reales.

Distribución inicial de ocho bloques de6h:contratos/fixtures; correlación; alcance; CT/fechas; normalización/procedencia; interfaz; pruebas negativas/regresión; integración/documentación. La ejecución efectiva se registra separadamente de esos bloques, sin afirmar48h dedicadas a estos cambios.

## Límite de la ruta actual

La ruta gratuita actual usa conjuntos sintéticos propios en memoria, con huella reproducible y sin proveedor de pago. No se conectó un proveedor externo ni se obtuvo información real de DS. Antes de integrar exportaciones reales de fuentes intermediarias:confirmar autorización, procedencia/licencia, formato y transporte acotado; nunca retirar bloqueos de Semana4 para hacer consultas directas. No se declara cobertura de fuentes productivas por pasar fixtures.
