# ADR-002: Estrategia de Triaje de Riesgo en 3 Niveles (Bajo/Medio/Alto)

**Estado**: Aceptado  
**Fecha**: 2026-10-07  
**Autor**: Flavio Oré  
**Revisores**: Julio Huaman, Javier Zumaeta  

---

## Contexto

El TF requiere que el sistema clasifique los correos en tres niveles de criticidad operativa: Bajo, Medio y Alto. Sin embargo, el corpus disponible (Champa et al., 2024) solo contiene etiquetas binarias (0 = legítimo, 1 = phishing). Además, el docente observó explícitamente en el Avance 1 que:

> "No se explica cómo un corpus binario se convierte en tres clases. La probabilidad de phishing no equivale automáticamente al impacto del correo."

Se evaluaron dos enfoques para resolver esta contradicción.

---

## Opciones Consideradas

### Opción A: Reetiquetado manual en 3 clases

- Revisar manualmente una muestra del corpus y asignar etiquetas Bajo/Medio/Alto.
- Requiere definir criterios subjetivos de severidad sin ground truth externo.
- Tiempo estimado: 15-20 horas de trabajo manual.
- Riesgo: el evaluador del TF puede rechazar la validez de las etiquetas generadas.

### Opción B: Clasificación binaria + capa de triaje por umbral de probabilidad

- El modelo clasifica binariamente (phishing / legítimo).
- Una capa post-inferencia convierte la probabilidad P(phishing) en nivel de riesgo mediante umbrales configurables:
  - P < 0.35 → Bajo Riesgo
  - 0.35 ≤ P < 0.75 → Medio Riesgo
  - P ≥ 0.75 → Alto Riesgo
- Los umbrales se seleccionan y validan sobre el conjunto de validación (nunca el conjunto de prueba).

---

## Decisión

Se adopta la **Opción B**: clasificación binaria con capa de triaje post-inferencia basada en umbral de probabilidad calibrada.

---

## Justificación

1. **Honestidad académica**: Reconoce explícitamente la naturaleza binaria del corpus en lugar de fabricar etiquetas sin fundamento.
2. **Alineamiento con la observación del docente**: El docente recomienda "separar el detector binario del módulo de priorización", que es exactamente lo que implementa este enfoque.
3. **Viabilidad en el plazo de 1 semana**: No requiere trabajo manual de anotación.
4. **Defendibilidad**: Los umbrales son configurables y validados empíricamente, no arbitrarios.

---

## Definición Operativa de Niveles

| Nivel | Umbral P(phishing) | Acción en NovaFin |
| :--- | :--- | :--- |
| 🟢 **Bajo** | P < 0.35 | Entrega normal al destinatario |
| 🟡 **Medio** | 0.35 ≤ P < 0.75 | Cuarentena + notificación al usuario para revisión manual |
| 🔴 **Alto** | P ≥ 0.75 | Bloqueo automático + alerta inmediata al área de TI |

---

## Consecuencias

**Positivas**:

- Solución implementable en horas, no días.
- Los umbrales se documentan y justifican con métricas de validación.
- Alineada con la separación arquitectónica solicitada por el docente.

**Negativas / Limitaciones conocidas**:

- El SVM (LinearSVC) no produce probabilidades nativas. Se requiere `CalibratedClassifierCV` para calibración de probabilidades (Platt Scaling).
- Los umbrales son sensibles a la distribución del conjunto de validación; pueden no generalizar perfectamente a datos futuros.
- La etiqueta de riesgo "Medio" no tiene ground truth verificable — esto se documenta como limitación en el Capítulo IX del TF.
