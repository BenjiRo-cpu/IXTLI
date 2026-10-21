# Auditoría UI y pulido — 2 de octubre de 2026

Alcance: cinco secciones de IXTLI, sin cambios de API ni políticas. Inspección inicial de código; los resultados visuales e interactivos se registran después de construir. No se ejecutó el detector automático de Impeccable: motor no instalado en una ruta accesible. Las guías locales de Impeccable y Emil se aplican manualmente.

| Prioridad | Before | After | Why |
| --- | --- | --- | --- |
| P2 | Select nativo, menú controlado por navegador | Radix Select con tema, portal y límites de viewport | Coherencia visual y menús sin recorte |
| P1 | Información sin Escape/cierre exterior ni foco gestionado | Radix Popover con nombre y descripción | Evitar paneles difíciles de cerrar con teclado |
| P2 | Controles de cabecera de 34–36 px | Objetivos mínimos de 44 px | Uso táctil |
| P2 | Apariencia e información pueden abrirse juntas | Panel de cabecera mutuamente exclusivo | Evitar solapamientos |
| P2 | CSS de componentes inexistentes de la maqueta | Paletas separadas y estilos por componente | Evitar cascadas imprevistas |
| P2 | Montaje de secciones abrupto y sin feedback de trabajo | Entradas breves y señal por cambio efectivo | Continuidad sin repetir cada polling |
| P2 | Trabajos y bitácora sin encabezado principal | Un h1 por sección | Jerarquía semántica |

Se preservan permisos exactos, exclusión de repositorios en certificados, aprobación independiente de laboratorio, SVG estable y modos claro/oscuro/sistema. No se asigna un puntaje WCAG ni se afirma certificación por esta revisión parcial.

Movimiento: pulsación 120 ms, apertura 180 ms, cierre 120 ms, sección 220 ms y estado 160 ms. Teclado y movimiento reducido responden inmediatamente. Estado observado inicial no se anima; nuevos trabajos y nuevas firmas estado/resultado se anuncian una vez durante la sesión.

Primitivas Radix fijadas: Select 2.3.7, Dropdown Menu 2.1.24 y Popover 1.1.23. Sin biblioteca adicional de animación. Referencias: documentación oficial de Radix y skills locales excluidas de Git.

## Validación

| Comprobación | Resultado y evidencia |
| --- | --- |
| TypeScript / Vite | Compilación Docker aprobada; 106 módulos; JS 99.82 kB gzip y CSS 3.64 kB gzip. Vite ignora las directivas use client de Radix en esta SPA. |
| Pruebas existentes | 52 pytest aprobadas; una advertencia de deprecación httpx/Starlette. |
| Cinco secciones | Evaluación, Trabajos, Activos, Evidencia y Bitácora inspeccionadas; encabezados y resultado LAB visibles. |
| Claro / oscuro y móvil | Capturas en 1280×900 y 390×844. Menús y objetivos de cabecera de 44 px. Sin desbordamiento horizontal observado. |
| Ventanas bajas | Menú de escenario dentro de 800×420; capacidad dentro de 640×450, con límite y desplazamiento internos. |
| Teclado | Flechas, End, Enter, escritura por inicial, Escape y retorno de foco del popover comprobados. Selección anunciada mediante roles option/menuitemradio y estado selected/checked. No prueba con lector de pantalla físico. |
| Autorización | Cambiar capacidad, activo y modo invalida aprobación. Cambiar apariencia conserva operador y aprobación. LAB exige ambas aprobaciones. |
| Ejecución / cancelación | Instancia aislada LAB_VERIFY: QUEUED → COMPLETED; segundo trabajo PASSIVE_PROD cancelado en cola → CANCELLED. Sin acceso a objetivos reales. |
| Vacío / errores | Trabajos vacío inspeccionado. Casos de error y política cubiertos por pytest; no se inyectaron fallos de red en la UI. |
| Movimiento | CSS computado confirma animation:none con teclado y movimiento reducido; barrido oculto en reducido. Nodo SVG backendNodeId 1264 conservado durante varias consultas y cambios de sección. |
| Feedback | Segunda revisión de código confirmó reinicio del badge por firma nueva y limpieza al volver a firma vista. No harness React de cambios sub-160 ms; confirmado estáticamente. |
| Revisión conjunta | Primera ronda de cuatro capturas y fuente; defecto de feedback corregido en un lote con flechas SVG; segunda revisión acotada aprobada. |

Límites pendientes: toque físico/simulado (Input.dispatchTouchEvent no disponible en este navegador), lector de pantalla real y zoom de navegador con reflujo al 200 %. Se probó escala de página 2 y viewport reducido de 640 px; no equivale a una certificación de zoom de texto. Los textos técnicos actuales se inspeccionaron; no se introdujeron opciones artificiales largas en producción.

LAB se probó temporalmente en 8080 porque la protección de origen existente rechaza el módulo en 8082. Se restauró la instancia habitual; los volúmenes persistentes se conservaron. La API y su protección no cambiaron.

Capturas locales, excluidas de Git: `.impeccable/review/ui-final-desktop-dark.png`, `ui-final-desktop-light.png`, `ui-final-mobile-dark.png` y `ui-final-mobile-light.png`. La revisión fue manual; no implica conformidad WCAG completa.



## Auditoría de lenguaje — 12 de octubre de 2026

Incremento frontend 0.5; lectura de las cinco secciones, código y navegación real en 8080. No se ejecutó detector Impeccable; motor local no instalado. Se aplicaron manualmente Impeccable/clarify y Emil. Sin cambios de backend, API, permisos, base ni dependencias. No se asigna puntuación WCAG global.

