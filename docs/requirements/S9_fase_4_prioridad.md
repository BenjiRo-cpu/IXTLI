# S9 Fase 4 — severidad, exposición y orden técnico experimental

Propuesta preparada el 22/10/2026 tras [F3](../evidence/S9_fase_3_2026-10-22.md). **Pendiente de aprobación; sin prioridad implementada.** Seguir [plan S9](S9_plan_desarrollo.md), [interpretación](S9_interpretacion.md) y protocolo F2 inalterado.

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
