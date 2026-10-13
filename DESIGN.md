---
name: IXTLI — Obsidiana, amatista y ámbar
description: Investigación de superficie externa con evidencia trazable y alcance explícito.
colors:
  primary: "#b58aff"
  primary-hover: "#c9a8ff"
  selection: "#45306466"
  neutral-bg: "#080d0c"
  surface: "#19151f"
  control-bg: "#100d16"
  foreground: "#e8eee7"
  secondary-text: "#aaa0b5"
  mineral-edge: "#59436e"
  focus-edge: "#a586d0"
  on-primary: "#21122f"
  error: "#f3b3bd"
  light-bg: "#FFFBF3"
  light-surface: "#FFFFFF"
  light-primary: "#8A5700"
  light-primary-hover: "#704500"
  light-foreground: "#30261A"
  light-secondary: "#726047"
  light-selection: "#FAEAC7"
  light-edge: "#DFCBA6"
  light-error: "#992C39"
typography:
  display:
    fontFamily: "IXTLIDisplay, Georgia, serif"
    fontSize: "clamp(38px, 4.4vw, 60px)"
    fontWeight: 400
    lineHeight: 1.1
    letterSpacing: "-0.035em"
  title:
    fontFamily: "IXTLIDisplay, Georgia, serif"
    fontSize: "29px"
    fontWeight: 400
    lineHeight: 1.25
  body:
    fontFamily: "Segoe UI, sans-serif"
    fontSize: "15px"
    lineHeight: 1.7
  label:
    fontFamily: "Segoe UI, sans-serif"
    fontSize: "13px"
rounded:
  surface: "14px"
  overlay: "10px"
  control: "8px"
  option: "6px"
  tag: "5px"
spacing:
  compact: "12px"
  group: "22px"
  surface: "27px"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    rounded: "{rounded.control}"
    padding: "12px 18px"
    height: "44px"
  button-quiet:
    backgroundColor: "{colors.selection}"
    textColor: "{colors.foreground}"
    rounded: "{rounded.control}"
    padding: "12px 18px"
  input:
    backgroundColor: "{colors.control-bg}"
    textColor: "{colors.foreground}"
    rounded: "{rounded.control}"
    padding: "12px"
  card:
    rounded: "{rounded.surface}"
    padding: "27px"
  tag:
    backgroundColor: "{colors.selection}"
    rounded: "{rounded.tag}"
    padding: "6px 9px"
---

# Design System: IXTLI

## Overview

**Creative North Star: "La evidencia abre el camino."**

Dirección visual aprobada por Javier el 2 de octubre de 2026: interfaz limpia, con fracturas sutiles de obsidiana y acentos amatista en oscuro; papel claro y ámbar en claro. Identidad mexica contemporánea mediante lettering y geometría escalonada, con la tarea como protagonista. La variante hueso, la estrella y el ojo fueron descartados por el usuario.

El frontend real conserva la identidad de la maqueta académica separada. La aplicación usa API y worker reales sobre datos sintéticos del MVP; una apariencia cuidada no acredita aislamiento, cifrado, aprobación ni resultados. El estado operativo y la evidencia deben describir lo observado.

**Key Characteristics:**
- Obsidiana sutil y papel claro.
- Amatista y ámbar funcionales.
- Autorización explícita.
- Evidencia trazable.

## Colors

Amatista luminosa para acción y foco en oscuro; ámbar para los mismos roles en claro. Neutros cálidos y bordes minerales sostienen una lectura tranquila. Los colores del frontmatter son normativos; las variables semánticas de `frontend/src/theme.css` aplican cada apariencia.

### Primary

Amatista de acción y ámbar de acción indican dónde actuar. El color sobre acción mantiene legibilidad en cada apariencia. Selección y foco tienen tratamientos propios; el foco añade contorno separado del borde.

### Neutral

Obsidiana, superficie mineral y entrada oscura forman capas discretas. Papel claro, superficie blanca y entrada clara cumplen los mismos roles en claro. Texto principal, secundario y borde mineral permanecen diferenciados.

**The Acento funcional Rule.** El acento indica acción o selección; no rellena grandes regiones decorativas. FOUND, NO_SIGNAL y UNKNOWN conservan etiquetas legibles sin depender solo del color. UNKNOWN no representa éxito ni vulnerabilidad confirmada.

## Typography

