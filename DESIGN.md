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

### Authorization and plain-language navigation

Versión visual 0.5: Nueva evaluación, Mis evaluaciones, Qué puedo revisar, Resultados e Historial. Mis evaluaciones muestra recurso, tipo, fecha, estado y cancelación; Resultados permite consultar una evaluación concreta y comprender su conclusión. El catálogo de la API sigue siendo la autoridad sobre operaciones y recursos compatibles; las etiquetas cotidianas se resuelven en el frontend por identificador de operación.

El formulario usa Qué quieres revisar, Recurso que autorizas y Tu nombre. Las opciones son Sitios y recursos relacionados, Certificados del sitio, Configuración del correo y Servicios registrados. Opciones de demostración es un details nativo cerrado en el primer inicio; abrirlo no invalida consentimiento. El modo elegido se explica fuera del desplegable. LAB_VERIFY, cuando se habilita, sigue requiriendo ambas aprobaciones visibles. Cambiar recurso, operación, escenario o modo invalida los consentimientos; apariencia y navegación conservan formulario. Iniciar revisión de ejemplo describe el alcance actual, sin presentar evaluación de recursos reales.

### Plain-language results and technical view

La capa presentation.ts centraliza términos, fechas, motivos y recuperación de errores. QUEUED/RUNNING/COMPLETED/FAILED/CANCELLED se presentan como En espera/En curso/Finalizada/No se pudo completar/Cancelada. La conclusión se muestra aparte: Hay aspectos por revisar, Sin señales para revisar en estos datos o No hay información suficiente para concluir. Finalizada describe procesamiento, no seguridad.

El resumen utiliza las razones y observaciones originales. Correo agrupa Reglas de envío, Tratamiento del correo no reconocido y Configuración de la firma del correo; servicios usa nombres cotidianos. Fecha de inicio, fecha del conjunto y fechas de observación se distinguen y se muestran en es-MX con zona del dispositivo. La cobertura completa se limita a los datos del ejemplo y no al recurso entero. No se muestran siglas, políticas, bits, parser ni identificadores internos como explicación principal.

Vista técnica es una pantalla secundaria dentro de Resultados, no un modo de permisos ni una sexta sección. Mantiene el identificador seleccionado al ir/volver; muestra resultado original escapado como texto, campos de ejecución, respuesta de health, último error de sesión e historial original. Volver al resumen restaura foco al acceso Vista técnica. Los valores desconocidos no se interpretan como conclusiones favorables. Un resultado ausente de una evaluación finalizada se explica sin deducir la causa; un resultado inválido no derriba la interfaz. Los registros antiguos sin adapter_result se presentan como registros anteriores, conservando su contenido técnico.

Resultados usa tipografía de cuerpo para la conclusión, grupos separados sin tarjetas anidadas y metadata secundaria legible. El acceso técnico tiene fondo transparente y objetivo de 44 px. Opciones largas de Radix se ajustan a varias líneas. La navegación móvil conserva desplazamiento horizontal; el documento no desborda. Historial traduce eventos y motivos conocidos sin copiar mensajes crudos al resumen. Datos originales se conservan en la vista técnica, sin modificación de API/SQLite, HMAC o evidencia.

### Motion and job feedback

Los selectores usan Morphicons 1.7.1 para transformar el chevron entre abierto y cerrado; Información transforma su interior de i a cierre conservando el marco octagonal. Los paths propios viven en `MorphingIcon.tsx`, con tamaño estable, trazo heredado y SVG decorativo; la etiqueta accesible pertenece al botón. El botón de Información cambia su nombre a Cerrar información de IXTLI mientras está abierto. La piedra de Apariencia y el barrido de obsidiana conservan su implementación.

La física compartida usa stiffness 1200 y damping 65, sin rotación CSS superpuesta. La duración depende del motor, no de un timeout fijo; la muestra inspeccionada se estabilizó en aproximadamente 270 ms. `reducedMotion="user"` respeta el sistema y la modalidad de teclado fuerza `always`, con intercambio inmediato. `useInputModality` comunica los cambios a los iconos mediante un evento; paths y configuración estables evitan reiniciar el morph por polling. Inspección y límites: [Morphicons](docs/ui/MORPHICONS.md).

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

## Integración de identidades y repositorios — S7

Las seis capacidades usan el mismo formulario y los mismos componentes. En resumen, los recursos simbólicos aparecen como «Identidad de ejemplo» y «Repositorio de ejemplo»; la autorización conserva su identificador exacto en el backend. El selector de resultados incluye el tipo de ejemplo para distinguir revisiones del mismo minuto.

Resultados separa inicio de evaluación, exportación del ejemplo, corte de información y fecha de cada observación. Las categorías de identidad se explican sin mostrar contraseñas; repositorios distingue clave de ejemplo, marcador inocuo en documentación y contexto insuficiente. Ninguna señal confirma compromiso, gravedad o situación actual. La Vista técnica muestra exclusivamente la proyección redactada y sus huellas, nunca contenido original.

Estado BLOCKED se presenta como «No autorizada» con recuperación mediante nueva evaluación y consentimiento. Se preservan paleta, composición, scroll, tipografía, controles Radix, piedras, Morphicons y barrido SMIL descendente de siete segundos. Ver [acta S7](docs/evidence/S7_fase_4_2026-10-21.md) para comprobaciones y límites de la inspección.

## Revisión guiada — S8/Fase 7

