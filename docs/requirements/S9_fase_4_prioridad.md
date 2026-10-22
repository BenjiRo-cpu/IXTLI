# S9 Fase 4 — severidad, exposición y orden técnico experimental

Propuesta preparada el 22/10/2026 tras [F3](../evidence/S9_fase_3_2026-10-22.md), autorizada mediante «Fase 4» e implementada ese día. **Motor conservador y ensayos verificados offline; F5 pendiente de aprobación.** [Acta F4](../evidence/S9_fase_4_2026-10-22.md). Seguir [plan S9](S9_plan_desarrollo.md), [interpretación](S9_interpretacion.md) y protocolo F2 inalterado. No hay rúbricas numéricas habilitadas ni prioridad calibrada.

## Entrega y límites

Crear módulo puro de prioridad y pruebas, sin API/worker/UI/SQLite, nuevas dependencias o inferencia externa. Separar C de validez de una afirmación, S de consecuencia potencial justificada y E de exposición demostrada; B permanece null. Ni C alta ni FOUND suministran por sí mismos S/E.

Crear tabla versionada por código F1 con requisito de evidencia para S y E, motivo codificado de ausencia y aplicabilidad. No asignar coeficientes numéricos a registros, nombres de recurso, versiones o categorías por intuición. Los exports/proyección experimental actuales no aportan por defecto la consecuencia ni exposición necesarias; esos casos deben devolver S/E/P null. Descubrimiento/CT informativos y observaciones inciertas no se priorizan.

La formulación candidata C×S×E se implementará únicamente para entradas numéricas explícitas, finitas y justificadas por un perfil experimental identificado, sin valores por defecto ni imputation. Las pruebas positivas usarán vectores numéricos construidos y declarados como tests del algoritmo, no una rúbrica calibrada. No se convertirá esa prueba aritmética en acreditación de severidades reales. Habilitar una regla numérica para datos del producto exige un perfil de rúbrica documentado con evidencia de calibración/revisión correspondiente; si aún no existe, se conserva abstención y se registra ese límite.

## Comportamiento verificable

1. Validar contrato/perfil, compatibilidad de código/clasificación y ausencia de B. Sólo REVIEWABLE con C/S/E presentes permite P. Desconocido no es cero; un cero explícito y justificado sí es valor presente.
2. Calcular producto reproducible sobre valores canónicos racionales; convertir a float finito sólo en salida. Registrar versiones y entradas usadas; no llamar al proveedor para completar componentes.
3. Separar calculables, informativos y pendientes. Orden descendente por P sin redondeo previo; empate por ID estable de hallazgo. Devolver hasta tres recomendaciones con motivo/referencias existentes, sin rellenar lugares.
4. Rechazar mezcla de recursos/evaluaciones, referencias inválidas o vencidas. Las garantías de HMAC/permiso deben verificarse al integrar en F5, no se atribuyen a una entrada estructuralmente válida.
5. Evaluar sensibilidad de vectores sintéticos variando cada componente ±5% relativo, acotado a [0,1], y registrar cambios de orden/empates. Es análisis de estabilidad experimental, no validación de umbrales.
6. No emitir bandas crítica/alta/media/baja sin umbrales evaluados y revisión experta documentada; no tocar el corpus de confianza congelado.

## Salida

Pruebas de producto/monotonía/cotas, null/cero, perfiles/códigos, no priorización de información, orden/empates, estabilidad y falta de soporte. Regresión backend/frontend/build, conservación del producto/datos y actualización de arquitectura, Notion y grafo. Commit `feat: add explainable experimental technical prioritization`.

F4 deberá declarar por separado implementación del cálculo, cobertura real de rúbricas y validación pendiente. No afirmar «prioridad calibrada» si sólo funcionan vectores construidos. F5 de persistencia/integración quedará preparada para aprobación; no se iniciará automáticamente.

## Paquete de arranque preparado

Preparación adicional autorizada el 22/10/2026 mediante «Deja todo preparado para la fase 4». **Sólo documentación: no autoriza ni ejecuta F4.** Checkpoint de implementación F3: `dc06f0e71b0bff816bda2ed5a980400a13e2c680`. Perfil confiable `72aabc3576404105107093c22a6f69e2af27f65f9eac1ec44c89c8f2cfe86e78`; freeze F2 `39c7b3245b5995d783c77b9dcea40b0e3df65c4055618d594cbebc264af2e7a1`. La base histórica de pruebas es 660 backend y 34 frontend de F3; no son pruebas nuevas ejecutadas por esta preparación.

El párrafo anterior describe el checkpoint documental b1d4fa7; la autorización posterior «Fase 4» permitió ejecutar los criterios siguientes. Resultado: [rúbricas/requisitos](S9_rubricas.md), composición que se abstiene sin perfil S/E y trials explícitos de producto/orden/sensibilidad. 53 pruebas nuevas; 713 mismos casos backend Windows/Linux y 34 frontend. [F5 preparada](S9_fase_5_integracion.md) sin comenzar integración.

