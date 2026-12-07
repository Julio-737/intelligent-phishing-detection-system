# Architecture Decision Records (ADRs) — Sistema de Detección de Phishing

> **Módulo**: Registro y Gobernanza de Decisiones de Arquitectura e Ingeniería  
> **Proyecto**: Sistema Inteligente de Detección de Phishing mediante NLP y Aprendizaje Profundo  
> **Asignatura**: 38350: Inteligencia Artificial — UTP SJL · Ciclo 2026-2  
> **Docente**: Prof. Jimmy Johan Ramos Ruelas  
> **Organización Caso de Estudio**: NovaFin Soluciones Financieras S.A.C.  
> **Equipo**: Flavio Oré (U22235570) · Julio Cesar Huaman Franco (U17214595) · Javier Enrique Zumaeta Cabello (U24238256)

---

## 1. ¿Qué es un Architecture Decision Record (ADR)?

Un **Architecture Decision Record (ADR)** es un documento formal, autocontenido e inmutable que captura una decisión arquitectónica o técnica crítica adoptada a lo largo del ciclo de vida del software. Este proyecto implementa la especificación **MADR (Markdown Architectural Decision Records)**, estándar liviano optimizado para control de versiones y trazabilidad de ingeniería.

Cada ADR encapsula:

- **Contexto y Problemática**: El dilema de diseño, requerimiento funcional o restricción de infraestructura que exige una definición.
- **Alternativas Evaluadas**: Soluciones técnicas viables ponderadas con sus respectivas ventajas y desventajas.
- **Decisión Adoptada**: Elección justificada basada en evidencia cuantitativa y criterios de factibilidad.
- **Consecuencias y Trade-offs**: Impacto operacional, deuda técnica controlada, limitaciones reconocidas y mitigaciones.

### ¿Por qué se usan en este proyecto académico?

1. **Defensa Rigurosa ante Docente y Jurado**: En la sustentación del Trabajo Final (TF), el jurado evaluador cuestiona decisiones de diseño como el tipo de modelo seleccionado o la granularidad del corpus. Los ADRs garantizan una justificación documentada y sustentada empíricamente, eliminando penalizaciones por falta de rigor metodológico.
2. **Respuesta Trazable a Observaciones del Avance 1**: Modificaciones clave solicitadas por el docente (como el esquema de triaje de 3 niveles a partir de un clasificador binario) quedan registradas como decisiones deliberadas y no como parches ad-hoc.
3. **Prevención de Discusiones Circulares**: El equipo multidisciplinario (Flavio en NLP/Arquitectura, Julio en Datos/Métricas, Javier en MVP/Gobernanza) mantiene un consenso operativo sin reabrir debates técnicos ya zanjados.
4. **Auditoría de Compensaciones de Rendimiento**: Explicita el balance entre exactitud, latencia de inferencia y consumo de memoria bajo hardware convencional de escritorio (CPU local para inferencia en NovaFin).

---

## 2. Ciclo de Vida de un ADR

Los registros siguen una máquina de estados estricta y unidireccional:

```mermaid
stateDiagram-v2
    [*] --> Propuesto: Redacción inicial en rama de trabajo
    Propuesto --> Aceptado: Consenso del equipo y validación experimental
    Propuesto --> Rechazado: Descartado por inviabilidad técnica o costo
    Aceptado --> Reemplazado: Superado por nueva evidencia en un ADR posterior
    Aceptado --> Deprecado: Funcionalidad descontinuada o arquitectura redefinida
```

- **`Propuesto`**: En fase de discusión técnica y validación preliminar.
- **`Aceptado`**: Decisión validada empíricamente y adoptada en la base de código.
- **`Reemplazado`**: Decisión que pierde vigencia técnica al publicarse un ADR superador que referencia explícitamente al predecesor.
- **`Deprecado`**: Decisión retirada del proyecto sin un reemplazo directo.

---

## 3. Índice de ADRs del Proyecto