El formulario permite **Cómo quieres revisar: Una comprobación / Revisión guiada**. Se conserva el selector Radix y el resto de la identidad. Guiada reúne las capacidades compatibles del catálogo para un recurso exacto; se ofrece sólo si health anuncia workflow sintético v2. Su descripción explica que las decisiones son simuladas. El consentimiento nombra el flujo guiado; cambiar flujo, alcance, escenario, modo, operador o contrato lo retira. Apariencia, navegación y apertura de menús no. LAB conserva su flujo individual y aprobación adicional.

Los campos se deshabilitan durante envío. La intención guiada mantiene autorización y clave opaca sólo en memoria para reintentar tras pérdida de respuesta; una intención nueva tiene otra clave. No hay permisos persistidos en el navegador. Desconexión conserva los campos y consentimiento, pero no permite iniciar guiada sin contrato disponible.

El seguimiento muestra **N de M comprobaciones terminadas**, contando filas reales, sin porcentaje artificial. Cancelar tiene estado de envío; cuando desaparece la acción, el foco vuelve a Ver resultado del mismo trabajo. La consulta cada dos segundos no remonta el fondo ni reinicia feedback ya visto.

Resultados agrupa **Lo que se revisó** en disclosures nativos, con nombre de comprobación y conclusión visible. Al abrir, se reutiliza la explicación individual sin repetir recurso, título ni fecha de ejecución. Fechas de exportación, corte y observación mantienen etiquetas propias. Los grupos usan separadores y tipografía de cuerpo; sin tarjetas anidadas. Chevron SVG decorativo y foco visible; objetivos mínimos de 44px, texto ajustable en móvil.

La conclusión guiada requiere resultado y referencias coherentes con todos los pasos vigentes. Ausencia, expiración, versión desconocida, error o cancelación no se convierten en una negativa favorable. El origen sintético y los límites de interpretación permanecen visibles. V1 se identifica como revisión anterior sin inferencia; v2 como simulación. Pasos, referencias originales, reservas y unidades ficticias están en Vista técnica, con advertencia de que no son cargos AWS. Volver conserva selección y foco.

Ronda conjunta aprobada: «Sí, se entiende; conservarlo». Dos rondas visuales acotadas, claro/oscuro escritorio/móvil, ventana baja, reflujo 2× emulado, teclado y movimiento reducido; sin desbordamiento de documento. Contraste principal/secundario sobre superficie: oscuro 15.25/7.19, claro 14.81/6.04. Sin certificación WCAG integral ni toque/lector físico. Barrido y nodos SVG de siete segundos conservados. [Evidencias de Fase 7](docs/evidence/S8_fase_7_2026-10-21.md).


## S9 Fase 6 — resumen derivado validado, despliegue pendiente

Implementado en el ensayo, no desplegado en 8080. «Qué conviene revisar primero» aparece después del resultado original, con aviso experimental, abstención, observación, significado y lo que falta comprobar. Sin puntuaciones, bandas o Top 3 inventado. Lista editorial sin tarjetas anidadas, tokens existentes, fechas de snapshot separadas de ejecución. Identificadores, versiones, referencias y componentes null se reservan a Vista técnica, con «No calculado» y criticidad empresarial desconocida.

Aprobación real del lenguaje: «Sí, se entiende; conservarlo». El bloqueo inicial del navegador se resolvió y se completaron claro/oscuro en escritorio y móvil emulado, ventana baja, reflujo equivalente a 200 %, teclado/foco y reduced-motion. Capturas finales y límites de emulación en docs/evidence/S9_fase_6_2026-10-22.md. Contraste mínimo de colores computados frente a extremos de superficie: claro 5.63:1, oscuro 7.02:1. Zoom nativo y hardware físico no acreditados.

La ronda encontró un overlay Radix cerrado que seguía visible al cambiar modalidad/movimiento. Los overlays cerrados no interceptan puntero; en teclado/reduced-motion una salida de opacidad de 0.001 ms conserva el evento que permite desmontar/restaurar foco, con respuesta prácticamente inmediata. El cierre normal conserva sus 120 ms. La confirmación verificó cero menús tras Escape y foco en Apariencia; Enter abre Vista técnica y regresar devuelve su foco. Producto 8080 sigue F5: la revisión automática exige autorización explícita antes de desplegar F6.

El polling no crea entradas animadas nuevas: mismo árbol y keys de hallazgo estables. El selector resumen/técnica y el formulario permanecen en el estado de App. GET cancelable al cambiar evaluación, invalidación de datos ajenos/desconectados/vencidos y anuncio moderado del mensaje, sin pedir consentimiento adicional o iniciar trabajo. [Acta F6](docs/evidence/S9_fase_6_2026-10-22.md).


Actualización de entrega 22/10/2026: F6 desplegada y verificada en 8080 con autorización explícita; app/worker saludables, HTTP 200 y datos históricos conservados. El bloqueo de despliegue anterior está resuelto. F7 permanece preparada y requiere aprobación independiente; no se ha iniciado. Véase el cierre del acta F6.


## S9 F7 — límite experimental verificado

Evaluación sintética final completada sin superar mejora Brier/precisión. Conservar lenguaje aprobado F6 y abstención explícita, componentes numéricos ausentes y sin bandas/ranking. F7 sólo aporta evaluación offline; ninguna modificación visual u operativa. Resultados no equivalen a probabilidad de compromiso o gravedad. Acta: docs/evidence/S9_fase_7_2026-10-22.md.
