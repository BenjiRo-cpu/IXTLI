---
name: IXTLI — Obsidiana y amatista
description: Investigación de superficie externa con evidencia trazable y alcance explícito.
colors:
  primary: "#B58AFF"
  primary-deep: "#453064"
  neutral-bg: "#080D0C"
  surface: "#19151F"
  foreground: "#E8EEE7"
  secondary-text: "#AAA0B5"
  mineral-edge: "#59436E"
typography:
  display:
    fontFamily: "IXTLIDisplay, Cormorant Garamond, Georgia, serif"
    fontSize: "clamp(38px, 4.4vw, 60px)"
    fontWeight: 400
    lineHeight: 1.1
    letterSpacing: "-0.035em"
  body:
    fontFamily: "Segoe UI, sans-serif"
    fontSize: "15px"
    lineHeight: 1.7
  label:
    fontFamily: "Segoe UI, sans-serif"
    fontSize: "12px"
rounded:
  surface: "14px"
  control: "8px"
spacing:
  compact: "12px"
  group: "22px"
  surface: "27px"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "#21122F"
    rounded: "{rounded.control}"
    padding: "13px 19px"
---

## Overview

**Creative North Star: "La evidencia abre el camino."**

Dirección visual aprobada por Javier el 2 de octubre de 2026: interfaz oscura, limpia, con fracturas sutiles de obsidiana y acentos amatista. Identidad mexica contemporánea mediante lettering y geometría escalonada, con la tarea como protagonista.

La referencia implementada es la maqueta académica una maqueta académica local, conservada fuera del repositorio, disponible localmente en el puerto 8092 mientras el servidor está activo. El diseño se integró en frontend/src/main.tsx y frontend/src/style.css. La aplicación local del puerto 8080 usa la API y el worker reales; la maqueta del puerto 8092 sigue siendo una simulación.

**Regla de verdad funcional.** Los controles visibles corresponden a capacidades implementadas. El MVP usa datos sintéticos; los resultados de la maqueta son simulaciones explícitas. La apariencia no acredita aislamiento, cifrado, aprobación ni resultados.

## Colors

Amatista luminosa para la acción principal y el foco. Morado profundo para selección. Fondo obsidiana y superficies ligeramente más claras sostienen texto hueso y secundarios verdes grisáceos. El borde mineral delimita formularios sin halos luminosos.

**Regla del acento.** El amatista indica dónde actuar o qué está seleccionado; no rellena grandes regiones decorativas. FOUND, NO_SIGNAL y UNKNOWN deben conservar etiquetas legibles, sin depender solo del color. UNKNOWN no se representa como éxito ni vulnerabilidad confirmada.

## Typography

Cormorant Garamond variable autoalojada para titulares; licencia OFL junto al archivo de fuente en la maqueta. El nombre interno es IXTLIDisplay. El wordmark IXTLI se dibuja en SVG y no depende de una fuente comercial.

Segoe UI es la fuente de interfaz observada en la maqueta; una sustitución futura deberá conservar legibilidad, medidas y estados. La inspiración angular se concentra en la marca. Texto general, advertencias y controles deben ser fáciles de leer. Monoespaciada únicamente para identificadores, direcciones y datos técnicos si se necesita.

## Layout

Superficie de operación con navegación lateral y región central de hasta 820px. Escritorio: navegación de 220px; bajo 850px, rail de 78px; bajo 540px, navegación superior compacta. Controles se reorganizan en móvil, sin comprimir etiquetas para mantener una fila.

La navegación lateral permanece anclada arriba y ocupa la altura de la pantalla (100dvh); el contenido central se desplaza independientemente de su posición. En pantallas de hasta 540px se transforma en navegación superior compacta, anclada arriba y con altura automática. En ventanas bajas, la navegación puede desplazarse internamente para mantener accesibles sus opciones. El fondo de obsidiana permanece fijo al viewport mientras se recorre el formulario.

El flujo principal selecciona activo, capacidad y escenario; después recoge operador y aprobación explícita. Trabajos y evidencia son secundarios consultables. La bitácora real debe conservar acceso visible al integrar el diseño al frontend.

## Elevation & Depth

Profundidad mediante tono y un borde fino, sin tarjetas flotantes o sombras verdes. Fracturas de obsidiana como geometría vectorial decorativa fija, trazos poco contrastados y pequeñas facetas translúcidas. Sin fotografías pegadas. Un barrido luminoso recorre exclusivamente las líneas de arriba hacia abajo cada 7 segundos, con pausa entre ciclos; las facetas quedan estáticas. Movimiento reducido oculta el barrido.