| Prioridad | Before | After | Why |
| --- | --- | --- | --- |
| P1 | Estados ingleses y UUID como información principal | Estados españoles e identificadores en Vista técnica | Comprensión sin interpretar códigos |
| P1 | Trabajos/Evidencia casi idénticos | Seguimiento en Mis evaluaciones y explicación por evaluación en Resultados | Funciones diferenciadas |
| P1 | SPF/DMARC/RSA/políticas sin contexto | Razones cotidianas, valores originales separados | Evitar conclusiones exageradas |
| P1 | Error: seguido de texto interno | Mensaje de problema y recuperación; detalle en vista técnica | Recuperación comprensible |
| P2 | COMPLETED sin resultado visible | Se explica que ya no está disponible sin inventar causa | Compatibilidad con registros anteriores |
| P2 | API/worker/SQLite y opciones de fixtures dominaban el recorrido | Estado general y opciones secundarias | Reducir carga cognitiva |

Primera ronda: desktop claro y móvil 390 px. Hallazgos: acceso técnico demasiado prominente y explicación global repetida cuando existe detalle. Corregidos en un lote: botón transparente y eliminación de la repetición. Segunda ronda: desktop oscuro/claro, móvil, ampliación CSS 200 % y detalle de correo. Sin desbordamiento observado. Usuario confirmó «Así está claro; conservarlo» durante la ronda conjunta.

Resultados: 8 pruebas de presentación + 7 de renderizado SSR con Node/TypeScript/React existentes; 113 pytest Windows y las mismas 113 Linux sin red. Compilación TypeScript local y TypeScript/Vite en Docker aprobadas. Cuatro revisiones positivas iniciadas desde el formulario y finalizadas; actor conservado y consentimiento retirado al ejecutar/cambiar selección. Apertura de opciones y cambio de apariencia conservaron consentimiento; teclado Enter/flechas/Escape y retorno de foco comprobaron selectores y vista técnica.

LAB: prueba de formulario con respuesta health de prueba interceptada solo en la pestaña; no se ejecutó ni habilitó laboratorio en el servidor principal. Con un consentimiento la acción seguía deshabilitada; con ambos quedó habilitada; volver a modo pasivo retiró consentimientos. Intercepción eliminada al terminar. El auxiliar de 8082 estuvo saludable, pero el módulo frontend fue bloqueado por la lista de orígenes existente, limitada a 8080; no se cambió esa política. Pruebas backend existentes cubren LAB_VERIFY. Auxiliar detenido sin borrar volúmenes.

Movimiento: nodo SVG conservó nodeId durante varios ciclos de polling; reducido ocultó el reflejo y devolvió animation:none en la sección. La selección se conservó al volver de Vista técnica. Zoom comprobado con CSS zoom:2 temporal, retirado después; no equivale a prueba manual del zoom nativo de todos los navegadores. Viewport y preferencias de emulación restaurados. No lector de pantalla físico ni toque real. Cancelación y error se comprueban en suite backend y presentación/SSR; no se declara cancelación interactiva nueva.

Contraste nominal de tokens de texto frente a superficies extremas: oscuro secundario 7.02:1 y principal 14.88:1; claro secundario 5.63:1 y principal 13.81:1. Son valores calculados, no una certificación de todos los fondos vectoriales o controles.

Ver detalle y reproducción en LENGUAJE_CLARO.md. Capturas en docs/evidence/ui-lenguaje-*.jpg. Avisos: Vite local no pudo resolver el binario opcional Rollup de Windows; build Docker pasó. Primer pytest dentro del sandbox se bloqueó y se detuvo; corrida con permisos adecuados aprobó. Advertencia httpx/Starlette y cache pytest de solo lectura en Linux no impidieron aprobación.

## Integración S7 — hallazgos confirmados y cierre (21/10/2026)

| Before | After | Why |
| --- | --- | --- |
| Tres resultados de una capacidad compartían etiqueta de minuto | Se incluye tipo de ejemplo, recurso y fecha | Permite distinguir opciones sin exponer ID |
| Metadatos ausentes de nuevas capacidades podían pasar como resultado legible | Se exige detalle del tipo y versión correspondiente | Evita presentar conclusiones sin datos interpretables |
| Placeholder inocuo de documentación se interpretaba como resultado inválido | GENERIC_ASSIGNMENT con contexto documental conserva NO_SIGNAL validado | Alinea frontend con contrato determinista real |
| Información describía sólo cuatro capacidades | Incluye identidad y repositorio | Mantiene ayuda coherente con catálogo v5 |
| BLOCKED aparecía como estado desconocido | No autorizada con acción de recuperación | Explica rechazo sin códigos internos |

Se verificaron escritorio oscuro 1280×900, móvil claro 390×844, ventana baja 1280×600 y reflujo 640×450. Menú móvil: alto 365.55px, borde inferior dentro de 844px y opciones ≥58.8px. Escape devuelve foco, typeahead enfoca identidad; selección técnica se conserva. Sin overflow horizontal. Movimiento reducido oculta reflejo y elimina entrada de sección. SVG conserva nodeId durante navegación/polling; duración SMIL declarada 7s intacta.

Zoom 2× emulado y reflujo equivalente revisados; no se acredita zoom nativo de todos los navegadores, toque físico ni lector de pantalla. Identidad y tokens de contraste permanecen iguales. Ronda conjunta: usuario aprobó conservar lenguaje. Capturas y contingencias en [acta S7](../evidence/S7_fase_4_2026-10-21.md).
