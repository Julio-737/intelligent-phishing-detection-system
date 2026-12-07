# Model Card: PyTorch BiLSTM (Inicial vs. Optimizado)

> Ficha técnica sincronizada con [`reports/bilstm_training_log.json`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/bilstm_training_log.json), [`reports/model_comparison.json`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/model_comparison.json) y [`reports/latency_benchmark.json`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/latency_benchmark.json).

---

## 1. Identificación del Modelo

| Campo | Valor |
| :--- | :--- |
| **Nombre** | PyTorch `BiLSTMTextClassifier` v2 Optimizado (Modelo Avanzado) |
| **Artefactos serializados** | [`models/bilstm_classifier.pt`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/models/bilstm_classifier.pt) (`8.3658 MB`, v2 optimizado) y `models/bilstm_initial.pt` (`3.4270 MB`, inicial) |
| **Script generador** | [`scripts/train_bilstm.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/train_bilstm.py) |
| **Hardware y Runtime** | CPU local (`device="cpu"`, `cuda_available=false`, `12` CPUs, `torch_num_threads=8`, `PyTorch 2.14.1+cpu`, `Python 3.12.6`) |

---

## 2. Arquitectura `BiLSTMTextClassifier` v2

1. **Tokenización y Vocabulario (ajustado solo en `train.csv`, $N=19,083$)**: regex `re.compile(r"\b\w+\b")` en minúsculas; tokens especiales `<pad>=0`, `<unk>=1`.
2. **Capas**:
   - `nn.Embedding(vocab_size, embed_dim, padding_idx=0)`
   - `nn.Dropout(dropout)`
   - `nn.LSTM(embed_dim, hidden_dim, batch_first=True, bidirectional=True)`
   - Masked Temporal `max_mean` Pooling (`max_pool + mean_pool` ignorando `<pad>=0`)
   - `nn.Linear(hidden_dim * 4, 64)` + `ReLU` + `Dropout` + `nn.Linear(64, 2)` $\rightarrow$ logits escalados por `Temperature(T=0.4553)` $\rightarrow$ `Softmax`.

---

## 3. Comparativa Inicial vs. Optimizado v2 sobre `data/val.csv` ($N = 4,099$)

| Parámetro / Métrica | BiLSTM Inicial (`bilstm_initial.pt`) | BiLSTM v2 Optimizado (`bilstm_classifier.pt`) |
| :--- | :---: | :---: |
| `embed_dim` / `hidden_dim` | `64` / `64` | **`96` / `96`** |
| `max_seq_len` / `vocab_size` | `100` / `12,000` | **`256` / `20,000`** |
| `pooling_mode` / `fc_hidden_dim` | `max` / `32` | **`max_mean` / `64`** |
| `learning_rate` / `dropout` / `batch_size` | `0.003` / `0.30` / `128` | **`0.0015` / `0.35` / `128`** |
| `class_weights` / `label_smoothing` | No (`null`) / `0.0` | **Sí (`[0.614233, 2.688504]`) / `0.03`** |
| Regularización / Calibración | Sin Early Stopping ni Temperature | **`Early Stopping` (`patience=2`), `ReduceLROnPlateau` (`0.5`), `clip_grad_norm=1.0`, Temperature `T=0.455279`** |
| Épocas ejecutadas / Mejor época | `3` de `3` / época `3` | **`5` de `5` / mejor época `5`** |
| Tiempo de entrenamiento | `54.27 s` | `622.57 s` (~10.4 min en CPU) |
| Tamaño del checkpoint | `3.4270 MB` | `8.3658 MB` |
| `val_loss` / `val_accuracy` | `0.010705` / `99.66%` | `0.151347` *(con smoothing)* / `99.59%` |
| `val_f1_macro` / `val_roc_auc` | `99.44%` / `0.999882` | `99.32%` / `0.999872` (`9` FN, `8` FP en `val`) |

---

## 4. Métricas Oficiales del BiLSTM v2 Optimizado en `data/test.csv` ($N = 4,026$)

| Métrica | Valor Medido |
| :--- | :---: |
| **Accuracy** | `99.38%` (`0.993790`) |
| **Precision (Phishing)** | `98.75%` (`0.987535`) |
| **Recall (Phishing)** | `97.81%` (`0.978052`) |
| **F1-Macro / F1-Weighted** | `98.95%` (`0.989492`) / `99.38%` |
| **ROC-AUC** | `0.999126` |
| **FPR / FNR** | `0.27%` (`0.002730`) / `2.19%` (`0.021948`) |
| **Matriz de Confusión** | `TN=3,288`, `FP=9` (`8` enron, `1` ling, `0` SA), `FN=16` (`9` nazario, `7` nigerian), `TP=713` |
| **Latencia CPU (`total_ms`)** | `mean = 3.94 ms` (`std = 1.32`), `p50 = 3.77 ms`, `p95 = 6.13 ms`, `p99 = 10.18 ms` (`prep = 0.23 ms` + `infer = 3.71 ms`; `batch_size=1`, `N=200×3=600`, `warmup=20`, `network_io_ms=0.0`, `torch_num_threads=8`) |

- **Benchmark Español (`eval_es_novafin.csv`, $N=60$)**: Crudo `63.33%` (`FPR=63.33%`, `Recall=90.00%`, `AUC=0.7767`) $\rightarrow$ con Guardrail Contextual **`95.00%`** (`Recall=100.00%` con `0` FN BEC, `FPR=10.00% <= 12.0%`, `F1-Macro=94.99%`, `ROC-AUC=0.9622`).