**Regla del mineral discreto.** Las fracturas se perciben alrededor de la tarea; las superficies de entrada son suficientemente opacas para que no interfieran con texto ni foco. Los vectores decorativos tienen `aria-hidden` y no capturan eventos.

## Shapes

Superficies curvas moderadas, controles más compactos y geometría escalonada de inspiración arquitectónica. Iconos SVG de trazo consistente. La estrella y el ojo fueron descartados por el usuario; no reintroducirlos.

## Components

- **Evaluación autorizada:** activo exacto, capacidad y escenario sintético. Dominio raíz, subdominios, IP y repositorios tienen alcances independientes.
- **Capacidades:** descubrimiento y correlación (`asset_discovery`), certificados y CT (`certificate_evidence`). Repositorios no admitidos por certificados. No añadir modelos de IA o razonamiento como controles operativos hasta contar con integración real.
- **Aprobación:** nombre del operador y checkbox explícito. Cambiar activo, capacidad o escenario reinicia su selección. Botón deshabilitado mientras falten requisitos. En la maqueta la aprobación no se guarda ni produce ejecución.
- **Modos:** PASSIVE_PROD sobre conjuntos sintéticos en el MVP actual. LAB_VERIFY se muestra solo cuando el backend lo habilita, con su destino y aprobación independientes; no lo simula esta maqueta.
- **Trabajos:** conservar estados reales, cancelación donde corresponda y mensajes de error recuperables al integrar. La maqueta solo conserva simulaciones en memoria hasta recargar.
- **Evidencia:** mostrar hallazgo, fuente, fecha del conjunto, observaciones y FOUND / NO_SIGNAL / UNKNOWN. La evidencia histórica no acredita el estado actual del activo.
- **Conexión:** API y worker deben reflejar estado observado. No reemplazarlo por sellos de seguridad inventados.

Foco visible amatista con separación del borde. Caret y scrollbar tematizados. Acción de pulsación breve (160ms), cambios de color discretos (180ms) y movimiento reducido respetado. Evitar movimiento ornamental repetitivo durante trabajo.

## Do's and Don'ts

- Mantener la leyenda de demostración sintética y distinguir maqueta de ejecución real.
- Preservar estados vacío, error, conexión, pendiente, cancelado y completado al integrar con el MVP.
- Usar etiquetas específicas y autorización comprensible antes de ejecutar.
- No inventar métricas, usuarios activos, niveles de integridad ni afirmaciones de cifrado.
- No inferir autorización de otros activos ni tratar UNKNOWN como una evaluación favorable.
- No introducir estrellas, ojos, texturas ruidosas o resplandor permanente.
- No publicar ni persistir información de esta maqueta como evidencia técnica.


## Apariencia Claro / Oscuro / Sistema

Integrada al frontend real del puerto 8080 el 2 de octubre de 2026. Primer inicio: Sistema; sigue los cambios del dispositivo. Las elecciones manuales tienen prioridad y se guardan con ixtli.appearance, independiente de ixtli.mock.appearance. El script previo a React aplica data-theme y color-scheme sin destello; almacenamiento inválido o bloqueado usa Sistema y permite cambios de sesión.

Claro: fondo #FFFBF3, superficies #FFFFFF, texto #30261A, secundarios #726047, acción #8A5700, selección #FAEAC7 y bordes #DFCBA6. Oscuro conserva obsidiana y amatista. La variante hueso fue descartada.

El menú accesible anuncia la selección, admite flechas, Home/End, Escape y cierre exterior. Cada opción lleva una piedra facetada en punta de lanza: ámbar, amatista o ambas para Sistema. El botón refleja el tema aplicado. Información usa un marco octagonal. Cambiar apariencia conserva el formulario y la aprobación; no modifica políticas ni API.

Los SVG locales se insertan como arte vectorial estático para heredar variables semánticas. Facetas estáticas y barrido descendente exclusivo sobre líneas cada siete segundos; movimiento reducido lo oculta.

El fondo vectorial queda fijo al viewport mientras el formulario y el documento se desplazan sobre él. El SVG ajusta su recorrido a la pantalla sin recortar el barrido; los trazos conservan su grosor mediante non-scaling-stroke.

El arte SVG usa objetos de marcado estables entre renders. La consulta de API cada dos segundos no reemplaza sus nodos ni reinicia el barrido de siete segundos. Verificar continuidad durante varias actualizaciones, no solo altura del fondo.
