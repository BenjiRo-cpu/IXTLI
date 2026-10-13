<div align="center">

<img src="docs/assets/ixtli-cover.png" alt="IXTLI: obsidiana, luz amatista y geometría escalonada. La evidencia abre el camino." width="100%" />

# IXTLI

### Investigación con evidencia. Alcance explícito.

**Un MVP local para explorar superficie externa autorizada, correlacionar señales y conservar evidencia trazable.**

`MVP sintético` · `FastAPI` · `React + TypeScript` · `SQLite` · `Docker Compose`

[Comenzar](#arranque-local) · [Interfaz](#una-identidad-propia) · [Arquitectura](#del-permiso-a-la-evidencia) · [Documentación](#explora-el-proyecto)

</div>

---

## Observar antes de concluir

IXTLI nace como un proyecto académico de investigación de superficie externa y evaluación de activos autorizados. Su principio operativo es concreto: **cada evaluación necesita un alcance explícito; cada resultado necesita evidencia y contexto**.

La versión actual implementa ese recorrido con conjuntos sintéticos propios. Permite experimentar con descubrimiento, certificados, postura de correo y servicios indexados sin consultar proveedores ni enviar tráfico a activos reales. La autorización, las políticas y el cálculo son deterministas.

> **Estado actual:** instancia local de un operador, con API, interfaz, worker y persistencia. Ingesta real, proveedores externos, modelos de IA operativos y publicación de reportes permanecen pendientes.

## Lo que puedes hacer hoy

| Capacidad | Qué hace | Qué conserva |
| :--- | :--- | :--- |
| **Descubrimiento y correlación** | Procesa exportaciones sintéticas y relaciona señales de activos. | Activo, procedencia, fechas y contexto del conjunto. |
| **Certificados y CT** | Examina datos sintéticos de certificados y Certificate Transparency. | Observaciones históricas y límites de interpretación. |
| **Postura de correo** | Interpreta SPF/DMARC exactos y metadatos de selectores DKIM conocidos. | Checks, cobertura, fechas y perfil RFC 9989; no autentica mensajes. |
| **Servicios indexados** | Examina servicios y tecnologías reportados en snapshots sintéticos. | Puerto, transporte, versión reportada y conflictos; no comprueba CVE ni exposición actual. |
| **Ejecución autorizada** | Exige operador, consentimiento y permiso por activo/modo; el worker revalida. | Aprobación independiente y bitácora de ejecución. |
| **Evidencia trazable** | Normaliza campos permitidos, aplica HMAC y referencia duplicados. | Fuente, vigencia, huellas y retención sintética. |
| **Operación local** | Permite consultar trabajos, cancelación y eventos persistentes. | Estado real del trabajo y salud observada de API/worker. |

Tres escenarios —**positivo, negativo y ambiguo**— permiten explorar las cuatro capacidades. Aprobar un dominio raíz no autoriza sus subdominios, IP ni repositorios; cada activo descubierto necesita su propio permiso.

### La incertidumbre también es un resultado

| Estado | Lectura |
| :--- | :--- |
| `FOUND` | El adaptador encontró una señal en el conjunto evaluado. No equivale automáticamente a una vulnerabilidad. |
| `NO_SIGNAL` | No se encontró una señal en ese conjunto. No acredita ausencia de riesgo. |
| `UNKNOWN` | La evidencia no permite concluir: puede ser antigua, incompleta o contradictoria. |

Un certificado histórico **no confirma la postura TLS actual** del activo.

## Una identidad propia

Obsidiana discreta, geometría escalonada de inspiración mexica contemporánea y una interfaz editorial centrada en la tarea. **Amatista en oscuro; ámbar en claro.** La identidad angular vive en la marca; el texto y los controles priorizan legibilidad.

<table>
<tr>
<th>Oscuro · Obsidiana y amatista</th>
<th>Claro · Marfil y ámbar</th>
</tr>
<tr>
<td><img src="docs/assets/ixtli-dark.png" alt="Captura real de IXTLI en modo oscuro con formulario de autorización sintética" width="100%" /></td>
<td><img src="docs/assets/ixtli-light.png" alt="Captura real de IXTLI en modo claro con acentos ámbar" width="100%" /></td>
</tr>
</table>

*Capturas de la aplicación local, tomadas el 2 de octubre de 2026. La portada es una ilustración editorial; no representa funciones adicionales.*

La apariencia **Claro / Oscuro / Sistema** se conserva entre visitas. Navegación y fondo permanecen anclados mientras el contenido central se desplaza. Un reflejo descendente recorre únicamente las líneas de obsidiana; las facetas son estáticas y el movimiento reducido desactiva el barrido. Cambiar de tema conserva el formulario y su aprobación.

[Consulta el sistema visual →](DESIGN.md)

## Del permiso a la evidencia

```mermaid
flowchart LR
    UI["Interfaz · React"] -->|"Activo + operador + consentimiento"| API["API · FastAPI"]
    API -->|"Autoriza y registra trabajo"| DB[("SQLite")]
    DB -->|"Reclama y revalida"| W["Worker"]
    W --> A["Adaptadores sintéticos"]
    A --> E["Evidencia normalizada · HMAC"]
    E --> DB
    DB -->|"Trabajos y eventos"| API
    API --> UI
    style UI fill:#19151f,color:#e8eee7,stroke:#b58aff
    style API fill:#19151f,color:#e8eee7,stroke:#b58aff
    style DB fill:#19151f,color:#e8eee7,stroke:#b58aff
    style W fill:#19151f,color:#e8eee7,stroke:#b58aff
    style A fill:#19151f,color:#e8eee7,stroke:#b58aff
    style E fill:#19151f,color:#e8eee7,stroke:#b58aff
```

La instancia principal contiene **app** —API y frontend compilado— y **worker**, con un volumen SQLite compartido. El worker no tiene red. No se requieren Redis, Celery ni servicios de inferencia para el flujo actual.

```text
    ACTIVO EXACTO
         |
         v
    AUTORIZACION ---- permiso vencido / alcance distinto ----> DENEGAR
         |
         v
    REVALIDAR -> EJECUTAR FIXTURE -> NORMALIZAR -> PERSISTIR
                                                    |
                                                    v
                                          EVIDENCIA + BITACORA
```

[Arquitectura implementada →](docs/architecture/README.md) · [Decisiones técnicas →](docs/decisions/README.md)

## Arranque local

**Necesitas:** Git para clonar, Docker con contenedores Linux y Compose v2, y Python 3.12 para preparar la clave local. Node y las dependencias del backend se compilan dentro de Docker.

```powershell
git clone https://github.com/BenjiRo-cpu/IXTLI.git
cd IXTLI
python scripts/init_local.py
docker compose build
docker compose up -d --wait
```

Abre **[http://127.0.0.1:8080](http://127.0.0.1:8080/)**. Al ser un repositorio privado, necesitas acceso para clonarlo. El primer build descarga imágenes y paquetes; la ejecución de fixtures funciona offline.

1. Selecciona capacidad, activo y escenario.
2. Indica el operador y aprueba explícitamente el activo/modo.
3. Ejecuta el fixture y consulta su trabajo, evidencia y eventos.

<details>
<summary><strong>Operación, persistencia y clave local</strong></summary>

| Acción | Comando |
| :--- | :--- |
| Ver estado | `docker compose ps` |
| Actualizar código | `docker compose up -d --build --wait` |
| Detener | `docker compose stop` |
| Reanudar | `docker compose start` |

SQLite se conserva en el volumen `ixtli_data`. **No uses `docker compose down -v` si necesitas conservar esos datos.** El puerto 8080 debe estar libre.

`scripts/init_local.py` genera una sola vez `runtime/evidence-hmac.key`, sin imprimirla ni sobrescribirla. Compose la monta como secret. Nunca debe subirse a Git.

</details>

## Verificación reproducible

La suite actual contiene **113 pruebas**, aprobadas en Windows y Linux el **12 de octubre de 2026**. La integración Docker comprobó F01–F12, permisos exactos, egreso bloqueado y persistencia. Son resultados de ejecuciones identificadas, no un sello de seguridad ni una garantía de otros entornos.

[Resultados y límites de Semana 6 →](docs/evidence/SEMANA_06_verificacion.md)

<details>
<summary><strong>Ejecutar pruebas e integración</strong></summary>

```powershell
docker build --target test -t ixtli:test .
docker run --rm --network none --read-only --tmpfs /tmp:rw,noexec,nosuid,size=64m --cap-drop ALL --security-opt no-new-privileges:true ixtli:test python -m pytest -q -p no:cacheprovider tests
```

Con Compose encendido y Python en el host:

```powershell
python tests/verify_week5.py
```

Las verificaciones de integración agregan fixtures y reinician exclusivamente el grupo configurado, conservando el volumen. Revisa sus opciones antes de ejecutarlas contra otra instancia.

</details>

## Seguridad y fronteras del MVP

**Denegación por defecto.** La autorización tiene vigencia de una hora y está ligada al activo exacto, al modo y a la huella del catálogo. Certificados no admite repositorios. La apariencia no concede permisos.

**Datos sintéticos.** `PASSIVE_PROD` usa fixtures offline. `LAB_VERIFY` es un laboratorio sintético opcional por Unix socket, con destino y aprobación independientes; se habilita mediante los overrides de pruebas.

**Host confiable.** La API se expone en loopback y no tiene autenticación multiusuario. Los procesos locales pueden acceder a ella. Host y Docker forman parte de la frontera de confianza.

<details>
<summary><strong>Controles y límites técnicos</strong></summary>

- Worker sin red; usuario 10001, raíz de solo lectura, capacidades eliminadas y `no-new-privileges`.
- App con perfil seccomp derivado de `moby/profiles`. No se afirma cumplimiento CIS ni auditoría completa.
- SQLite con WAL, claves externas y migraciones v1–v4.
- Lease de 30 segundos, máximo tres reclamaciones y fencing por intento. No garantiza una única ejecución de efectos externos futuros.
- Retención sintética de siete días, configurable entre 1 y 30. No acredita borrado forense.
- Laboratorio opcional: `tests/compose.lab.yaml` y `tests/compose.s4.yaml`.

[Controles y decisiones de Semana 4 →](docs/decisions/S4_controles_sinteticos.md)

</details>

<details>
<summary><strong>Referencia breve de API</strong></summary>

| Método | Ruta | Función |
| :--- | :--- | :--- |
| GET | `/api/health` | Salud observada de API y worker. |
| GET | `/api/jobs` | Trabajos y resultados disponibles. |
| GET | `/api/events` | Bitácora persistente. |
| POST | `/api/authorizations` | Registrar autorización explícita. |
| POST | `/api/jobs` | Crear un trabajo autorizado. |
| POST | `/api/jobs/{id}/cancel` | Solicitar cancelación. |

</details>

## Explora el proyecto

```text
IXTLI/
|-- backend/src/ixtli/    API, politicas, evidencia y worker
|-- frontend/            React, TypeScript y recursos autoalojados
|-- tests/               Contratos, fixtures e integracion
|-- security/            Perfil seccomp y licencia
|-- scripts/             Preparacion de clave local
|-- docs/                Requisitos, decisiones y verificaciones
|   `-- assets/          Portada y capturas del README
|-- compose.yaml         Instancia local
`-- DESIGN.md            Sistema visual aprobado
```

| Documento | Para qué sirve |
| :--- | :--- |
| [Arquitectura](docs/architecture/README.md) | Entender módulos y recorrido de ejecución. |
| [Decisiones](docs/decisions/README.md) | Consultar elecciones técnicas y consecuencias. |
| [Diseño](DESIGN.md) | Conservar identidad, temas, movimiento y accesibilidad. |
| [Especificación](docs/requirements/SEMANA_02_especificacion_v0.1.md) | Revisar requisitos y alcance. |
| [Capacidades de Semana 5](docs/requirements/SEMANA_05_capacidades_1_2.md) | Descubrimiento y certificados sintéticos. |
| [Plan de Semana 6](docs/requirements/SEMANA_06_capacidades_3_4.md) | Postura de correo y servicios indexados. |
| [Puntos de recuperación](docs/operations/SEMANA_06_recuperacion.md) | Commits, imagen y backup SQLite previo. |
| [Materiales de terceros](THIRD_PARTY_NOTICES.md) | Licencias y atribuciones. |

<details>
<summary><strong>IXTLI, también en la terminal</strong></summary>

```text
 ___ __  __ _____ _     ___
|_ _|\ \/ /|_   _| |   |_ _|
 | |  >  <   | | | |    | |
 | | / /\ \  | | | |___ | |
|___/_/  \_\ |_| |_____|___|

  La evidencia abre el camino.
```

</details>

### Lo siguiente

Ingesta real, conectores a proveedores, modelos de IA operativos, priorización completa, publicación y multiusuario siguen **pendientes**. Cualquier ampliación debe conservar autorización explícita, trazabilidad y distinción entre señal e incertidumbre.

Herramientas del asistente, skills, grafos, runtime, credenciales y documentos personales quedan fuera de Git. El código propio aún no tiene una licencia de distribución elegida; las licencias de terceros se conservan.

---

<div align="center">

**IXTLI · La evidencia abre el camino.**

*Obsidiana en el fondo. Claridad en las decisiones.*

</div>
