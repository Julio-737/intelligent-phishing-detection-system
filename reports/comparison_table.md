# Tabla Comparativa Oficial de Modelos — Detección de Phishing

> **Conjunto de Evaluación**: `data/test.csv` (N = 4,026 correos: 3,297 Legítimos / 729 Phishing-Fraude)  
> **Umbrales Evaluados**: Clasificación binaria = `0.50` · Bandas de triaje ADR-002 = BAJO `< 0.35` / MEDIO `[0.35, 0.75)` / ALTO `>= 0.75`  
> **Protocolo de Latencia**: `reports/latency_benchmark.json` (CPU local, `batch_size=1`, N=200×3=600 mediciones, warmup=20, red aislada `network_io_ms=0.0`)

## 1. Tabla Comparativa Oficial (`GUIA-DOCUMENTO-PROY_IA.pdf` pág. 7)

| Rol | Modelo | Métrica Principal (F1-Macro) | Accuracy | Precision (Phishing) | Recall (Phishing) | ROC-AUC | FPR | Tiempo Entrenamiento | Latencia CPU (`mean` / `p50` / `p95`) | Veredicto |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Baseline** | TF-IDF + LinearSVC Calibrado | **99.71%** | 99.83% | 99.72% | 99.31% | 0.9996 | 0.06% | 21.26 s | 3.98 / 3.54 / 6.26 ms | Cumple cota base (filtro rápido) |
| **Modelo avanzado** | PyTorch BiLSTM Optimizado | **98.95%** | 99.38% | 98.75% | 97.81% | 0.9991 | 0.27% | 622.57 s | 3.94 / 3.77 / 6.13 ms | Competitivo en secuencias |
| **Modelo optimizado** | Ensamble Híbrido Anti-Sesgo (HybridExtraTrees, 10f) | **99.66%** | 99.80% | 99.59% | 99.31% | 0.9999 | 0.09% | 81.77 s | 35.41 / 34.02 / 47.15 ms | Óptimo integral (F1-Macro y ROC-AUC) |

## 1.1 Incertidumbre Estadística — Intervalos de Confianza Bootstrap 95% (`n_bootstrap=1000`, estratificado, `seed=42`, umbral=`0.50`)

### Split `data/test.csv` (N = 4,026)

| Modelo | Accuracy (IC 95%) | F1-Macro (IC 95%) | Recall Phishing (IC 95%) | Precision Phishing (IC 95%) | FPR (IC 95%) | ROC-AUC (IC 95%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline SVM** | 99.83% [99.70%, 99.95%] | 99.71% [99.50%, 99.92%] | 99.31% [98.76%, 99.86%] | 99.72% [99.31%, 100.00%] | 0.06% [0.00%, 0.15%] | 0.9996 [0.9990, 0.9999] |
| **BiLSTM Optimizado** | 99.38% [99.13%, 99.63%] | 98.95% [98.53%, 99.37%] | 97.81% [96.71%, 98.90%] | 98.75% [97.93%, 99.44%] | 0.27% [0.12%, 0.46%] | 0.9991 [0.9982, 0.9997] |
| **Híbrido Anti-Sesgo 10f** | 99.80% [99.65%, 99.93%] | 99.66% [99.41%, 99.87%] | 99.31% [98.76%, 99.86%] | 99.59% [99.04%, 100.00%] | 0.09% [0.00%, 0.21%] | 0.9999 [0.9997, 1.0000] |

### Benchmark `data/eval_es_novafin.csv` + Guardrail Contextual (N = 60)

| Modelo | Accuracy (IC 95%) | F1-Macro (IC 95%) | Recall Phishing (IC 95%) | Precision Phishing (IC 95%) | FPR (IC 95%) | ROC-AUC (IC 95%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline SVM + Guardrail** | 95.00% [88.33%, 100.00%] | 95.00% [88.33%, 100.00%] | 93.33% [83.33%, 100.00%] | 96.55% [90.00%, 100.00%] | 3.33% [0.00%, 10.00%] | 0.9739 [0.9178, 1.0000] |
| **BiLSTM Optimizado + Guardrail** | 95.00% [90.00%, 100.00%] | 94.99% [89.90%, 100.00%] | 100.00% [100.00%, 100.00%] | 90.91% [83.33%, 100.00%] | 10.00% [0.00%, 20.00%] | 0.9622 [0.9022, 1.0000] |
| **Híbrido Anti-Sesgo 10f + Guardrail** | 96.67% [91.67%, 100.00%] | 96.66% [91.61%, 100.00%] | 100.00% [100.00%, 100.00%] | 93.75% [85.71%, 100.00%] | 6.67% [0.00%, 16.67%] | 0.9917 [0.9700, 1.0000] |

## 2. Validación Frente a Criterios de Aceptación Cuantitativos

| Métrica Crítica | Umbral Exigido | Baseline | Modelo Avanzado | Modelo Optimizado (Híbrido) | Estado |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Recall Phishing** | >= 88.0% | 99.31% | 97.81% | 99.31% | Cumple |
| **False Positive Rate (FPR)** | <= 12.0% | 0.06% | 0.27% | 0.09% | Cumple |
| **F1-Score Macro** | >= 85.0% | 99.71% | 98.95% | 99.66% | Cumple |
| **ROC-AUC** | >= 0.9200 | 0.9996 | 0.9991 | 0.9999 | Cumple |
| **Latencia CPU (mean / p95)** | <= 150.0 ms | 3.98 / 6.26 ms | 3.94 / 6.13 ms | 35.41 / 47.15 ms | Cumple |

## 3. Evaluación en Español NovaFin (`data/eval_es_novafin.csv`, N=60)

| Modelo | Accuracy (Crudo) | FPR (Crudo) | Recall (Crudo) | Accuracy (+ Guardrail) | FPR (+ Guardrail) | Recall (+ Guardrail) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Baseline SVM | 83.33% | 13.33% | 80.00% | 95.00% | 3.33% | 93.33% |
| BiLSTM Optimizado | 63.33% | 63.33% | 90.00% | 95.00% | 10.00% | 100.00% |
| Híbrido Anti-Sesgo 10f | 86.67% | 20.00% | 93.33% | 96.67% | 6.67% | 100.00% |

---
*Artefacto generado automáticamente por `scripts/evaluate_models.py` (100% empírico).*