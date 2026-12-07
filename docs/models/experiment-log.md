# Registro de Experimentos — SentinelPhish (NovaFin S.A.C.)

> Fuente única de verdad (SSOT) sincronizada con [`reports/dataset_audit.json`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/dataset_audit.json), [`reports/model_comparison.json`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/model_comparison.json) (`2026-12-05`), [`reports/latency_benchmark.json`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/latency_benchmark.json) (`2026-12-05`, `batch_size=1`, `N=200×3=600`, `warmup=20`, `network_io_ms=0.0`, `torch_num_threads=8`), [`reports/metrics_by_source.json`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/metrics_by_source.json) y [`reports/triage_bands_report.json`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/triage_bands_report.json).

---

## 1. Bitácora de Experimentos Ejecutados en Entorno Local CPU (`CUDA=False`)

| ID | Fecha | Modelo / Rol | Configuración Clave | Split Evaluado | Tiempo Entrenamiento | Accuracy | F1-Macro | ROC-AUC | Latencia CPU (`mean` / `p95`) | Veredicto |
| :---: | :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **EXP-001** | 2026-12-05 | **Baseline**: TF-IDF + LinearSVC Calibrado (`svm_pipeline.joblib`) | `max_features=10k`, `(1,2)`, `C=1.0` (elegido en `val.csv`), `Isotonic cv=5` | `test.csv` ($N=4,026$) | `21.26 s` (búsqueda `95.05 s`) | `99.83%` | `99.71%` | `0.9996` | `3.98 / 6.26 ms` | Cumple cota base (filtro rápido) |
| **EXP-002A** | 2026-12-05 | **BiLSTM Inicial** (`bilstm_initial.pt`) | `embed=64`, `hidden=64`, `len=100`, `vocab=12k`, `3 epochs`, `lr=0.003` | `val.csv` ($N=4,099$) | `54.27 s` | `99.66%` | `99.44%` | `0.9999` | — | Referencia previa sin calibración T |
| **EXP-002B** | 2026-12-05 | **Modelo Avanzado**: PyTorch BiLSTM v2 (`bilstm_classifier.pt`) | `embed=96`, `hidden=96`, `len=256`, `vocab=20k`, `max_mean`, `label_smoothing=0.03`, `T=0.4553` | `test.csv` ($N=4,026$) | `622.57 s` | `99.38%` | `98.95%` | `0.9991` | **`3.94 / 6.13 ms`** | Competitivo en secuencias |
| **EXP-003** | 2026-12-05 | **Modelo Optimizado**: Ensamble Híbrido Anti-Sesgo 10f (`hybrid_ensemble.joblib`) | `HybridExtraTrees` (`0.50` / CS `0.42`) sobre `val.csv` (`prob_svm` + `prob_char` + `prob_bilstm` + 7 IoCs) | `test.csv` ($N=4,026$) | `81.77 s` (`71.86 s` `char_wb`) | **`99.80%` / `99.83%`** | **`99.66%` / `99.71%`** | **`0.9999`** | `35.41 / 47.15 ms` | **Óptimo integral (AUC, CS y ES)** |
| **EXP-004** | — | DistilBERT (`distilbert-base-uncased`) | Extensión Transformer opcional en GPU | No ejecutado (`CUDA=False`) | — | — | — | — | — | Documentado en ADR-003 sin métricas simuladas |

---

## 2. Resumen del Corpus Curado (Variante 3A + 3B + Ling + ES)

