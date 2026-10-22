# Lenguaje cotidiano y vista técnica — IXTLI 0.5

Implementado y verificado el 12/10/2026, America/Mexico_City. El residente confirmó durante la revisión conjunta: «Así está claro; conservarlo». Esta actualización presenta la evidencia existente para una audiencia no técnica; no añade evaluación real, inferencia, niveles de gravedad ni garantías de seguridad.

## Recorrido

Nueva evaluación → consentimiento → Mis evaluaciones → Resultados → Vista técnica opcional. Qué puedo revisar prepara un recurso compatible; Historial explica la actividad registrada. Mis evaluaciones contiene seguimiento y acciones; Resultados consulta una evaluación por su recurso, revisión y fecha. La vista técnica conserva la selección y devuelve el foco al acceso al volver.

```mermaid
flowchart LR
 A["Preparar revisión de ejemplo"] --> B["Registrar consentimiento"]
 B --> C["Seguir la evaluación"]
 C --> D["Comprender el resultado"]
 D --> E["Consultar Vista técnica"]
 E --> D
 C --> F["Consultar Historial"]
```

## Vocabulario

| Código o término | Presentación principal | Límite |
| --- | --- | --- |
| asset_discovery | Sitios y recursos relacionados | Relaciones en fuentes de ejemplo, sin herencia de permisos |
| certificate_evidence | Certificados del sitio | Observaciones anteriores, no certificado servido hoy |
| email_posture | Configuración del correo | No prueba mensajes, remitentes o firmas |
| indexed_services | Servicios registrados | No prueba puertos, versiones ni vulnerabilidades actuales |
| QUEUED / RUNNING | En espera / En curso | Estado de ejecución |
| COMPLETED | Finalizada | No significa «seguro» |
| FAILED / CANCELLED | No se pudo completar / Cancelada | No convertir en conclusión favorable |
| FOUND | Hay aspectos por revisar | No confirma vulnerabilidad |
| NO_SIGNAL | Sin señales para revisar en estos datos | No acredita ausencia de riesgos |
| UNKNOWN | No hay información suficiente para concluir | Incertidumbre conservada |
| SPF / DMARC / DKIM | Reglas de envío / Tratamiento del correo no reconocido / Configuración de la firma del correo | Solo registros disponibles |
| COMPLETE | Se revisaron los datos incluidos en este ejemplo | No cubren todo el recurso |
| CLAIMED | Revisión iniciada | Evento traducido, mensaje original separado |

Siglas, UUID, modos, versiones, políticas, puertos y bits no encabezan el resumen. Los datos originales se muestran escapados como texto en Vista técnica, junto con health, último error de sesión e historial original. No hay control de permisos asociado a cambiar de vista.

## Contratos de presentación

presentation.ts recibe operaciones, estados y motivos ya calculados por el backend. Las etiquetas se mapean por identificadores; no se renderizan automáticamente las descripciones técnicas del catálogo en el recorrido principal. Los campos asset/operation/mode/scenario ya existen en GET /api/jobs; solo se tiparon en frontend.

readResult tolera ausencia, JSON inválido y estructura desconocida. Una fila de detalle inválida no rompe la aplicación ni se descarta silenciosamente para aparentar un resultado completo. Un registro antiguo sin adapter_result conserva su contenido en Vista técnica y se identifica como anterior. COMPLETED sin result se explica como resultado no disponible, sin afirmar por qué desapareció.

Las fechas usan Intl.DateTimeFormat es-MX y la zona del dispositivo. Se distinguen created_at, observed_at del conjunto y observaciones individuales; el resumen no convierte ingesta o ejecución en fecha de observación. No se alteran timestamps ni evidencia autenticada.

Errores conocidos se traducen con recuperación; detalles desconocidos no se copian al mensaje principal. RequestError conserva código y detalle en memoria de sesión para la vista técnica. Eventos desconocidos se explican de forma neutral, sin inventar causa. Originales permanecen en SQLite/API.

