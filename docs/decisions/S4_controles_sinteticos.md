# Semana 4 — controles del MVP sintético

Implementación efectiva: 30/09/2026. No atribuirla al periodo académico original ni inventar aprobación institucional.

La app conserva su bridge/puerto loopback para servir al navegador. Red interna con gateway isolated y red internal fueron ensayadas en el grupo auxiliar: el puerto local no quedó accesible en Docker Desktop29.6.2. Se adoptó seccomp por servicio, conservando el perfil oficial deny-by-default y retirando connect y sockets distintos de SOCK_STREAM. App acepta conexiones entrantes, pero no inicia TCP/Unix ni crea sockets UDP para DNS. Los replies de conexiones aceptadas funcionan. Healthcheck local consulta SQLite; la API HTTP se verifica desde el host.

Fuente del perfil: https://github.com/moby/profiles/blob/main/seccomp/default.json; SHA256 de bytes originales: 6416b47770785a41ac59073cdc77d9fe98517df2799dc83ef207e622de3053f6. Copia derivada en security/seccomp-app.json; licencia/atribución adjunta. No se modificó el daemon/host ni se habilitaron capacidades adicionales. El perfil es un archivo local versionable; no se descarga al arrancar.

También se retira socketcall para impedir que la ABI de compatibilidad multiplexe connect/socket por otra entrada. io_uring no está permitido por el perfil base. No se usa un perfil default-allow creado desde cero.

LAB_VERIFY usa aprobación LAB_EXECUTION, activo exacto lab.example.test, operación fixture_lab y destino fijo /lab/fixture.sock. La huella difiere de PASSIVE_PROD. El worker necesita habilitación explícita; no hay fallback ni cambio automático. La única comunicación directa es contra un fixture propio mediante Unix socket, con timeout3s y respuesta máxima16KiB. Worker y fixture usan network_mode none. El fixture es un auxiliar exclusivo del override de pruebas, no una dependencia de proveedores ni un nuevo servicio de producción.

PASSIVE_PROD conserva el adaptador offline. No se integraron fuentes intermediarias externas; habilitarlas requerirá diseñar transporte acotado sin retirar los controles por comodidad. LAB_VERIFY no permite evaluar por TCP activos reales. El alcance de esta entrega es comprobar los controles con fixtures propios.

Evidence conserva activo/modo/capacidad/fuente/observación/ingesta/procedencia/vigencia/política, huella HMAC y versión de clave. La lista positiva descarta campos libres/crudos; ninguna salida actual procede de información real. Canarios sintéticos prueban que contenido extra y errores de validación no se reflejan. No es un detector universal de secretos para futuros formatos.

HMAC usa clave externa a SQLite/Git montada como secret; la clave local se genera una vez en runtime. Evidencia repetida conserva referencia duplicate_of para evitar contar nuevamente una señal, sin perder trazabilidad de ejecuciones. Rotar clave cambia versión/huella; no se afirma deduplicación entre claves distintas. Retención de fixtures:7d por defecto, configurable1–30d. Worker y consulta de trabajos purgan evidencia vencida y jobs.result; auditoría no contiene respuestas crudas. Es política sintética de desarrollo, no plazo aprobado para DS ni eliminación forense de páginas SQLite/backups. Ingreso real permanece bloqueado.

Migraciónv3 amplía tipos de aprobación y metadatos de evidencia, conserva persona/fecha/huella originales y sanea el payload sintético legado. Datos legado quedan identificados sin atribuirles HMAC retrospectivo. No hay autorización real ni aprobación escolar implícita.