| Identificador | Título de la Decisión | Estado | Fecha | Resumen de la Decisión y Sustento |
| :--- | :--- | :---: | :---: | :--- |
| [**ADR-001**](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/adr/ADR-001-dataset-selection.md) | Selección del corpus de entrenamiento | `Aceptado` | 2026-10-07 | Adopción del corpus curado *Phishing Email Curated Datasets* ([Champa et al., 2024](https://doi.org/10.5281/zenodo.8339691), Zenodo DOI: 10.5281/zenodo.8339691), evolucionado a **Variante 3A + 3B + Ling + ES** (`26,808` Zenodo reales + `400` ES en `train`/`val`; splits `19,083 / 4,099 / 4,026` con `test` 100% real) + benchmark `data/eval_es_novafin.csv` (`60`). |
| [**ADR-002**](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/adr/ADR-002-triaje-multiclase.md) | Estrategia de triaje de riesgo en 3 niveles | `Aceptado` | 2026-10-07 | Separación del clasificador binario (`0` ham / `1` phishing-fraude) y aplicación de una capa de triaje post-inferencia por umbrales de probabilidad calibrada (`BAJO < 0.35`, `MEDIO [0.35, 0.75)`, `ALTO >= 0.75`) junto con el guardrail contextual (`apply_contextual_guardrail`) y señal `has_bec_signal`, sin corromper el ground truth. |
| [**ADR-003**](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/adr/ADR-003-model-selection.md) | Selección del modelo Deep Learning y Optimizado | `Aceptado (Adenda CPU-Only)` | 2026-10-07 / 2026-12-05 | Certificación en CPU local (`CUDA=False`) de la tríada **Baseline (`TF-IDF + LinearSVC Calibrado`) + Modelo Avanzado (`PyTorch BiLSTM v2 Optimizado`) + Modelo Optimizado predeterminado (`Ensamble Híbrido Anti-Sesgo 10f`)**, con latencias CPU de `3.94–35.41 ms` (`< 150 ms`). `DistilBERT` permanece documentado como extensión opcional para GPU sin métricas simuladas. |

---

## 4. Guía para Incorporar un Nuevo ADR

Cualquier cambio estructural que altere el preprocesamiento, modifique los umbrales de triaje, introduzca nuevos modelos o modifique dependencias clave debe quedar consignado mediante un nuevo archivo `ADR-XXX-<nombre-descriptivo>.md` usando la siguiente estructura estándar:

```markdown
# ADR-XXX: [Título Descriptivo de la Decisión]

- **Estado**: Propuesto | Aceptado | Rechazado | Reemplazado por ADR-YYY
- **Fecha**: AAAA-MM-DD
- **Autores**: [Nombres de los integrantes]
- **Revisores**: [Líder técnico / Asesor docente]

## 1. Contexto y Planteamiento del Problema
[Descripción del reto técnico, restricción de cómputo, o retroalimentación docente que motiva el análisis].

## 2. Opciones Consideradas
- **Opción A**: [Descripción breve, fortalezas y debilidades].
- **Opción B**: [Descripción breve, fortalezas y debilidades].
- **Opción C**: [Descripción breve, fortalezas y debilidades].

## 3. Decisión Adoptada
[Descripción concisa de la alternativa elegida y su alcance en la arquitectura].

## 4. Justificación Técnica y Empírica
[Métricas cuantitativas, tiempos de inferencia, restricciones de memoria o cumplimiento de rúbrica UTP].

## 5. Consecuencias y Trade-offs
### Consecuencias Positivas
- [Beneficio medible o simplificación operativa].
### Consecuencias Negativas y Mitigaciones
- [Deuda técnica o limitación asumida, junto con su protocolo de mitigación].
```

---

## 5. Trazabilidad con el Ecosistema Documental

- Para consultar la especificación del corpus referenciado en ADR-001: [Data Card](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/data/data-card.md).
- Para examinar la arquitectura de triaje formalizada en ADR-002: [System Overview](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/architecture/system-overview.md).
- Para contrastar las métricas reales y la extensión opcional de DistilBERT descritas en ADR-003: [Model Card Baseline](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/model-card-baseline.md), [Model Card BiLSTM v2](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/model-card-bilstm.md), [Model Card Híbrido 10f](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/model-card-hybrid.md), [Model Card DistilBERT (Extensión GPU)](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/model-card-distilbert.md) y [Experiment Log](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/experiment-log.md).