Cormorant Garamond variable autoalojada, con nombre interno IXTLIDisplay, para titulares; Georgia como respaldo. El wordmark IXTLI se dibuja en SVG. Segoe UI sostiene texto y controles. La inspiración angular se concentra en la marca; advertencias, etiquetas y datos deben ser fáciles de leer.

La portada usa la escala display; encabezados de sección y títulos usan la escala title. Texto introductorio usa body y un máximo de lectura de 72ch. Campos llevan etiquetas de 13px y valores de 14px; estados y notas pequeñas conservan texto explícito. Monoespaciada únicamente para identificadores y datos técnicos si se necesita.

## Layout

Navegación lateral anclada arriba (220px, 100dvh) y contenido central de hasta 820px. Bajo 850px, rail de 78px; bajo 540px, navegación superior compacta con desplazamiento horizontal. En ventanas bajas la navegación se desplaza internamente. Los eventos pasan a dos columnas bajo 1000px y una bajo 540px; la cabecera se reorganiza bajo 650px.

El fondo vectorial permanece fijo al viewport. El contenido central se desplaza, con grupos separados y campos a ancho disponible. Superficies usan el espaciado surface; en móvil se reduce a 20px. Controles, opciones y navegación mantienen un objetivo mínimo de 44px. Texto largo de activos, evidencia y eventos se ajusta sin forzar desbordamiento.

## Elevation & Depth

Profundidad mediante tono y borde fino, sin tarjetas flotantes o sombras ambientales. Los overlays portados usan una capa superior (z-index 30), superficie opaca y el mismo borde mineral. El único relieve de opciones resaltadas es un borde interior de foco.

Fracturas de obsidiana como geometría vectorial fija, poco contrastada y con facetas estáticas. Un barrido luminoso recorre exclusivamente las líneas de arriba hacia abajo cada siete segundos, con pausa entre ciclos. El SVG conserva su grosor mediante non-scaling-stroke y su marcado estable evita que la consulta periódica reinicie el barrido.

**The Mineral discreto Rule.** Las fracturas rodean la tarea; entradas y overlays mantienen superficies legibles. Los vectores decorativos son aria-hidden y no capturan eventos. Movimiento reducido oculta el barrido.

## Shapes

Superficies curvas moderadas, controles compactos y geometría escalonada de inspiración arquitectónica. Los radios del frontmatter distinguen superficie, overlay, control, opción y etiqueta. Iconos SVG de trazo consistente; Apariencia usa una piedra facetada en punta de lanza, e Información un marco octagonal.

## Components

### Buttons and fields

Acción principal con acento y texto de contraste; alternativa discreta con fondo seleccionado y borde mineral. Entradas y selectores comparten superficie semántica, borde, radio y altura mínima. Foco visible con contorno de 2px y separación de 4px. Pulsación de puntero reduce la escala a .98; deshabilitado usa opacidad .4 y no responde a pulsación. Caret, selección y scrollbar siguen el tema.

### Shared selectors and overlays

Activo, capacidad y escenario usan Radix Select. Apariencia usa Radix Dropdown Menu con opciones radio; Información usa Radix Popover. Comparten borde mineral, opciones resaltadas, marca SVG de selección y overlay portado; las variables raíz heredan también fuera del árbol visual del formulario. Menús y selectores admiten navegación por teclado, flechas, Home/End, búsqueda por texto y Escape; Radix gestiona foco, cierre exterior, restauración al disparador y límites de colisión. Información incluye cierre explícito y relaciones accesibles de título/descripción.

### Appearance

Primer inicio: Sistema; sigue cambios del dispositivo. Claro y Oscuro manuales tienen prioridad y se guardan con `ixtli.appearance`, independiente de `ixtli.mock.appearance`. El script previo a React aplica data-theme y color-scheme sin destello; almacenamiento inválido o bloqueado usa Sistema y permite cambios de sesión. La piedra del disparador refleja el tema aplicado; cada opción representa ámbar, amatista o ambos. Cambiar apariencia conserva formulario y aprobación, sin modificar políticas ni API.

### Authorization and evidence

