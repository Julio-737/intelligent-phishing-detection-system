# Model Card: TF-IDF + LinearSVC Calibrado (Baseline)

> Ficha técnica sincronizada con [`reports/baseline_metrics.json`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/baseline_metrics.json) y [`reports/latency_benchmark.json`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/latency_benchmark.json).

---

## 1. Identificación del Modelo

| Campo | Valor |
| :--- | :--- |
| **Nombre** | TF-IDF + Calibrated LinearSVC Baseline |
| **Rol en el Sistema** | Baseline clásico (cota cuantitativa inferior obligatoria y filtro rápido) |
| **Archivo serializado** | [`models/svm_pipeline.joblib`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/models/svm_pipeline.joblib) (`0.7513 MB`) |
| **Script generador** | [`scripts/train_baseline.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/train_baseline.py) |
| **Framework y Entorno** | `scikit-learn 1.9.1`, `joblib 1.6.0`, Python `3.12.6`, CPU local (`12` CPUs) |

---

## 2. Arquitectura y Selección de Hiperparámetros en `data/val.csv`

```python
Pipeline([
    ("tfidf", TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=10000,
        sublinear_tf=True,
        strip_accents="unicode",
        stop_words="english",
    )),
    ("classifier", CalibratedClassifierCV(
        estimator=LinearSVC(
            C=1.0,
            class_weight="balanced",
            max_iter=3000,
            random_state=42,
            dual="auto",
        ),
        cv=5,
        method="isotonic",
    )),
])
```

### Búsqueda de `C` sobre `data/val.csv` ($N = 4,099$, `random_state=42`)

| Candidato `C` | `val_accuracy` | `val_f1_macro` | `val_roc_auc` | `val_precision_phishing` | `val_recall_phishing` | `val_fpr` | Tiempo (`s`) | Seleccionado |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `0.25` | `0.998292` | `0.997186` | `0.999966` | `0.996073` | `0.994771` | `0.0009` | `22.07` | — |
| `0.50` | `0.998536` | `0.997589` | `0.999964` | `0.996078` | `0.996078` | `0.0009` | `23.06` | — |
| **`1.00`** | **`0.999024`** | **`0.998391`** | **`0.999955`** | **`0.998689`** | **`0.996078`** | **`0.0003`** | `20.89` | ✅ **Ganador** |
| `2.00` | `0.999024` | `0.998391` | `0.999923` | `0.998689` | `0.996078` | `0.0003` | `21.67` | — |

- **Validación (`val.csv`) con `C=1.0`**: `TN=3,333`, `FP=1`, `FN=3`, `TP=762`.

---

## 3. Métricas Oficiales en `data/test.csv` ($N = 4,026$: `3,297` Ham / `729` Phishing)

| Métrica | Clase Legítimo (`0`) | Clase Phishing (`1`) | Macro avg | Weighted avg |
| :--- | :---: | :---: | :---: | :---: |
| **Accuracy** | — | — | **`99.83%`** (`0.998261`) | `99.83%` |
| **Precision** | `99.85%` | **`99.72%`** | `99.79%` | `99.83%` |
| **Recall** | `99.94%` | **`99.31%`** | `99.63%` | `99.83%` |
| **F1-Score** | `99.89%` | `99.52%` | **`99.71%`** (`0.997064`) | `99.83%` |
| **ROC-AUC** | — | — | **`0.999558`** | — |
| **FPR / FNR / Especificidad** | — | — | `FPR=0.06%` / `FNR=0.69%` | `TNR=99.94%` |

### Matriz de Confusión (`data/test.csv`)
- **TN**: `3,295` | **FP**: `2` (`2` en `enron`, `0` en `ling` y `spamassassin`) | **FN**: `5` (`4` en `nazario`, `1` en `nigerian_fraud`) | **TP**: `724`.

### Recursos y Latencia CPU (`reports/latency_benchmark.json`, `batch_size=1`, `N=200×3=600`, `warmup=20`, `network_io_ms=0.0`, `torch_num_threads=8`)
- **Tiempo de entrenamiento final (`C=1.0`)**: `21.26 s` (`21.2602 s`; búsqueda total `95.05 s`).
- **Latencia CPU (`total_ms`)**: `mean = 3.98 ms` (`std = 1.10`), `p50 = 3.54 ms`, `p95 = 6.26 ms`, `p99 = 7.64 ms` (`prep = 0.80 ms` + `infer = 3.18 ms`). Cota SLA $\le 150\text{ ms}$ ✅.

---

## 4. Limitaciones, Política de Triaje (ADR-002) y Mitigación

- **Clasificación Binaria + Triaje Post-Inferencia (ADR-002)**: Clasifica binariamente (`0` ham, `1` phishing/fraude) sobre la curaduría Variante 3A+3B+Ling (`26,808` Zenodo + `400` ES en `train`/`val`) y delega la priorización en 3 bandas (`BAJO < 0.35`, `MEDIO [0.35, 0.75)`, `ALTO >= 0.75`) a la capa operativa post-inferencia (`app/triage_engine.py`).
- **Evaluación en Español (`eval_es_novafin.csv`, $N=60$)**: En crudo alcanza `83.33%` de exactitud (`FPR=13.33%`, `Recall=80.00%`, `ROC-AUC=0.8972`). Con `apply_contextual_guardrail()` en `app/triage_engine.py`, alcanza **`95.00%`** de exactitud (`Recall=93.33%`, `FPR=3.33%`, `F1-Macro=95.00%`, `ROC-AUC=0.9739`, con `1` FP y `2` FN).
- **Calibración Isotónica (`cv=5`) y Rol en ADR-003**: Convierte los márgenes de `LinearSVC` en probabilidades calibradas continuas requeridas para ADR-002 y para su consumo como `prob_svm` en el Ensamble Híbrido Anti-Sesgo 10f (`ADR-003`, arquitectura CPU-only junto con `PyTorch BiLSTM v2 Optimizado`; `DistilBERT` permanece documentado como extensión opcional para GPU).
