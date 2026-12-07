# Model Card: Ensamble Híbrido Anti-Sesgo 10f (`HybridExtraTrees`)

> Ficha técnica sincronizada con [`reports/hybrid_training_log.json`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/hybrid_training_log.json), [`reports/model_comparison.json`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/model_comparison.json) y [`reports/latency_benchmark.json`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/latency_benchmark.json).

---

## 1. Identificación del Modelo

| Campo | Valor |
| :--- | :--- |
| **Nombre** | Ensamble Híbrido Anti-Sesgo (`HybridExtraTrees`, 10 features + `char_wb`) |
| **Rol en el Sistema** | **Modelo Optimizado y Motor Predeterminado en `app/main.py`** |
| **Archivo serializado** | [`models/hybrid_ensemble.joblib`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/models/hybrid_ensemble.joblib) (`1.5450 MB`) |
| **Script generador** | [`scripts/train_hybrid.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/train_hybrid.py) |
| **Modelos base consumidos** | `models/svm_pipeline.joblib` + `char_pipeline` (`char_wb 3-5 Platt`) + `models/bilstm_classifier.pt` |
| **Split de meta-entrenamiento** | `data/val.csv` ($N = 4,099$, Stratified 5-fold CV; `data/test.csv` nunca tocado durante el ajuste) |

---

## 2. Estudio de Ablación Anti-Sesgo (15 Features vs. 10 Features Limpias)

El análisis por fuente en `val.csv` demostró que `Enron` (`N=2,321`) y `Ling` (`N=360`) vienen pre-lowercased (`mean_uppercase_ratio = 0.0000` frente a `0.0727` en `nazario` y `0.1199` en `nigerian_fraud`) y `Enron` posee menor longitud media (`mean_char_len_log = 6.663` vs. `7.748` en `nigerian_fraud`).

Para evitar que el meta-clasificador explotara atajos de formato específicos de cada sub-dataset, se ejecutó una ablación 5-fold CV en `val.csv` excluyendo las **5 features sesgadas** (`char_len_log`, `word_count_log`, `uppercase_ratio`, `exclamation_count`, `html_tag_count`) y conservando las **10 features limpias**:
`[prob_svm, prob_char, prob_bilstm, url_count, has_ip_url, has_suspicious_tld, has_typosquatting, has_dangerous_ext, urgency_hit_count, has_bec_signal]`.

### Comparativa 5-Fold CV sobre `data/val.csv` (Set Limpio 10f)

| Candidato Meta-Clasificador (10f) | `cv_acc_mean` | `cv_f1_macro_mean` | `cv_roc_auc_mean` | `cv_recall_mean` | `cv_fpr_mean` | `log_loss` | Tiempo CV (`s`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `HybridLogisticStacker` | `0.999024` | `0.998391` | `0.999994` | `0.996078` | `0.0003` | `0.003818` | `0.0287` |
| `HybridHistGB` | `0.998780` | `0.997990` | `0.999833` | `0.996078` | `0.0006` | `0.012378` | `0.3604` |
| `HybridRandomForest` | `0.998536` | `0.997587` | `0.999990` | `0.994771` | `0.0006` | `0.003024` | `2.5304` |
| `HybridSoftVotingBlend` | `0.998536` | `0.997589` | `0.999992` | `0.996078` | `0.0009` | `0.002866` | `4.2356` |
| **`HybridExtraTrees` (Seleccionado)** | `0.998536` | `0.997587` | `0.999992` | `0.994771` | `0.0006` | **`0.002862`** | `1.6845` |

- **Impacto de la ablación (`clean_10f - full_15f`)**: apenas `-0.04 pp` (`0.997587` vs. `0.997990` en `f1_macro_mean`) con idéntico `ROC-AUC = 0.999992`, eliminando por completo la dependencia de longitud/mayúsculas de `Enron + Ling`.
- **Umbral cost-sensitive 5:1 calibrado en `val.csv`**: `threshold_opt = 0.42` (reduce el costo `5*FN + FP` en `val.csv` de `22` a `13` y los FN de `4` a `2`).
- **Tiempos de entrenamiento**: `char_subword_fit = 71.86 s`, `meta_feature_extraction_val = 17.22 s`, ajuste total del ensamble `81.77 s`.

---

## 3. Explicabilidad (XAI — `permutation_importance` en `val.csv`)

| Ranking | Feature | Permutation Importance (`F1-Macro`) | Importancia Nativa (`ExtraTrees`) | Coef. Estandarizado (`Logistic`) |
| :---: | :--- | :---: | :---: | :---: |
| 1 | `prob_char` | **`0.500550`** (± `0.006542`) | **`0.553891`** | `+2.783841` |
| 2 | `prob_svm` | `0.000765` (± `0.000379`) | `0.357232` | `+1.983038` |
| 3 | `prob_bilstm` | `0.000685` (± `0.000314`) | `0.088708` | `+0.957179` |
| 4 | `has_bec_signal` | `0.000000` | `0.000146` | `+0.071589` |
| 5–10 | `urgency_hit_count`, `url_count` e IoCs binarios | `0.000000` | `0.000000 – 0.000021` | `-0.097762 – +0.214305` |

---

## 4. Métricas Oficiales en `data/test.csv` ($N = 4,026$)

| Métrica | Valor Umbral `0.50` | Valor Umbral Cost-Sensitive `0.42` |
| :--- | :---: | :---: |
| **Accuracy** | `99.80%` (`0.998013`) | **`99.83%`** (`0.998261`) |
| **Precision (Phishing)** | `99.59%` (`0.995873`) | **`99.59%`** (`0.995879`) |
| **Recall (Phishing)** | `99.31%` (`0.993141`) | **`99.45%`** (`0.994513`) |
| **F1-Macro** | `99.66%` (`0.996646`) | **`99.71%`** (`0.997067`) |
| **ROC-AUC** | **`0.999883`** | **`0.999883`** |
| **FPR / FNR** | `0.09%` / `0.69%` | `0.09%` / **`0.55%`** |
| **Matriz de Confusión** | `TN=3,294`, `FP=3` (`enron`), `FN=5` (`4` nazario, `1` nigerian), `TP=724` | `TN=3,294`, `FP=3`, `FN=4`, `TP=725` |
| **Corrección de errores** | Corrige `20` errores de `BiLSTM v2`. | Menor tasa de FN que Baseline (`4` vs `5` FN). |
| **Latencia CPU (`total_ms`)** | `mean = 35.41 ms` (`std = 7.53`), `p50 = 34.02 ms`, `p95 = 47.15 ms`, `p99 = 64.55 ms` (`SVM 5.18 ms + char_wb 5.08 ms + BiLSTM v2 3.93 ms + 7 IoCs 0.91 ms + ExtraTrees 20.31 ms`; `batch_size=1`, `N=200×3=600`, `warmup=20`, `network_io_ms=0.0`) | Idéntico pipeline de inferencia (`35.41 ms`). |

- **Bandas ADR-002 en `test.csv`**: Captura el **`99.45%`** (`725/729`) de los ataques en `ALTO+MEDIO`, con solo `4` FN críticos en `BAJO` (`0.55%`) y `0.09%` legítimos retenidos (`3/3,297`).
- **Benchmark Español (`eval_es_novafin.csv`, $N=60$)**: Crudo `86.67%` (`Recall=93.33%`, `FPR=20.00%`, `AUC=0.9189`) $\rightarrow$ con Guardrail Contextual **`96.67%`** (`Recall=100.00%` con `0` FN BEC, `FPR=6.67% <= 12.0%`, `F1-Macro=96.66%`, `ROC-AUC=0.9917`).