Abrir Opciones de demostración, cambiar apariencia o navegar conserva estado. Cambiar recurso, capacidad, escenario o modo retira consentimiento; LAB requiere dos checks independientes, fuera del details. La acción sigue utilizando authorizations y jobs sin modificar sus cuerpos. El recurso compatible se reajusta al cambiar capacidad, como antes.

## Verificación y evidencia

| Comprobación | Resultado |
| --- | --- |
| Node | 8 pruebas de mapeo/normalización y 7 de renderizado SSR aprobadas; sin dependencias nuevas |
| TypeScript | Comprobación local aprobada |
| TypeScript/Vite | Build Docker aprobado; bundle index-C8glFrIU.js / index-BsTxNpCQ.css |
| Backend | 113 pytest en Windows y las mismas 113 en Linux sin red; no sumar como 226 casos distintos |
| Formulario real | Cuatro revisiones positivas completadas: correo, relaciones, certificados y servicios; solo fixtures propios |
| Teclado | Enter/flechas/Escape, selección y retorno de foco; consentimiento se retira al cambiar ejemplo |
| Conservación | Actor retenido al ejecutar/navegar; abrir opciones y cambiar tema mantienen consentimiento; ejecución lo retira |
| Vista técnica | Identificador y datos originales disponibles; volver mantiene evaluación y foco |
| Temas y adaptación | Claro/oscuro, desktop 1280 px y móvil 390 px sin desbordamiento de documento; rail móvil tiene desplazamiento interno |
| Ampliación | CSS zoom:2 a 1280×720, sin desbordamiento; override retirado. No es certificación de zoom nativo de todos los navegadores |
| Movimiento | SVG con mismo nodeId tras varios polls; reduced motion oculta reflejo y elimina animation de sección |
| Contenido adversarial/antiguo | Tests SSR: datos malformados/ausentes, HTML escapado, sin IDs/siglas en resumen, motivos y estados desconocidos neutrales |
| Cancelación | Suite backend y renderizado del botón solo en QUEUED/RUNNING; no se afirma una cancelación interactiva adicional |
| LAB formulario | Respuesta health de prueba solo en la pestaña: un consentimiento no habilita; ambos habilitan; cambio de modo limpia. No se ejecutó LAB desde esa respuesta |

El laboratorio auxiliar de 8082 quedó saludable, pero su frontend no cargó por la protección de origen vigente, limitada a 8080. Se mantuvo esa política. La prueba de controles LAB se realizó con una respuesta health interceptada temporalmente en 8080 y retirada después; las pruebas backend existentes cubren ejecución LAB. Se detuvo el auxiliar sin borrar sus volúmenes. No se habilitó LAB en la instancia principal.

Capturas: ui-lenguaje-claro-escritorio.jpg, ui-lenguaje-oscuro-escritorio.jpg, ui-lenguaje-oscuro-movil.jpg, ui-lenguaje-claro-movil.jpg y ui-lenguaje-zoom-200.jpg, bajo docs/evidence. Imágenes de demostración, no evidencia de evaluación externa. Sin lector de pantalla físico ni toque real.

Dos rondas: la primera detectó acceso técnico demasiado prominente y explicación repetida. Se corrigió fondo del botón y duplicación de texto en un lote. La segunda comprobó los cambios; el residente confirmó comprensión y pidió conservarlos. Las guías Impeccable/Emil se aplicaron manualmente porque el motor Impeccable no estaba instalado.

Incidencias del entorno: Vite local no encontró el binario opcional Rollup Windows; build Docker aprobó con locks existentes. Primer pytest en sandbox se bloqueó y fue detenido antes de reiniciar con permisos adecuados. La advertencia httpx/Starlette y la cache de pytest en raíz de solo lectura de Linux no impidieron aprobar la suite.

## Reproducción y recuperación

