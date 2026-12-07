# Directorio de Notebooks de Experimentación (`notebooks/`)

> **Módulo**: Prototipado Interactivo y Exploración Inicial de Datos (EDA) en CPU Local  
> **Proyecto**: Sistema Inteligente de Detección de Phishing mediante NLP y Aprendizaje Profundo  
> **Asignatura**: 38350: Inteligencia Artificial — UTP SJL · Ciclo 2026-2  
> **Docente**: Prof. Jimmy Johan Ramos Ruelas  
> **Organización Caso de Estudio**: NovaFin Soluciones Financieras S.A.C.  
> **Equipo**: Flavio Oré (U22235570) · Julio Cesar Huaman Franco (U17214595) · Javier Enrique Zumaeta Cabello (U24238256)

---

## 1. Propósito del Directorio

Este directorio conserva el cuaderno Jupyter de exploración inicial (`01_EDA.ipynb`). Tanto el análisis exploratorio como todo el entrenamiento vigente de modelos (`LinearSVC` calibrado, `PyTorch BiLSTM v2 Optimizado` y `Ensamble Híbrido Anti-Sesgo 10f`) se ejecutan de forma reproducible en **CPU local** a través de `01_EDA.ipynb` y los scripts CLI en [`scripts/`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/README.md), sin entrenamiento activo en la nube ni GPU.

Cada notebook está diseñado con principios de celda autocontenida, trazabilidad de salidas e inclusión de gráficos que alimentan directamente las figuras del informe formal y las diapositivas de sustentación.

---

## 2. Notebooks del Módulo

| Notebook | Propósito y Contenido Principal | Entorno de Ejecución | Salidas Clave |
| :--- | :--- | :---: | :--- |
| **`01_EDA.ipynb`** | Análisis Exploratorio de Datos (EDA) del corpus Zenodo (`Nazario`, `Nigerian_Fraud`, `SpamAssassin`, `Enron`, `Ling`): auditoría de valores nulos, distribución de etiquetas (phishing vs. legítimo), histogramas de longitud de caracteres y palabras, análisis comparativo de n-gramas más frecuentes y detección de palabras con alta carga de urgencia/fraude. | Local (Jupyter / VS Code) | Figuras regeneradas vía [`scripts/generate_eda_figures.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/generate_eda_figures.py) en [`figures/`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/figures/README.md). |

*(Nota ADR-003: El entrenamiento certificado de los modelos del sistema —`LinearSVC` Calibrado, `PyTorch BiLSTM v2 Optimizado` y `Ensamble Híbrido Anti-Sesgo 10f`— se ejecuta de forma reproducible en CPU local desde [`scripts/`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/README.md), sin notebook de Colab/DistilBERT activo en disco).*

---

## 3. Flujo de Trabajo y Buenas Prácticas

```mermaid
flowchart LR
    Data[("data/*.csv")] --> EDA["01_EDA.ipynb<br/>(Exploración inicial)"]
    EDA --> Scripts["scripts/prepare_dataset.py + generate_eda_figures.py"]
    Scripts --> Figures["figures/<br/>class_distribution.png<br/>top_ngrams_phishing.png"]
    Scripts --> CleanData[("data/phishing_dataset_clean.csv (26,808 reales)")]
```

> [!TIP]
> **Normas de Calidad para Notebooks**:
>
> 1. **Limpieza de Celdas**: Antes de realizar commits al repositorio, reiniciar el kernel y verificar la ejecución secuencial completa (`Restart & Run All`).
> 2. **Rutas Relativas**: Emplear rutas relativas al proyecto (`../data/`, `../figures/`) para evitar dependencias absolutas asociadas a un solo equipo de cómputo.
> 3. **Reproducibilidad en Scripts CLI**: Los artefactos vigentes en `models/` y `reports/` se generan de forma determinística mediante `scripts/train_baseline.py`, `scripts/train_bilstm.py` y `scripts/train_hybrid.py` (`random_state=42`).

---

## 4. Referencias Cruzadas

- Para la guía reproducible de entrenamiento en CPU local: [Guía de Entrenamiento](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/guides/training.md).
- Para la especificación opcional de DistilBERT en GPU: [Model Card DistilBERT](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/model-card-distilbert.md) y [ADR-003](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/adr/ADR-003-model-selection.md).
- Para el registro histórico de corridas experimentales: [Experiment Log](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/experiment-log.md).
