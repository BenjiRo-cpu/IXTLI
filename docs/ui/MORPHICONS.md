# Iconos de estado — Morphicons en IXTLI

Implementado e inspeccionado el 14/10/2026, America/Mexico_City. Punto anterior de recuperación: `402cefa082b2f7691d16b2c8406eef0453b56055`.

## Alcance y decisión visual

Microtransiciones para comunicar apertura y cierre, con la identidad y los contratos del producto existentes. Morphicons 1.7.1 está fijado en package.json y package-lock.json; se instaló desde npm con scripts desactivados. Se usan paths propios, sin otra biblioteca de iconos.

| Before | After | Why |
| --- | --- | --- |
| Chevron que rota mediante CSS | Transformación down/up mediante Morphicons | Comunicar el estado sin superponer dos animaciones |
| Información siempre muestra i | i → cierre dentro del marco octagonal | Mostrar que el mismo control permite cerrar el panel |
| Preferencia de teclado aplicada solo a CSS | Evento de modalidad y política inmediata en el motor JS | Conservar la respuesta inmediata con teclado |
| Movimiento reducido limitado a CSS | reducedMotion=user en Morphicons | Evitar animación de paths cuando el sistema la desactiva |

La piedra facetada de Apariencia conserva sus facetas y colores. Los indicadores de selección, Opciones de demostración, resultados y barrido de obsidiana no incorporan nuevos morphs. Backend, API, consentimiento y almacenamiento no cambian.

## Implementación

`MorphingIcon.tsx` mantiene paths y spring en ámbito de módulo. Cambiar el estado de apertura cambia la prop icon; el polling y renders sin cambio de estado mantienen su identidad. Física: stiffness 1200, damping 65. El motor determina cuándo alcanza reposo; no se promete una duración fija. Una muestra observada mediante mutaciones del atributo d registró aproximadamente 270 ms para el chevron y 266 ms para información → cierre.

`useInputModality` conserva el atributo raíz data-input y notifica sus cambios con el evento ixtli:inputmodality. El wrapper se suscribe mediante useSyncExternalStore; con teclado utiliza reducedMotion=always y con puntero reducedMotion=user. El snapshot de servidor no requiere document: el SVG inicial se renderiza estático en SSR.

Los SVG son decorativos: aria-hidden=true, focusable=false y dimensiones constantes. Radix conserva los roles, selección, foco y cierre de los controles. El botón de información anuncia Acerca de IXTLI cerrado y Cerrar información de IXTLI abierto. Se retiró la rotación CSS del chevron para evitar doble movimiento.

## Verificación ejecutada

| Comprobación | Resultado |
| --- | --- |
| Presentación | 8 pruebas Node aprobadas |
| Renderizado SSR | 9 pruebas aprobadas: siete existentes y dos para SVG decorativo, geometría inicial, estados distintos y dimensiones constantes |
| TypeScript | Comprobación local aprobada |
| Build | TypeScript/Vite en Docker aprobado; bundle index-DVGORcBS.js e index-BVeVkKqD.css |
| Activación | Docker Compose reconstruido; app y worker healthy; volumen conservado |
| Puntero | Chevron abierto/cerrado e información/cierre; cambios sucesivos convergen al estado final |
| Teclado | Enter abre, End alcanza la última opción, Enter selecciona y Escape cierra; foco vuelve al disparador |
| Movimiento reducido | Emulación prefers-reduced-motion: intercambio canónico inmediato, overlay sin animación y reflejo oculto; emulación retirada |
| Formulario | Abrir/cerrar y cambiar apariencia conserva nombre y consentimiento; cambiar capacidad retira consentimiento y conserva nombre |
| Temas y adaptación | Oscuro/claro a 1280×900 y 390×844; panel y selector dentro de pantalla, sin desbordamiento de documento |
| Polling | Cero escrituras de paths de iconos durante el intervalo observado en reposo, con varios ciclos de consulta; mismo nodo SVG del fondo |
| Consola | Sin errores ni advertencias capturados durante la inspección |

La selección por teclado debe enviarse al elemento enfocado: enfocar artificialmente el contenedor listbox para pulsar Enter no selecciona una opción. Se repitió la comprobación desde la opción y se verificó la retirada de consentimiento. No fue necesario modificar Radix.

Inspección visual en una ronda conjunta de escritorio/móvil y una confirmación posterior de comportamiento. No hubo hallazgos visuales que exigieran otro lote de cambios. Se restauraron Sistema, tamaño de ventana y emulación; se retiró el observador temporal de mutaciones. No se creó ninguna evaluación nueva durante esta comprobación.

Capturas en `docs/evidence/`:

- ui-morphicons-dark-select.jpg
- ui-morphicons-dark-info.jpg
- ui-morphicons-light-info.jpg
- ui-morphicons-light-mobile.jpg
- ui-morphicons-dark-mobile.jpg

Las capturas muestran estados estáticos; el movimiento se comprobó además observando cambios reales de paths. Las medidas temporales son muestras del navegador de desarrollo, no un benchmark entre dispositivos. No se acredita toque físico, lector de pantalla ni certificación WCAG completa.

## Costo de bundle y licencia

Comparación del JavaScript compilado anterior y actual con gzip.compress de Python en el contenedor: 327.503 → 346.568 bytes sin comprimir; 104.502 → 112.717 bytes comprimidos. Incremento observado: 8.215 bytes gzip. Es una medida del bundle completo, no una promesa del tamaño de la biblioteca aislada.

Morphicons: MIT, copyright (c) 2026 Guillermo. [Fuente](https://github.com/guillermolg00/morphicons). La licencia completa se conserva en `frontend/public/licenses/morphicons-MIT.txt` y se distribuye en `/licenses/morphicons-MIT.txt`. El resto del frontend conserva sus licencias; ver [avisos](../../THIRD_PARTY_NOTICES.md).

## Reproducción y recuperación

```powershell
node frontend/scripts/test-presentation.mjs
node frontend/scripts/test-ui.mjs
node frontend/node_modules/typescript/bin/tsc --noEmit -p frontend
docker compose build
docker compose up -d --wait
```

Las 113 pruebas backend corresponden a la verificación anterior; no se repitieron para este cambio exclusivo de frontend. No se atribuye esa ejecución a este incremento.

El commit de este incremento se identifica con `git log --oneline --grep="feat: add accessible morphing control icons"`. Para recuperarse, revertir ese commit sobre un árbol limpio y reconstruir Docker. No se requiere restaurar SQLite ni borrar volúmenes. El punto anterior queda identificado por 402cefa; conservar cambios posteriores al decidir una reversión.
