# ADR-003: Selección del Modelo Avanzado de Deep Learning y Modelo Optimizado

**Estado**: Aceptado (Con Adenda de Hardware CPU-Only y Ruta B verificada el 2026-12-05)  
**Fecha**: 2026-10-07 (Adenda CPU-Only: 2026-11-16 · Ruta B & Latencia: 2026-12-05)  
**Autor**: Flavio Oré  
**Revisores**: Julio Huaman, Javier Zumaeta

---

## Contexto

El Trabajo Final exige implementar al menos una técnica avanzada de Deep Learning del catálogo (BERT/DistilBERT, CNN, LSTM/BiLSTM) junto con una comparativa sistemática **Baseline vs. Modelo Avanzado vs. Modelo Optimizado**. La inferencia operativa del prototipo MVP para NovaFin Soluciones Financieras S.A.C. debe ejecutarse enteramente en **CPU local** con latencia $\le 150\text{ ms}$ por correo.

---

## Opciones Consideradas

### Opción A: `bert-base-uncased`

- **Parámetros**: ~110M
- **Tamaño en disco**: ~440 MB
- **Latencia CPU estimada**: ~300–500 ms/correo (excede el SLA de 150 ms en CPU local sin aceleración).

### Opción B: `distilbert-base-uncased` (Fine-Tuning en GPU externa)

- **Parámetros**: ~66M (40% menos que BERT-base, Sanh et al., 2019).
- **Requerimiento práctico de entrenamiento**: GPU CUDA (ej. Google Colab NVIDIA T4) para fine-tuning sobre decenas de miles de correos en tiempo acotado.
- **Restricción real de entorno local**: El entorno de ejecución certificado del proyecto opera exclusivamente en **CPU (`CUDA=False`, 12 hilos lógicos, PyTorch `2.14.1+cpu`)** y sin descarga/entrenamiento de pesos Transformer en disco local.

### Opción C: PyTorch BiLSTM v2 + Ensamble Híbrido Anti-Sesgo 10f (CPU-Only Verificado)

- **Modelo Avanzado (Deep Learning Secuencial)**: `BiLSTMTextClassifier` v2 en PyTorch CPU (`models/bilstm_classifier.pt`, `8.37 MB`), entrenado localmente (`embed_dim=96`, `hidden_dim=96`, `max_seq_len=256`, `vocab_size=20,000`, `max_mean` pooling, `FC(64)`, `label_smoothing=0.03`, `class_weights`, `AdamW`, `ReduceLROnPlateau` y Temperature Scaling `T=0.4553`).
- **Modelo Optimizado (Stacking Anti-Sesgo)**: **Ensamble Híbrido 10f (`HybridExtraTrees`)** en [`models/hybrid_ensemble.joblib`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/models/hybrid_ensemble.joblib) (`1.54 MB`), entrenado sobre `data/val.csv` combinando `prob_svm`, `prob_char` (`TF-IDF char_wb 3-5 Platt`), `prob_bilstm` y 7 señales IoC deterministas limpias (incl. `has_bec_signal`, excluyendo 5 variables de formato sesgadas por `Enron + Ling`).

---

## Adenda de Hardware Local CPU-Only (`CUDA=False`)

Para preservar rigor absoluto de **Cero Fabricación y Trazabilidad Empírica (RDD)**:

1. **Modelos ejecutados, serializados y auditados en disco**:
   - **Baseline**: `models/svm_pipeline.joblib` (`TF-IDF + LinearSVC Calibrado`, $C=1.0$).
   - **Modelo Avanzado (Deep Learning)**: `models/bilstm_initial.pt` (inicial) y **`models/bilstm_classifier.pt`** (`PyTorch BiLSTM v2 Optimizado`).
   - **Modelo Optimizado (Predeterminado en MVP)**: **`models/hybrid_ensemble.joblib`** (`Ensamble Híbrido Anti-Sesgo 10f`).
