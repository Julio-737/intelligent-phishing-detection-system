# Directorio de Pesos y Artefactos Serializados (`models/`)

> **Módulo**: Almacenamiento de Checkpoints, Pipelines y Meta-Clasificador Entrenados  
> **Proyecto**: Sistema Inteligente de Detección de Phishing mediante NLP y Aprendizaje Profundo  
> **Asignatura**: 38350: Inteligencia Artificial — UTP SJL · Ciclo 2026-2  
> **Docente**: Prof. Jimmy Johan Ramos Ruelas  
> **Organización Caso de Estudio**: NovaFin Soluciones Financieras S.A.C.  
> **Equipo**: Flavio Oré (U22235570) · Julio Cesar Huaman Franco (U17214595) · Javier Enrique Zumaeta Cabello (U24238256)

---

## 1. Propósito del Directorio

Este directorio almacena los artefactos serializados producidos en el Plano Offline (`scripts/`) y consumidos directamente por [`app/main.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/main.py), [`scripts/benchmark_latency.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/benchmark_latency.py) y [`scripts/evaluate_models.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/evaluate_models.py).

---

## 2. Artefactos Reales en Disco

```text
models/
├── svm_pipeline.joblib        ← Baseline TF-IDF (10k) + LinearSVC(C=1.0) Calibrado (0.75 MB)
├── bilstm_initial.pt          ← Checkpoint BiLSTM Inicial de referencia (3.43 MB)
├── bilstm_classifier.pt       ← Checkpoint PyTorch BiLSTM v2 Optimizado (8.37 MB)
└── hybrid_ensemble.joblib     ← Ensamble Híbrido Anti-Sesgo 10f (HybridExtraTrees + char_wb, 1.54 MB)
```

| Artefacto | Script Generador | Tamaño en Disco | Uso en Producción / Evaluación |
| :--- | :--- | :---: | :--- |
| **`svm_pipeline.joblib`** | `scripts/train_baseline.py` | `0.75 MB` (`787,809` B) | Motor `svm` en MVP y proveedor de `prob_svm` para el Ensamble Híbrido |
| **`bilstm_initial.pt`** | `scripts/train_bilstm.py` | `3.43 MB` (`3,593,473` B) | Referencia comparativa inicial en `reports/bilstm_training_log.json` |
| **`bilstm_classifier.pt`** | `scripts/train_bilstm.py` | `8.37 MB` (`8,772,154` B) | Motor `bilstm` en MVP y proveedor de `prob_bilstm` para el Ensamble Híbrido |
| **`hybrid_ensemble.joblib`** | `scripts/train_hybrid.py` | `1.54 MB` (`1,620,011` B) | **Motor `hybrid` predeterminado en MVP** (`HybridExtraTrees` + `char_wb` con 10 features limpias) |

*(Nota sobre `DistilBERT`: no existen pesos `models/distilbert_finetuned/` en disco debido a la ejecución certificada en CPU-only `CUDA=False`; ver [ADR-003](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/adr/ADR-003-model-selection.md)).*

---

## 3. Política de Control de Versiones (.gitignore)

- Todos los binarios entrenados son reproducibles al 100% en local ejecutando `train_baseline.py`, `train_bilstm.py` y `train_hybrid.py` con `random_state=42`.
- Los archivos pesados (`*.pt`, `*.joblib`, `*.bin`, `*.safetensors`) se gestionan fuera de Git según las políticas de tamaño del repositorio.

---

## 4. Referencias Cruzadas

- [Model Card Baseline](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/model-card-baseline.md)
- [Model Card BiLSTM](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/model-card-bilstm.md)
- [Model Card Híbrido 10f](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/model-card-hybrid.md)
- [Model Card DistilBERT (Extensión GPU)](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/model-card-distilbert.md)
