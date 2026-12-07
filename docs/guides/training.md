# Guía de Entrenamiento, Latencia y Evaluación Reproducible

> Todos los scripts se ejecutan en CPU local (`CUDA=False`) usando `.venv\Scripts\python.exe` desde `c:\gon-sudo\nexus\coursework\2026-2-final-term\ia`.

---

## Paso 1: Curaduría 3A+3B+Ling, Corpus ES y Benchmark Español

```powershell
.\.venv\Scripts\python.exe scripts\download_data.py
.\.venv\Scripts\python.exe scripts\build_spanish_train_corpus.py
.\.venv\Scripts\python.exe scripts\prepare_dataset.py
.\.venv\Scripts\python.exe scripts\build_eval_es.py
```

- **Salidas**: `data/phishing_dataset_clean.csv` (`26,808` reales), `data/novafin_es_train.csv` (`400`), `data/train.csv` (`19,083`), `data/val.csv` (`4,099`), `data/test.csv` (`4,026`, 100% Zenodo real), `data/eval_es_novafin.csv` (`60`) y `reports/dataset_audit.json`.

---

## Paso 2: Entrenamiento del Baseline (`TF-IDF + LinearSVC Calibrado`)

```powershell
.\.venv\Scripts\python.exe scripts\train_baseline.py
```

- **Proceso**: Busca `C` en `[0.25, 0.5, 1.0, 2.0]` sobre `data/val.csv` (selecciona `C=1.0`), ajusta el pipeline final sobre `train.csv` con `CalibratedClassifierCV(method='isotonic', cv=5)` (`21.26 s`) y evalúa una sola vez sobre `data/test.csv`.
- **Salidas**: `models/svm_pipeline.joblib` (`0.75 MB`), `reports/baseline_metrics.json`, `figures/confusion_matrix_svm.png`, `figures/roc_curve_svm.png`.

---

## Paso 3: Entrenamiento de PyTorch BiLSTM (`Inicial vs. v2 Optimizado`)

```powershell
.\.venv\Scripts\python.exe scripts\train_bilstm.py
```

- **Proceso**: Entrena `BiLSTM Inicial` (`54.27 s`, `3` épocas) y `BiLSTM v2 Optimizado` (`622.57 s`, `5` épocas con `embed/hidden=96`, `max_seq_len=256`, `max_mean` pooling, `label_smoothing=0.03`, `class_weights`, `AdamW`, `ReduceLROnPlateau`, `clip_grad_norm=1.0` y Temperature Scaling `T=0.4553`).
- **Salidas**: `models/bilstm_initial.pt` (`3.43 MB`), `models/bilstm_classifier.pt` (`8.37 MB`), `reports/bilstm_training_log.json`.

---

## Paso 4: Entrenamiento del Ensamble Híbrido Anti-Sesgo 10f

```powershell
.\.venv\Scripts\python.exe scripts\train_hybrid.py
```

- **Proceso**: Entrena `char_wb (3-5)` Platt (`71.86 s`), extrae probabilidades de `svm_pipeline.joblib`, `char_pipeline` y `bilstm_classifier.pt` sobre `data/val.csv` (`4,099` correos), ejecuta ablación 5-fold CV comparando `15` features vs. `10` features limpias, calibra umbral cost-sensitive 5:1 (`0.42`) y ajusta el ganador **`HybridExtraTrees`** (`81.77 s` total en CPU).
- **Salidas**: `models/hybrid_ensemble.joblib` (`1.54 MB`), `reports/hybrid_training_log.json`.

---

## Paso 5: Figuras EDA, Benchmark de Latencia CPU y Evaluación Integral

```powershell
.\.venv\Scripts\python.exe scripts\generate_eda_figures.py
.\.venv\Scripts\python.exe scripts\benchmark_latency.py
.\.venv\Scripts\python.exe scripts\evaluate_models.py
```

- **`generate_eda_figures.py`**: genera `figures/class_distribution.png` y `figures/top_ngrams_phishing.png`.
- **`benchmark_latency.py`**: mide `batch_size=1`, `warmup=20`, `N=200×3=600` mediciones (`network_io_ms=0.0`, `torch_num_threads=8`) sobre muestra estratificada de `test.csv` en CPU (`reports/latency_benchmark.json`).
- **`evaluate_models.py`**: evalúa los 3 modelos en `test.csv`, `val.csv` y `eval_es_novafin.csv` (crudo + guardrail) y genera `model_comparison.json`, `comparison_table.md`, `metrics_by_source.json`, `triage_bands_report.json`, `error_analysis.json`, `error_analysis.md`, `predictions_test.csv`, `predictions_eval_es.csv` y las figuras `confusion_matrix_bilstm.png`, `confusion_matrix_hybrid.png`, `roc_curve_comparison.png`, `comparison_metrics.png`.

*(Nota: DistilBERT no se entrena ni evalúa en este flujo CPU-only; ver [ADR-003](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/adr/ADR-003-model-selection.md)).*