2. **Estado de `DistilBERT`**: En este entorno local **CPU-only (`cuda_available=false`)**, **no se ejecutó** fine-tuning de `distilbert-base-uncased` ni existen pesos `models/distilbert_finetuned/` en disco. Conforme a la política de cero métricas simuladas, `DistilBERT` se mantiene documentado exclusivamente como **extensión futura opcional para entornos con GPU CUDA**, sin reportar métricas sintéticas o no reproducidas.

---

## Decisión

Se certifica como arquitectura oficial ejecutable en CPU local la tríada **Baseline (`LinearSVC` Calibrado) + Modelo Avanzado (`PyTorch BiLSTM v2 Optimizado`) + Modelo Optimizado (`Ensamble Híbrido Anti-Sesgo 10f`)**, adoptando este último como motor predeterminado de [`app/main.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/main.py).

---

## Justificación Empírica (`data/test.csv`, $N=4,026$ & `latency_benchmark.json`: `batch_size=1`, `N=200×3=600`, `warmup=20`, `network_io_ms=0.0`, `torch_num_threads=8`)

| Modelo | Accuracy | Recall (Phishing) | F1-Macro | ROC-AUC | FPR | Latencia CPU (`mean` / `p50` / `p95`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline (`LinearSVC` Calibrado)** | **99.83%** | 99.31% | **99.71%** | 0.9996 | **0.06%** | 3.98 / 3.54 / 6.26 ms |
| **PyTorch BiLSTM v2 Optimizado** | 99.38% | 97.81% | 98.95% | 0.9991 | 0.27% | **3.94 / 3.77 / 6.13 ms** |
| **Ensamble Híbrido 10f (`0.50` / CS `0.42`)** | 99.80% / **99.83%** | 99.31% / **99.45%** | 99.66% / **99.71%** | **0.9999** | 0.09% | 35.41 / 34.02 / 47.15 ms |

1. **Máximo ROC-AUC, Cost-Sensitive Recall y Dominio en Español**: En `test.csv` logra `ROC-AUC = 0.9999` (corrige `20` errores de BiLSTM), `99.45%` captura en bandas `ALTO+MEDIO`, y con umbral cost-sensitive 5:1 calibrado en `val.csv` (`0.42`) alcanza `F1-Macro = 99.71%` y `Recall = 99.45%` (`4` FN vs. `5` FN del Baseline). En español (`eval_es_novafin.csv`, $N=60$) lidera ampliamente con **`96.67%` Acc, `100.00%` Recall (`0` FN BEC), `6.67%` FPR ($\le 12.0\%$) y `0.9917` ROC-AUC**.
2. **Cumplimiento holgado del SLA CPU**: La inferencia conjunta del Ensamble Híbrido 10f (`SVM 5.18 ms + char_wb 5.08 ms + BiLSTM v2 3.93 ms + 7 IoCs 0.91 ms + ExtraTrees 20.31 ms`) registra `mean = 35.41 ms`, `p50 = 34.02 ms` y `p95 = 47.15 ms` (`p99 = 64.55 ms`), `4.2x` por debajo del límite de `150.0 ms`.
3. **Eliminación de sesgo de fuente**: La ablación 15f vs. 10f en `train_hybrid.py` demostró que excluir las 5 variables de formato evita explotar el pre-lowercasing de `Enron + Ling` (`uppercase_ratio=0.0`) variando apenas `-0.04 pp` F1 CV.

---

## Consecuencias

**Positivas**:
- Reproducibilidad completa 100% offline en CPU local sin dependencias de GPU en la nube.
- Defensa en profundidad real: TF-IDF word (`LinearSVC`) + subpalabras de caracteres (`char_wb 3-5 Platt`) + secuencia neuronal bidireccional (`BiLSTM v2`) + 7 señales IoC limpias (incl. BEC).

**Negativas / Limitaciones conocidas**:
- El entrenamiento de `BiLSTM v2 Optimizado` en CPU toma `622.57 s` (~10.4 minutos) para 5 épocas (`max_seq_len=256`).
- Una futura migración a `distilbert-base-uncased` o `dccuchile/bert-base-spanish-wwm-uncased` requerirá GPU dedicada y re-evaluación formal sobre `test.csv` y `eval_es_novafin.csv`.
