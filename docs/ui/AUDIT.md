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

