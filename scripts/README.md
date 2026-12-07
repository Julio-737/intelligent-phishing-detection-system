# Directorio de Scripts CLI Reproducibles (`scripts/`)

> **Módulo**: Scripts CLI para Descarga, Curaduría, Entrenamiento, Latencia, Evaluación y Auditoría  
> **Proyecto**: Sistema Inteligente de Detección de Phishing mediante NLP y Aprendizaje Profundo  
> **Asignatura**: 38350: Inteligencia Artificial — UTP SJL · Ciclo 2026-2  
> **Docente**: Prof. Jimmy Johan Ramos Ruelas  
> **Organización Caso de Estudio**: NovaFin Soluciones Financieras S.A.C.  
> **Equipo**: Flavio Oré (U22235570) · Julio Cesar Huaman Franco (U17214595) · Javier Enrique Zumaeta Cabello (U24238256)

---

## 1. Propósito del Directorio

Este directorio agrupa los scripts CLI modulares que garantizan la reproducibilidad determinística (`random_state=42`) de todo el pipeline offline, generando dinámicamente los datasets, modelos serializados, reportes JSON/CSV/MD y figuras a 300 DPI sin valores hardcodeados.

---

## 2. Inventario de Scripts del Pipeline Principal

| Script | Funcionalidad Principal | Insumos | Salidas Generadas |
| :--- | :--- | :--- | :--- |
| **`download_data.py`** | Descarga desde Zenodo (DOI `10.5281/zenodo.8339691`) con reintentos (incl. `Ling.csv`). | Acceso HTTP a Zenodo | `data/Nazario.csv`, `data/SpamAssasin.csv`, `data/Enron.csv`, `data/Nigerian_Fraud.csv`, `data/Ling.csv` |
| **`build_spanish_train_corpus.py`** | Genera el corpus bilingüe de entrenamiento en español corporativo peruano (`400` correos, `0` solapamiento con `eval_es`). | Semilla determinista + `eval_es_novafin.csv` | `data/novafin_es_train.csv` (`200` ham / `200` phishing-BEC) |
| **`prepare_dataset.py`** | Aplica Variante 3A+3B+Ling (`43,332` $\rightarrow$ `26,808` reales), inyecta ES en `train`/`val`, deduplica y particiona (`19,083 / 4,099 / 4,026`). | 5 CSV Zenodo + `novafin_es_train.csv` | `data/phishing_dataset_clean.csv`, `train.csv`, `val.csv`, `test.csv`, `reports/dataset_audit.json` |
| **`build_eval_es.py`** | Construye el benchmark independiente en español NovaFin (`60` correos) verificando 0 colisiones. | Splits en `data/` | `data/eval_es_novafin.csv` |
| **`generate_eda_figures.py`** | Genera dinámicamente los gráficos EDA desde los CSV y `dataset_audit.json`. | `data/*.csv`, `dataset_audit.json` | `figures/class_distribution.png`, `figures/top_ngrams_phishing.png` |
| **`train_baseline.py`** | Búsqueda de `C` en `val.csv` (`C=1.0`), entrena TF-IDF (10k) + `LinearSVC` calibrado (`cv=5`, isotonic) y evalúa en `test.csv`. | `train.csv`, `val.csv`, `test.csv` | `models/svm_pipeline.joblib`, `reports/baseline_metrics.json`, `figures/confusion_matrix_svm.png`, `figures/roc_curve_svm.png` |
| **`train_bilstm.py`** | Entrena PyTorch `BiLSTMTextClassifier` Inicial vs. v2 Optimizado (`max_mean`, `max_seq_len=256`, `label_smoothing=0.03`, `T=0.4553`). | `train.csv`, `val.csv` | `models/bilstm_initial.pt`, `models/bilstm_classifier.pt`, `reports/bilstm_training_log.json` |
| **`train_hybrid.py`** | Stacking sobre `val.csv` (`char_wb 3-5 Platt` + `SVM` + `BiLSTM v2` + `7 IoCs`), ablación 15f vs. 10f, umbral CS `0.42` y XAI `permutation_importance`. | `val.csv`, SVM, BiLSTM | `models/hybrid_ensemble.joblib`, `reports/hybrid_training_log.json` |
| **`benchmark_latency.py`** | Protocolo uniforme CPU (`batch_size=1`, `warmup=20`, `N=200×3=600`, `network_io_ms=0.0` sobre `test.csv`). | `test.csv`, 3 modelos | `reports/latency_benchmark.json` |
| **`evaluate_models.py`** | Evalúa los 3 modelos reales en `test.csv`, `val.csv` y `eval_es_novafin.csv` (crudo + guardrail). | `test.csv`, `val.csv`, `eval_es_novafin.csv`, 3 modelos, `latency_benchmark.json` | `model_comparison.json`, `comparison_table.md`, `metrics_by_source.json`, `triage_bands_report.json`, `predictions_*.csv`, `error_analysis.*`, 4 figuras PNG |
| **`error_analysis.py`** | Módulo de análisis cualitativo/cuantitativo de FP/FN por modelo, fuente y escenario (usado por `evaluate_models.py`). | Predicciones reales | `reports/error_analysis.json`, `reports/error_analysis.md` |
| **`build_presentation.py`** | Genera la presentación oficial 16:9 del Trabajo Final sincronizada 100% con `reports/*.json`, `figures/*.png` y `figures/mvp/*.png`. | `reports/*.json`, 12 imágenes PNG | `Presentacion_SentinelPhish_UTP.pptx` (15 láminas) |
| **`build_study_guide_pdf.py`** | Genera el manual PDF integral y autosuficiente de estudio y defensa oral con fuentes Unicode `DejaVu`, `reports/*.json`, `app/triage_engine.py` y 9 figuras PNG (soporta `--verify`). | `reports/*.json`, `triage_engine.py`, 9 PNG | `Guia_Estudio_y_Sustentacion_SentinelPhish.pdf` (20 páginas) |
| **`audit_pdf.py`** | Auditoría automatizada de calidad, 12 capítulos, gobernanza Cap. IX y 5 conclusiones Cap. X del PDF final. | PDF exportado del informe | `21/21 checks PASS` |

*(Scripts históricos heredados del Avance 2 de octubre de 2026 archivados en `docs/archive-oct2026/` para no contaminar los scripts activos del Trabajo Final: `generate_presentation.py`, `generate_definitive_presentation.py`.)*

---

## 3. Secuencia de Ejecución Completa

```powershell
.\.venv\Scripts\python.exe scripts\download_data.py
.\.venv\Scripts\python.exe scripts\build_spanish_train_corpus.py
.\.venv\Scripts\python.exe scripts\prepare_dataset.py
.\.venv\Scripts\python.exe scripts\build_eval_es.py
.\.venv\Scripts\python.exe scripts\generate_eda_figures.py
.\.venv\Scripts\python.exe scripts\train_baseline.py
.\.venv\Scripts\python.exe scripts\train_bilstm.py
.\.venv\Scripts\python.exe scripts\train_hybrid.py
.\.venv\Scripts\python.exe scripts\benchmark_latency.py
.\.venv\Scripts\python.exe scripts\evaluate_models.py
.\.venv\Scripts\python.exe scripts\build_presentation.py
.\.venv\Scripts\python.exe scripts\build_study_guide_pdf.py --verify
```

---

## 4. Referencias Cruzadas

- [Guía de Entrenamiento](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/guides/training.md)
- [Experiment Log](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/experiment-log.md)
- [Comparison Table SSOT](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/comparison_table.md)