```powershell
node frontend/scripts/test-presentation.mjs
node frontend/scripts/test-ui.mjs
node frontend/node_modules/typescript/bin/tsc --noEmit -p frontend
$env:PYTHONPATH='backend/src'
.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider --basetemp=runtime/pytest-copy-recheck tests
docker compose build
docker compose up -d --wait
```

Primer checkpoint a416ac6: versión anterior. 927de4f: capa de presentación y pruebas. cf0e37f: integración de vistas. Tercer checkpoint: commit «test: verify accessible plain-language UI and document behavior»; obtener su hash con git log -3 --oneline. Los commits son locales; no se publicó a GitHub.

Para volver al estado anterior conservando historia, revertir esos tres commits en orden inverso, usando sus hashes comprobados, y reconstruir Docker. Hacerlo desde un árbol limpio, preservando cambios posteriores si existen. No reset --hard ni down -v; este incremento no modifica esquema ni datos y no requiere restaurar SQLite. Los fixtures de verificación añadidos son historia de prueba y se mantienen con el volumen.

## Ampliación S7 — 21/10/2026

| Código original | Texto principal | Límite que se explica |
| --- | --- | --- |
| identity_exposure | Exposición de identidades | Reporte de ejemplo; no acredita acceso actual a la cuenta |
| repository_signals | Señales en repositorios | Contenido ocultado antes de persistir; clave sintética no verificada |
| PASSWORD_METADATA | Referencia a datos de contraseña (sin incluirla) | Sólo categoría; sin contraseña ni fragmentos |
| GENERIC_ASSIGNMENT + DOCUMENTATION_EXAMPLE | Marcador de ejemplo en documentación | No confundir placeholder admitido con señal desconocida |
| BLOCKED | No autorizada | Preparar nueva evaluación y renovar consentimiento |

La presentación valida metadatos tipados, cobertura, fechas y conteos. Una negativa parcial, un detalle ausente o versión desconocida no se convierten en resultado favorable. La decisión y el permiso siguen en backend. Las fechas de ejecución, exportación, corte y observación tienen etiquetas distintas.

12 pruebas de presentación, 10 SSR y puente con los 18 resultados API/worker correctos. Usuario aprobó «Sí, conservar este lenguaje» en ronda conjunta. [Acta, capturas y límites](../evidence/S7_fase_4_2026-10-21.md). Este apartado actualiza el estado posterior; los registros anteriores son evidencia histórica.

## Ampliación S8 — revisión guiada, 21/10/2026

| Concepto técnico | Texto de uso | Límite |
| --- | --- | --- |
| guided_review | Revisión guiada | Un recurso exacto, datos de demostración |
| Selección individual/guiada | Cómo quieres revisar | El flujo necesita su consentimiento específico |
| workflow_steps COMPLETED | N de M comprobaciones terminadas | Avance real, no porcentaje inventado |
| Referencias a pasos | Lo que se revisó | Cada explicación corresponde a evidencia vigente |
| scripted-context-v1 | Decisiones simuladas | No modelo real ni autorización otorgada por él |
| Presupuesto del proveedor | Unidades y coste simulados, en Vista técnica | No cargos ni precio AWS |
| Resultado incompleto/expirado | No contamos con todas las comprobaciones vigentes para explicar una conclusión | No equivale a ausencia de problemas |

Los eventos WORKFLOW_OBSERVE/PLAN/VALIDATE/EXECUTE/EVALUATE/FINALIZE se describen como avances de la revisión guiada, sin copiar códigos al Historial cotidiano. Motivos de detención tienen explicación neutral; desconocidos remiten a Vista técnica sin exponer mensajes arbitrarios.

34 tests frontend: 12 presentación, 10 SSR individual y 12 guiados/intención. Puente con 15 resultados reales API/worker y 15 fixtures v1 derivados; estos últimos no son ejecuciones históricas. Usuario aprobó «Sí, se entiende; conservarlo». Capturas, dos rondas y límites en el [acta Fase 7](../evidence/S8_fase_7_2026-10-21.md). Este registro no reemplaza las pruebas históricas anteriores.
