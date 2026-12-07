# Model Card: DistilBERT (Extensión Opcional en GPU — No Ejecutado en Entorno Local CPU)

> **Estado Real del Artefacto**: **NO EJECUTADO / NO SERIALIZADO EN DISCO** en el entorno local (`CUDA=False`, CPU-only).  
> Conforme a la política estricta de **Cero Fabricación y Receipt-Driven Development (RDD)** (ver [ADR-003](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/adr/ADR-003-model-selection.md)), este documento conserva únicamente la especificación de diseño para una eventual ejecución en GPU CUDA y **no reporta métricas simuladas ni extrapoladas**.

---

## 1. Identificación y Estado Real en el Repositorio

| Campo | Valor |
| :--- | :--- |
| **Nombre de Referencia** | `distilbert-base-uncased` (Sanh et al., 2019) |
| **Estado en `models/`** | **No presente en disco** (`models/distilbert_finetuned/` no generado) |
| **Estado en `app/main.py`** | **No integrado en inferencia local**; el MVP ejecuta `HybridExtraTrees` 10f, `LinearSVC` Calibrado y `PyTorch BiLSTM v2 Optimizado` |
| **Requisito de Cómputo** | GPU NVIDIA CUDA (ej. Google Colab T4 16 GB VRAM) para fine-tuning reproducible |
| **Alternativa Deep Learning Certificada en CPU** | [`models/bilstm_classifier.pt`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/models/bilstm_classifier.pt) + [`models/hybrid_ensemble.joblib`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/models/hybrid_ensemble.joblib) |

---

## 2. Especificación de Diseño para Extensión Futura en GPU

En caso de habilitarse un entorno GPU para experimentación adicional sobre la curaduría **Variante 3A + 3B + Ling + ES** (`19,083` train / `4,099` val / `4,026` test):

| Hiperparámetro Previsto | Valor de Diseño | Justificación |
| :--- | :--- | :--- |
| Checkpoint base | `distilbert-base-uncased` (66M parámetros) o variante multilingüe (`distilbert-base-multilingual-cased`) | Retiene ~97% de capacidad de BERT-base con 40% menos parámetros en español e inglés |
| `learning_rate` | `2e-5` | Estándar para fine-tuning de Transformers |
| `optimizer` | `AdamW` (`weight_decay=0.01`) | Regularización desacoplada |
| `max_length` | `256` tokens (WordPiece) | Balance entre cobertura y latencia |
| `loss` | `CrossEntropyLoss(weight=class_weights)` | Compensación del desbalance (`81.93% / 18.07%` en Zenodo limpio) |
| `early_stopping` | Paciencia `2` sobre `val_loss` | Prevención de sobreajuste |

---

## 3. Trazabilidad de Decisión

Para el análisis completo de hardware local `CPU-only`, consulta:
- [ADR-003: Adenda de Hardware Local CPU-Only](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/adr/ADR-003-model-selection.md)
- [Model Card BiLSTM v2 Optimizado](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/model-card-bilstm.md)
- [Model Card Ensamble Híbrido 10f](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/model-card-hybrid.md)