Evaluación con activo exacto, capacidad, escenario sintético, operador y aprobación explícita. Dominio raíz, subdominios, IP y repositorios tienen alcances independientes. Cambiar activo, capacidad o escenario reinicia aprobación; cambiar apariencia no la reinicia. Botón deshabilitado mientras falten requisitos. El catálogo recibido de la API ofrece cuatro capacidades mediante el mismo Radix Select: descubrimiento y correlación (`asset_discovery`), certificados/CT (`certificate_evidence`), postura de correo (`email_posture`) y servicios y tecnologías indexados (`indexed_services`). La descripción de cada capacidad acompaña al selector en texto secundario; sus activos compatibles delimitan las opciones del selector de autorización. Descubrimiento admite los cuatro tipos de activo sintético; certificados y servicios indexados admiten dominios, subdominios e IP; correo admite dominios y subdominios. Ningún activo vecino hereda autorización.

PASSIVE_PROD usa conjuntos sintéticos en el MVP. LAB_VERIFY aparece únicamente cuando el backend lo habilita, con destino y aprobación independientes. Trabajos mantienen estados reales, cancelación cuando corresponda y errores recuperables. Evidencia muestra hallazgo, fuente, fecha del conjunto, observaciones y estado textual; la evidencia histórica no acredita el estado actual del activo. API y worker reflejan conexión observada; la bitácora conserva acceso visible.

### Evidence details

Los trabajos con detalle de correo o servicios añaden una sección con nombre accesible debajo del resumen, compartida entre Trabajos y Evidencia. Un separador tonal y espacio de 20px distinguen el detalle sin otra superficie elevada. Encabezado en Segoe UI semibold (16px, interlineado 1.4), lista con separación de 16px y filas con borde discreto, radio control y relleno de 16px. Las cabeceras reúnen el dato principal y una etiqueta de estado, con ajuste a varias líneas; datos largos se parten para conservar el ancho disponible. Explicaciones usan 14px y metadatos secundarios 12px, ambos con interlineado 1.6. No añaden interacción ni movimiento propios.

Las etiquetas traducen FOUND como «Señal para revisión», NO_SIGNAL como «Sin señal» y UNKNOWN como «Desconocido». Cobertura y versión del parser preceden a las filas; «Completa en el snapshot» delimita la lectura al conjunto observado. Correo distingue SPF, DMARC y selectores DKIM conocidos, con motivo textual, política y modo de prueba cuando existen, tipo y bits de clave reportados, fecha de observación y aviso de `pct` legacy ignorado cuando corresponde. Describe checks de configuración soportados: las dependencias SPF sin resolver y la falta de selectores conocidos mantienen incertidumbre; no autentica mensajes ni verifica firmas.

Servicios muestra nombre, puerto/transporte, producto y versión reportados, motivo y fecha por observación. El estado vacío se refiere a la cobertura del conjunto y no demuestra ausencia global de exposición. Las observaciones indexadas no verifican puertos, versiones actuales ni CVE; una señal identifica interés para revisión, sin confirmar vulnerabilidad.

### Motion and job feedback

Puntero: pulsación 120ms, apertura 180ms, cierre 120ms, entrada de sección 220ms y respuesta de estado/color 160ms, con `cubic-bezier(.23,1,.32,1)`. Overlays se desplazan 4px con escala .98; secciones 4px y estados 2px. Trabajos animan únicamente firmas nuevas de id/estado/resultado; la consulta repetida no reinicia respuesta ni anuncios. El estado se anuncia con role=status y aria-live=polite.

**The Respuesta inmediata Rule.** La modalidad de teclado se registra en la raíz, también para overlays portados, y elimina transiciones, entradas animadas y escala de pulsación. Movimiento reducido elimina animaciones y transiciones y oculta el barrido. No añadir movimiento ornamental repetitivo durante trabajo.

## Do's and Don'ts

### Do:
- Do mantener la leyenda de datos sintéticos y distinguir maqueta de ejecución real.
- Do preservar estados vacío, error, conexión, pendiente, cancelado y completado.
- Do usar etiquetas específicas y autorización comprensible antes de ejecutar.
- Do compartir selectores, foco y tokens semánticos entre todas las apariencias.
- Do conservar formulario y aprobación al cambiar apariencia.

### Don't:
- Don't inventar métricas, usuarios activos, capacidades de IA, niveles de integridad ni afirmaciones de cifrado.
- Don't inferir autorización de otros activos ni tratar UNKNOWN como evaluación favorable.
- Don't introducir estrellas, ojos, texturas ruidosas o resplandor permanente.
- Don't publicar información de la maqueta como evidencia técnica.
- Don't reiniciar animaciones o anuncios por consultas sin cambios.