| Sub-dataset | Filas Crudas | Descartados 3A | Post-3A | Limpios Finales | Ham (`0`) | Phishing/Fraude (`1`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `Enron.csv` | `29,767` | `13,976` | `15,791` | `15,474` | `15,474` | `0` |
| `SpamAssasin.csv` | `5,809` | `1,718` | `4,091` | `4,090` | `4,090` | `0` |
| `Ling.csv` | `2,859` | `458` | `2,401` | `2,401` | `2,401` | `0` |
| `Nazario.csv` | `1,565` | `0` | `1,565` | `1,552` | `0` | `1,552` |
| `Nigerian_Fraud.csv` | `3,332` | `0` | `3,332` | `3,291` | `0` | `3,291` |
| **Total Zenodo Real** | **`43,332`** | **`16,152`** | **`27,180`** | **`26,808`** | **`21,965` (81.93%)** | **`4,843` (18.07%)** |
| `novafin_es_train.csv` | `400` *(solo train/val)* | — | — | `400` | `200` | `200` |

- **Cascada pre-split**: `27,180` post-3A $\rightarrow$ `0` vacíos $\rightarrow$ `0` cortos (`<10` chars) $\rightarrow$ `-14` duplicados exactos $\rightarrow$ `-358` duplicados normalizados $\rightarrow$ **`26,808` Zenodo reales limpios**.
- **Splits estratificados por `(source, label)` (`random_state=42`)**:
  - `data/train.csv`: **`19,083`** (`15,534` ham / `3,549` phishing, incl. `320` ES)
  - `data/val.csv`: **`4,099`** (`3,334` ham / `765` phishing, incl. `80` ES)
  - `data/test.csv`: **`4,026`** (`3,297` ham / `729` phishing, **100% Zenodo real, `0` sintéticos**)
  - **Solapamiento normalizado**: `0` entre todos los splits y `eval_es_novafin.csv`.

---

## 3. Tabla Comparativa Oficial en `data/test.csv` ($N = 4,026$)

| Modelo | Accuracy | Precision (Phish) | Recall (Phish) | F1-Macro | ROC-AUC | FPR | FNR | Matriz (`TN / FP / FN / TP`) | Latencia CPU (`mean / p50 / p95 / p99`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline (LinearSVC Calibrado)** | **`99.83%`** | **`99.72%`** | `99.31%` | **`99.71%`** | `0.9996` | **`0.06%`** | `0.69%` | `3,295 / 2 / 5 / 724` | `3.98 / 3.54 / 6.26 / 7.64 ms` |
| **PyTorch BiLSTM v2 Optimizado** | `99.38%` | `98.75%` | `97.81%` | `98.95%` | `0.9991` | `0.27%` | `2.19%` | `3,288 / 9 / 16 / 713` | **`3.94 / 3.77 / 6.13 / 10.18 ms`** |
| **Ensamble Híbrido 10f (`0.50`)** | `99.80%` | `99.59%` | `99.31%` | `99.66%` | **`0.9999`** | `0.09%` | `0.69%` | `3,294 / 3 / 5 / 724` | `35.41 / 34.02 / 47.15 / 64.55 ms` |
| **Ensamble Híbrido 10f (CS `0.42`)** | **`99.83%`** | `99.59%` | **`99.45%`** | **`99.71%`** | **`0.9999`** | `0.09%` | **`0.55%`** | `3,294 / 3 / 4 / 725` | `35.41 / 34.02 / 47.15 / 64.55 ms` |

---

## 4. Desempeño Desglosado por Fuente (`reports/metrics_by_source.json`)

| Fuente en `data/test.csv` | N | Clase | SVM (`Acc` / `FPR` o `Rec`) | BiLSTM v2 (`Acc` / `FPR` o `Rec`) | Híbrido 10f (`Acc` / `FPR` o `Rec`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `enron` | `2,322` | Ham (`0`) | **`99.91%`** / `FPR=0.09%` (`2 FP`) | `99.66%` / `FPR=0.34%` (`8 FP`) | `99.87%` / `FPR=0.13%` (`3 FP`) |
| `ling` | `361` | Ham (`0`) | **`100.00%`** / `FPR=0.00%` (`0 FP`) | `99.72%` / `FPR=0.28%` (`1 FP`) | **`100.00%`** / `FPR=0.00%` (`0 FP`) |
| `spamassassin` | `614` | Ham (`0`) | **`100.00%`** / `FPR=0.00%` (`0 FP`) | **`100.00%`** / `FPR=0.00%` (`0 FP`) | **`100.00%`** / `FPR=0.00%` (`0 FP`) |
| `nazario` | `234` | Phish (`1`) | **`98.29%`** / `Rec=98.29%` (`4 FN`) | `96.15%` / `Rec=96.15%` (`9 FN`) | **`98.29%`** / `Rec=98.29%` (`4 FN`) |
| `nigerian_fraud` | `495` | Phish (`1`) | **`99.80%`** / `Rec=99.80%` (`1 FN`) | `98.59%` / `Rec=98.59%` (`7 FN`) | **`99.80%`** / `Rec=99.80%` (`1 FN`) |

---

## 5. Bandas de Triaje ADR-002 en `data/test.csv` (`reports/triage_bands_report.json`)

| Modelo | BAJO (`P < 0.35`) | MEDIO (`0.35 <= P < 0.75`) | ALTO (`P >= 0.75`) | Captura Ataques (`ALTO+MEDIO`) | FN Críticos en `BAJO` | Legítimos Retenidos (`MEDIO+ALTO`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline SVM** | `3,296` (`3,291` ham / `5` phish) | `4` (`4` ham / `0` phish) | `726` (`2` ham / `724` phish) | `99.31%` (`724/729`) | `5` (`0.69%`) | `6` (`0.18%`) |
| **BiLSTM v2 Optimizado** | `3,303` (`3,287` ham / `16` phish) | `4` (`1` ham / `3` phish) | `719` (`9` ham / `710` phish) | `97.81%` (`713/729`) | `16` (`2.19%`) | `10` (`0.30%`) |
| **Híbrido 10f** | `3,298` (`3,294` ham / `4` phish) | `3` (`1` ham / `2` phish) | `725` (`2` ham / `723` phish) | **`99.45%`** (`725/729`) | **`4`** (`0.55%`) | **`3`** (`0.09%`) |

---

## 6. Benchmark Independiente en Español NovaFin (`data/eval_es_novafin.csv`, $N = 60$)

| Modelo | Crudo (`Acc` / `FPR` / `Recall` / `F1-Macro`) | + Guardrail Contextual (`Acc` / `FPR` / `Recall` / `F1-Macro` / `ROC-AUC`) |
| :--- | :---: | :---: |
| **Baseline SVM** | `83.33%` / `13.33%` / `80.00%` / `83.31%` | `95.00%` / **`3.33%`** / `93.33%` / `95.00%` / `0.9739` (`TN=29, FP=1, FN=2, TP=28`) |
| **BiLSTM v2 Optimizado** | `63.33%` / `63.33%` / `90.00%` / `60.53%` | `95.00%` / `10.00%` / **`100.00%`** / `94.99%` / `0.9622` (`TN=27, FP=3, FN=0, TP=30`) |
| **Ensamble Híbrido 10f** | **`86.67%`** / `20.00%` / **`93.33%`** / **`86.61%`** | **`96.67%`** / `6.67%` / **`100.00%`** / **`96.66%`** / **`0.9917`** (`TN=28, FP=2, FN=0, TP=30`) |

*(Nota: Con guardrail contextual sobre `data/eval_es_novafin.csv`, el **Ensamble Híbrido 10f** cumple holgadamente las cotas ex-ante con `FPR = 6.67% <= 12.0%` y `Recall = 100.00%` (`0` FN BEC), documentado en [`reports/error_analysis.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/error_analysis.md)).*