### Orden de ejecución después de aprobar F4

1. Comprobar Git limpio, las dos huellas anteriores y recuperación F0. Detenerse ante cambios inesperados; no regenerar corpus/perfil para hacerlos coincidir.
2. Crear `backend/src/ixtli/priority.py`, `tests/test_s9_priority.py` y tabla documental `docs/requirements/S9_rubricas.md`. Sin imports desde módulos operativos. Mantener contratos F1 y perfil C de F3 como entradas de referencia, no reentrenarlos.
3. Fijar catálogo de aplicabilidad para los 18 códigos F1: informativos/no señal => no aplicable; inciertos => información insuficiente; revisables sin soporte S/E => componentes ausentes. No habilitar reglas numéricas productivas sin evidencia de validación. La falta de rúbrica es un resultado explícito, no un error a ocultar.
4. Implementar funciones puras de composición, orden y sensibilidad con los contratos de la sección siguiente. Los vectores aritméticos de ensayo se mantienen fuera del corpus F2 y claramente identificados; no se promueven a rúbrica del producto.
5. Verificar casos de aceptación, regresión y conservación del entorno; registrar por separado pruebas nuevas y las repetidas de F3. Sin despliegue ni ronda visual porque no cambia UI.
6. Crear acta F4, actualizar arquitectura/Notion/grafo y guardar commit local `feat: add explainable experimental technical prioritization`. Preparar F5 con esquema/migración/retención concretos antes de solicitar su aprobación. Sin push automático.

### Interfaces y decisiones del incremento

- Composición: entrada Finding validado, fecha de referencia explícita y perfil de rúbrica confiable identificado por versión/digest, o ausencia de ese perfil. Salida Components y motivo cerrado. Nunca aceptar S/E libres del proveedor, cliente HTTP o el propio texto de evidencia.
- Sin perfil de rúbrica habilitado: no calcular P, ni siquiera si un Finding recibido contiene valores. Conservar C sólo si su procedencia se ha validado contra el perfil F3; componentes existentes no se consideran automáticamente confiables. No introducir un perfil operativo ficticio para completar la pantalla.
- Núcleo aritmético de ensayo: tres fracciones canónicas en [0,1], sin bool, NaN, infinito, string arbitrario o denominador cero; devolver fracción exacta C×S×E. Si se adapta un float ya validado de un contrato, convertir mediante su representación decimal con `Fraction(str(value))`, no sus bits binarios. Convertir sólo la salida pública a float.
- Orden: entrada Assessment y resultados derivados del mismo trabajo/recurso/fecha; no aceptar P precalculada externa. Salida listas separadas de calculables, informativos y pendientes, más hasta tres IDs de recomendaciones existentes. Ordenar por fracción descendente y, en empate, ID ascendente; ningún redondeo previo. Mantener todos los hallazgos fuera del Top 3.
- Explicación: códigos cerrados para no aplicable, falta de C/S/E, perfil ausente/inválido y evidencia vencida. No texto generado que afirme compromiso, urgencia o gravedad no demostrada. La futura UI traducirá esos códigos en F6.
- Sensibilidad: cambiar una dimensión a la vez por factores exactos 19/20 y 21/20, con cota superior uno. Mantener las otras dos; comparar orden completo y Top 3 contra la base. Registrar empates/inversiones; no ajustar pesos o parámetros por el resultado.
- La validación estructural es sólo una precondición. Verificación real de HMAC, autorización, procedencia y revocación sigue siendo responsabilidad de F5. B permanece desconocida y las bandas continúan bloqueadas.

### Casos de aceptación mínimos

| Caso | Resultado requerido |
| --- | --- |
| Vector de ensayo C=1/2, S=3/4, E=1/4 | P exacta 3/32, sin afirmar riesgo real |
| C/S/E todos uno, o un componente cero | P uno o cero; no confundir cero con ausencia |
| C/S/E ausente o rúbrica no habilitada | P null y motivo específico; sin ranking artificial |
| C alta con información/CT, incertidumbre o NO_SIGNAL | No habilita prioridad |
| Dos estratos F3 sin soporte | C/P ausentes, sin fallback |
| Perfil reescrito o valores externos precalculados | Rechazo/abstención, no reutilizar P externa |
| Recurso/trabajo mezclado, referencia vencida/futura | No emitir recomendaciones calculadas |
| Cuatro candidatos, empate o entrada reordenada | Orden estable, máximo tres recomendaciones, todos los hallazgos conservados |
| Ningún candidato calculable | Top 3 vacío, sin afirmar seguridad |
| Perturbación ±5% que cambia el orden | Registrar cambio; no llamarlo calibración |

Recuperación: [guía S9](../operations/S9_recuperacion.md), imagen/snapshot F0 y commits F1–F3. Como este incremento sigue offline, una reversión revisada del commit no requiere restaurar SQLite. No crear contenedores persistentes, borrar volúmenes o cambiar dependencias para esta preparación.
