# 🛡️ Guía Definitiva de Repaso y Defensa Oral Individual

## Proyecto SentinelPhish — NovaFin Soluciones Financieras S.A.C.

### Asignatura: Inteligencia Artificial (38350) — UTP SJL · Ciclo 2026-2

**Docente Titular**: Prof. Jimmy Johan Ramos Ruelas  
**Equipo Técnico**: Flavio Oré (Líder Técnico & Arquitectura IA) · Julio Huaman (Ingeniería de Datos & Evaluación) · Javier Zumaeta (Integración MVP & Gobernanza)

---

> [!IMPORTANT]
> **PROPÓSITO Y OBJETIVO DE ESTA GUÍA**:  
> Este documento está diseñado para que cualquier integrante del equipo pueda repasar el proyecto **desde cero en 30 minutos** y responder con solvencia técnica, trazabilidad empírica y seguridad las **preguntas individuales** en la sustentación del Trabajo Final.
>
> *También disponible en formato PDF portable, ilustrado y autocontenido (20 páginas, 9 figuras comentadas y glosario completo): [`Guia_Estudio_y_Sustentacion_SentinelPhish.pdf`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/Guia_Estudio_y_Sustentacion_SentinelPhish.pdf) (regenerable con `scripts/build_study_guide_pdf.py --verify`) y el guion paso a paso de la demo en vivo con 7 casos listos para copiar y pegar: [`docs/guides/live-demo-playbook.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/guides/live-demo-playbook.md).*
>
> *Todas las cifras de esta guía coinciden al 100% con la fuente única de verdad (`reports/*.json`) y los modelos reales en disco (`models/`).*

---

## 🧭 ÍNDICE GENERAL DE REPASO

1. [Ficha Ejecutiva del Proyecto (En 3 Minutos)](#1-ficha-ejecutiva-del-proyecto-en-3-minutos)
2. [Los 7 Números de Oro que DEBES Memorizar](#2-los-7-números-de-oro-que-debes-memorizar)
3. [Conceptos Clave Explicados con Claridad](#3-conceptos-clave-explicados-con-claridad)
4. [El Corpus Curado 3A+3B+Ling y el Blindaje Anti-Fuga](#4-el-corpus-curado-3a3b-y-el-blindaje-anti-fuga)
5. [La Trinidad Experimental Real: Baseline vs. BiLSTM v2 vs. Híbrido 10f](#5-la-trinidad-experimental-real-baseline-vs-bilstm-vs-híbrido-10f)
6. [El Prototipo MVP en Streamlit y Arquitectura de 2 Planos](#6-el-prototipo-mvp-en-streamlit-y-arquitectura-de-2-planos)
7. [Cronograma Táctico de Exposición (10 Minutos Cronometrados)](#7-cronograma-táctico-de-exposición-10-minutos-cronometrados)
8. [Simulador de las 10 Preguntas Típicas del Docente (Con Respuestas Modelo)](#8-simulador-de-las-10-preguntas-típicas-del-docente)
9. [Especialización y Preparación por Rol de Integrante](#9-especialización-y-preparación-por-rol-de-integrante)
10. [Banco de Preguntas Trampa y Repreguntas Blitz](#10-banco-de-preguntas-trampa-y-repreguntas-blitz)
11. [Chuleta de Memoria de Último Minuto (Cheat Sheet)](#11-chuleta-de-memoria-de-último-minuto-cheat-sheet)

---

## 1. FICHA EJECUTIVA DEL PROYECTO (EN 3 MINUTOS)

### ¿Qué es SentinelPhish?

Un sistema inteligente de detección temprana de phishing y triaje automatizado de correos corporativos en **3 niveles de riesgo operativo** (**BAJO**, **MEDIO** y **ALTO**), ejecutado al 100% en CPU local sin consumo de APIs externas de pago.

### ¿Cuál es la empresa caso de estudio?

**NovaFin Soluciones Financieras S.A.C.**, una fintech peruana especializada en microcréditos productivos y factoring digital para micro y pequeñas empresas (MYPEs). Cuenta con **45 colaboradores** y opera con liquidaciones vinculadas a **CAVALI** y comprobantes electrónicos de **SUNAT**.

### ¿Cuál es el problema de negocio y ciberseguridad?

- En simulacros controlados realizados en 2026, el personal de NovaFin registró una **tasa de vulnerabilidad inicial del 18.5%** ante *spear phishing*.
- **Dilema asimétrico**: Un **Falso Negativo** (dejar pasar un ataque) expone credenciales o desvía desembolsos; un **Falso Positivo** (retener una factura legítima) frena la cadena de pagos de clientes MYPE.

### ¿Cuáles son los 3 modelos reales entrenados y certificados en disco?

1. **Modelo Baseline (`models/svm_pipeline.joblib`)**: `TfidfVectorizer` (10,000 unigramas y bigramas, `sublinear_tf=True`) + `LinearSVC(C=1.0, class_weight='balanced')` calibrado con **regresión isotónica** (`CalibratedClassifierCV`, `cv=5`). Latencia CPU `p50 = 3.54 ms` / `p95 = 6.26 ms` (`mean = 3.98 ms`, `p99 = 7.64 ms`).
2. **Modelo Avanzado Deep Learning (`models/bilstm_classifier.pt`)**: Red Neuronal Recurrente **PyTorch BiLSTM v2 Optimizado** (`embed_dim=96`, `hidden_dim=96`, `max_seq_len=256`, `vocab_size=20,000`, `max_mean` pooling, `label_smoothing=0.03`, Temperature Scaling `T=0.4553`). Latencia CPU `p50 = 3.77 ms` / `p95 = 6.13 ms` (`mean = 3.94 ms`, `p99 = 10.18 ms`).
3. **Modelo Optimizado — Predeterminado en MVP (`models/hybrid_ensemble.joblib`)**: **Ensamble Híbrido Anti-Sesgo 10f (`HybridExtraTrees`)** entrenado por stacking en `data/val.csv` combinando `prob_svm` + `prob_char` (`TF-IDF char_wb 3-5 Platt`) + `prob_bilstm` + 7 señales IoC deterministas limpias (incl. `has_bec_signal`, tras ablación 15f vs. 10f). Latencia CPU `p50 = 34.02 ms` / `p95 = 47.15 ms` (`mean = 35.41 ms`, `p99 = 64.55 ms`).

*(Nota de transparencia ADR-003: en este entorno local CPU-only `CUDA=False`, `DistilBERT` queda documentado únicamente como extensión opcional para entornos con GPU CUDA, sin métricas simuladas).*

### ¿Qué innovaciones tiene el prototipo funcional MVP?

- **Motor puro desacoplado (`app/triage_engine.py`)**: validación fail-fast (`subject <= 500`, `body <= 50,000`, `combined >= 10`), saneamiento HTML preservando enlaces `<a href>`, 7 IoCs limpios (incl. `has_bec_signal`), guardrail contextual y triaje ADR-002.
- **Bandeja en vivo IMAP SSL pasiva (`app/email_gateway.py`)**: conexión TLS puerto 993 usando **`BODY.PEEK[]`** cuando `mark_read=False` (no altera `\Seen`; aclaramos explícitamente que es inspección pasiva de bandeja, **no** bloqueo SMTP pre-entrega a nivel MTA).
- **Benchmark independiente en español (`data/eval_es_novafin.csv`, `60` correos)** y suite automatizada **`75 passed`** en `pytest` (`63` ML/guardrails/gateway/MVP + `6` auditoría PDF + `6` presentación PPTX).

---

## 2. LOS 7 NÚMEROS DE ORO QUE DEBES MEMORIZAR

| # | Métrica / Indicador | Cifra Exacta (SSOT) | Significado y Justificación Técnica |
| :-: | :--- | :---: | :--- |
| **1** | **Corpus Curado 3A+3B+Ling+ES** | **`26,808` reales + `400` ES** | Desde `43,332` crudos Zenodo (incl. `Ling.csv`, `-16,152` spam, `-14` exactos, `-358` norm): **`21,965` ham (`81.93%`)** y **`4,843` phishing/fraude (`18.07%`)**, más `400` ES en `train`/`val` y **`60`** en `eval_es_novafin.csv`. |
| **2** | **Partición Estratificada** | **`19,083 / 4,099 / 4,026`** | Split `70 / 15 / 15` por `(source, label)` con `random_state=42`. Test ciego (`4,026`): `3,297` ham / `729` phishing, **100% Zenodo real (`0` sintéticos, `0` fuga)**. |
| **3** | **Recall de Phishing (`test.csv`)** | **`99.31%` (`0.50`) / `99.45%` (`0.42`)** | Con Híbrido 10f: `5` FN a `0.50` y `4` FN con umbral cost-sensitive 5:1 (`0.42`), superando al Baseline (`99.31%`, `5` FN) y BiLSTM v2 (`97.81%`, `16` FN). Cota mínima: $\ge 88.0\%$. |
| **4** | **FPR (Falsos Positivos)** | **`0.06%`** (SVM) / **`0.09%`** (Híbrido) | Apenas `2` FP (SVM) o `3` FP (Híbrido) sobre `3,297` ham (`0.27%` en BiLSTM v2). Cota máxima tolerada: $\le 12.0\%$. |
| **5** | **ROC-AUC (`test.csv`)** | **`0.9999`** (Híbrido 10f) | Máxima discriminación global (`0.9996` SVM, `0.9991` BiLSTM v2). Umbral exigido: $\ge 0.9200$. |
| **6** | **Latencia CPU (`p50 / p95`)** | **`3.54 / 6.26 ms`** (SVM)<br/>**`3.77 / 6.13 ms`** (BiLSTM v2)<br/>**`34.02 / 47.15 ms`** (Híbrido) | Protocolo uniforme CPU (`batch_size=1`, `N=200×3=600`, `warmup=20`, `network_io_ms=0.0`, `torch_num_threads=8`): medias `3.98`, `3.94` y `35.41 ms`. Todos muy debajo del SLA `< 150.0 ms`. |
| **7** | **F1-Macro y Benchmark ES** | **`99.66%` (`99.71%` CS)** / **`96.67%` Acc ES** | En `test.csv`: `99.71%` SVM, `98.95%` BiLSTM v2, `99.66%` Híbrido (`99.71%` a `0.42`). En `eval_es_novafin.csv` ($N=60$), Híbrido 10f + guardrail alcanza **`96.67%` Acc, `100.00%` Recall (`0` FN BEC), `6.67%` FPR ($\le 12.0\%$) y `0.9917` AUC**. |

---

## 3. CONCEPTOS CLAVE EXPLICADOS CON CLARIDAD

### A. ¿Qué es la Curaduría Variante 3A + 3B + Ling + ES?
- **3A (Purga de spam comercial)**: Descarta todos los `label=1` de `Enron.csv` (`13,976`), `SpamAssasin.csv` (`1,718`) y `Ling.csv` (`458`) —que corresponden a spam publicitario— conservando únicamente sus correos legítimos (`ham`: `15,791` Enron + `4,091` SA + `2,401` Ling antes de deduplicar) para romper el sesgo exclusivo de minúsculas de `Enron`.
- **3B (Ampliación pura de phishing y fraude + corpus ES)**: Combina `Nazario.csv` (`1,565`) y `Nigerian_Fraud.csv` (`3,332`) como phishing/fraude real (`81.93% ham / 18.07% phish` en Zenodo limpio) más `400` correos bilingües de entrenamiento (`novafin_es_train.csv`: `320` en `train` + `80` en `val`) sin tocar `test.csv` ni `eval_es_novafin.csv`.

### B. ¿Por qué `LinearSVC` necesita Calibración Isotónica y cómo se eligió `C=1.0`?
- `LinearSVC` entrega distancias con signo al hiperplano, no probabilidades en $[0, 1]$. `CalibratedClassifierCV(method='isotonic', cv=5)` transforma esas distancias en probabilidades calibradas indispensables para ADR-002 y para el stacking híbrido.
- El hiperparámetro `C` se buscó exclusivamente sobre `data/val.csv` (`N=4,099`) en `{0.25, 0.5, 1.0, 2.0}`, seleccionando **`C=1.0`** (`val_f1_macro = 0.998391`, `val_roc_auc = 0.999955`).

### C. ¿Qué evolucionó del BiLSTM Inicial al BiLSTM v2 Optimizado?
- **Inicial (`bilstm_initial.pt`)**: `embed=64`, `hidden=64`, `len=100`, `vocab=12k`, `max` pooling, 3 épocas sin class weights ni Temperature Scaling (`val_f1_macro = 99.44%`).
- **Optimizado v2 (`bilstm_classifier.pt`)**: `embed=96`, `hidden=96`, `len=256`, `vocab=20k`, `max_mean` pooling, `FC(64)`, `label_smoothing=0.03`, `class_weights=[0.614233, 2.688504]`, `AdamW(lr=0.0015)`, `ReduceLROnPlateau`, `clip_grad_norm=1.0` y **Temperature Scaling (`T=0.455279`)** para ampliar la ventana de lectura secuencial a `256` tokens y entregar probabilidades suavizadas/calibradas al ensamble híbrido.

### D. ¿Por qué el Ensamble Híbrido v2 usa 10 features y no 15 (Ablación Anti-Sesgo + `char_wb` + BEC)?
- En `data/val.csv` comprobamos que `Enron` (`N=2,321`) y `Ling` (`N=360`) vienen pre-lowercased (`mean_uppercase_ratio = 0.0000`) frente a `0.120` en `nigerian_fraud`.
- Si incluíamos las 5 variables de formato (`char_len_log`, `word_count_log`, `uppercase_ratio`, `exclamation_count`, `html_tag_count`), el meta-clasificador podía explotar un atajo de formato en lugar de contenido malicioso.
- Al removerlas mediante ablación en 5-fold CV, el **`HybridExtraTrees` de 10 features** (`prob_svm`, `prob_char` [TF-IDF `char_wb` 3-5 calibrado Platt], `prob_bilstm`, `url_count`, `has_ip_url`, `has_suspicious_tld`, `has_typosquatting`, `has_dangerous_ext`, `urgency_hit_count`, `has_bec_signal`) mantuvo `cv_f1_macro = 0.997587` (diferencia mínima de `-0.04 pp` vs. 15f `0.997990`, log-loss `0.002862`) eliminando el sesgo de formato.

### E. ¿Cómo funciona el Triaje Multiclase (ADR-002), el Guardrail Contextual y `has_bec_signal`?
- **ADR-002**: El clasificador binario produce $P(\text{phishing})$ y la capa operativa la mapea a **BAJO** ($P < 0.35$), **MEDIO** ($0.35 \le P < 0.75$) y **ALTO** ($P \ge 0.75$).
- **Guardrail Contextual (`apply_contextual_guardrail`) + `has_bec_signal`**:
  - Si un correo legítimo no tiene indicadores de compromiso (`has_zero_iocs`, excluyendo señales BEC) o solo apunta a dominios institucionales verificados (`has_trusted_workflow`, `cavali.com.pe`, `sunat.gob.pe`, `novafin.com.pe`), acota la salida a $P \le 0.05$ (`BAJO`).
  - Si detecta **`has_bec_signal`** (solicitud discreta de transferencia urgente, cambio de CCI o cuenta recaudadora), activa un piso de riesgo (`>= 0.45`), y si detecta extensión peligrosa, IP directa, URL maliciosa con urgencias o urgencia múltiple sin dominio confiable, escala a $P \ge 0.85$ (`ALTO`).

---

## 4. EL CORPUS CURADO 3A+3B+LING Y EL BLINDAJE ANTI-FUGA

```mermaid
flowchart TD
    Raw["5 Fuentes Zenodo Crudas<br/>43,332 registros<br/>(Nazario 1,565 + Nigerian 3,332 + SA 5,809 + Enron 29,767 + Ling 2,859)"] --> Filter3A["Filtro Variante 3A+3B<br/>Descarta 16,152 spam comercial → 27,180"]
    Filter3A --> Clean["Deduplicación Pre-Split<br/>-14 exactos, -358 norm → 26,808 reales + 400 ES (train/val)"]
    Clean --> Split["Split Estratificado por (source, label), seed=42"]
    Split --> Train["Train: 19,083<br/>Fit TF-IDF, char_wb, Vocab BiLSTM y Class Weights"]
    Split --> Val["Val: 4,099<br/>Selección C=1.0, T Scaling, Stacking 10f, Umbral CS 0.42"]
    Split --> Test["Test Ciego: 4,026 (100% Zenodo real)<br/>Evaluación Final Única (0 sintéticos, 0 solapamiento)"]
```

---

## 5. LA TRINIDAD EXPERIMENTAL REAL: BASELINE VS. BILSTM V2 VS. HÍBRIDO 10F

Evaluación real sobre `data/test.csv` ($N = 4,026$: `3,297` ham / `729` phishing) y `reports/latency_benchmark.json`:

| Métrica | Baseline (`LinearSVC` Calibrado) | PyTorch BiLSTM v2 Optimizado | Ensamble Híbrido 10f (`0.50` / CS `0.42`) | Criterio Ex-Ante |
| :--- | :---: | :---: | :---: | :---: |
| **Accuracy** | `99.83%` | `99.38%` | **`99.80%` / `99.83%`** | — |
| **Precision (Phishing)** | **`99.72%`** | `98.75%` | `99.59%` / `99.59%` | — |
| **Recall (Phishing)** | `99.31%` (`5` FN) | `97.81%` (`16` FN) | **`99.31%` (`5` FN) / `99.45%` (`4` FN)** | $\ge 88.0\%$ ✅ |
| **F1-Score Macro** | `99.71%` | `98.95%` | **`99.66%` / `99.71%`** | $\ge 85.0\%$ ✅ |
| **FPR** | **`0.06%`** (`2` FP) | `0.27%` (`9` FP) | `0.09%` (`3` FP) / `0.09%` (`3` FP) | $\le 12.0\%$ ✅ |
| **ROC-AUC** | `0.9996` | `0.9991` | **`0.9999`** | $\ge 0.9200$ ✅ |
| **Latencia CPU (`mean` / `p50` / `p95`)** | `3.98 / 3.54 / 6.26 ms` | **`3.94 / 3.77 / 6.13 ms`** | `35.41 / 34.02 / 47.15 ms` | $< 150.0\text{ ms}$ ✅ |
| **Artefacto en Disco** | `svm_pipeline.joblib` (`0.75 MB`) | `bilstm_classifier.pt` (`8.37 MB`) | `hybrid_ensemble.joblib` (`1.55 MB`) | 100% local |

- **Complementariedad real**: El Ensamble Híbrido 10f corrige **`20` errores** de BiLSTM, logra el mayor ROC-AUC (`0.9999`), mayor captura en bandas `ALTO+MEDIO` (`99.45%`) y lidera en español (`96.67% Acc`, `100.00% Recall`, `6.67% FPR`, `0.9917 AUC`).

---

## 6. EL PROTOTIPO MVP EN STREAMLIT Y ARQUITECTURA DE 2 PLANOS

1. **Plano Offline (`scripts/`)**: Entrenamiento, calibración, ablación anti-sesgo, benchmark de latencia CPU y generación de reportes SSOT + 8 figuras PNG a 300 DPI.
2. **Plano Online (`app/`)**:
   - `app/triage_engine.py`: Validación (`subject <= 500`, `body <= 50,000`, `combined >= 10`), saneamiento HTML preservando `<a href>`, extracción de 7 IoCs limpios (incl. `has_bec_signal`), guardrail y triaje ADR-002.
   - `app/email_gateway.py`: Conexión `IMAP4_SSL` puerto 993 con **`BODY.PEEK[]`** cuando `mark_read=False` (lectura pasiva; no es bloqueo SMTP pre-entrega) y Zero-Secret Isolation.
   - `app/main.py`: Selector de los 3 motores reales (**Ensamble Híbrido 10f predeterminado**), telemetría leída desde `reports/*.json` y 3 casos predefinidos NovaFin.
   - **Verificación RDD**: `.\.venv\Scripts\python.exe -m pytest tests\ -v` $\rightarrow$ **`75 passed`** (`63` ML/guardrails/gateway/MVP + `6` `audit_pdf.py` + `6` `test_presentation.py`).

---

## 7. CRONOGRAMA TÁCTICO DE EXPOSICIÓN (10 MINUTOS CRONOMETRADOS)

- **0:00 – 2:00 (Julio Huaman)**: Caso NovaFin (`18.5%` vulnerabilidad inicial), asimetría FP/FN y curaduría 3A+3B+Ling (`43,332` $\rightarrow$ `26,808` reales + `400` ES, splits `19,083 / 4,099 / 4,026` con `0` fuga y `test` 100% real, más `eval_es_novafin.csv` `60`).
- **2:00 – 5:30 (Flavio Oré)**: Arquitectura de 2 planos, Baseline `LinearSVC` calibrado (`C=1.0`), `BiLSTM v2 Optimizado` (`max_mean`, `T=0.455`), **Ensamble Híbrido 10f** (`char_wb 3-5` + ablación 15f $\rightarrow$ 10f), tabla comparativa en `test.csv` (`AUC 0.9999`, `F1 99.66%` / `99.71%` CS `0.42`, `35.41 ms`), y evolución real en español (`eval_es_novafin.csv`: `96.67% Acc`, `6.67% FPR <= 12%`, `100.00% Recall` con `0` FN BEC).
- **5:30 – 8:30 (Javier Zumaeta)**: Demo en vivo de `app/main.py` con Ensamble Híbrido 10f predeterminado (Caso 1 `21.17% BAJO`, Caso 2 `72.10% MEDIO`, Caso 3 `100.00% ALTO`, Caso 6 ES `0.86% BAJO`, Caso 7 BEC `99.71% ALTO`), bandeja IMAP SSL pasiva con `BODY.PEEK[]` y Zero-Secret Isolation.
- **8:30 – 10:00 (Equipo)**: Conclusiones cuantitativas (cumplimiento integral en `test.csv` y `eval_es_novafin.csv`), ROI PMI austero y verificación **`75 passed`** en `pytest`.

---

## 8. SIMULADOR DE LAS 10 PREGUNTAS TÍPICAS DEL DOCENTE

### PREGUNTA 1: Datos, Variante 3A+3B+Ling y Cero Data Leakage
> *"¿De dónde salieron los datos, cuántos registros usaron y cómo demuestran que no hubo fuga de información?"*
- **Respuesta**: *"Partimos del corpus Zenodo de Champa et al. (2024, DOI `10.5281/zenodo.8339691`) con cinco fuentes (`43,332` filas crudas, incorporando `Ling.csv`). Aplicamos curaduría **3A+3B**: descartamos `16,152` registros de spam comercial (`Enron`, `SpamAssassin` y `Ling`), consolidando **`26,808` correos reales limpios** (`21,965` ham / `4,843` phishing-fraude) tras deduplicar `14` exactos y `358` normalizados. Además generamos `400` correos bilingües de entrenamiento (`novafin_es_train.csv`) inyectados únicamente en `train` (`320`) y `val` (`80`), resultando en **`19,083` train / `4,099` val / `4,026` test** (`test.csv` 100% Zenodo real, `0` sintéticos). `reports/dataset_audit.json` certifica **`0` solapamiento normalizado** entre los splits y `eval_es_novafin.csv`."*

### PREGUNTA 2: Por qué no basta el Accuracy y cuál es el trade-off FP/FN
> *"Veo más de 99% de Accuracy. ¿Por qué miran otras métricas?"*
- **Respuesta**: *"Porque el dataset curado tiene desbalance (`81.93%` ham / `18.07%` phishing) y los errores tienen costo asimétrico en NovaFin. Exigimos ex-ante `Recall >= 88%` y `FPR <= 12%`. El Ensamble Híbrido 10f logra **`99.31%` de Recall** a `0.50` (`5` FN) y **`99.45%`** a umbral cost-sensitive `0.42` (`4` FN en `4,026` correos) con **`0.09%` de FPR** (`3` FP)."*

### PREGUNTA 3: Calibración Isotónica y selección de `C=1.0`
> *"¿Cómo obtuvieron probabilidades del SVM y cómo eligieron `C`?"*
- **Respuesta**: *"`LinearSVC` devuelve distancias al hiperplano, no probabilidades. Aplicamos `CalibratedClassifierCV(method='isotonic', cv=5)`. La búsqueda de `C` en `{0.25, 0.5, 1.0, 2.0}` se ejecutó exclusivamente en `data/val.csv`, seleccionando **`C=1.0`** con `val_f1_macro = 0.998391` sin tocar `test.csv`."*

### PREGUNTA 4: De 2 clases a 3 niveles de triaje (ADR-002)
> *"¿Por qué muestran 3 niveles si el modelo es binario?"*
- **Respuesta**: *"Por ADR-002 separamos el clasificador binario de la política de riesgo: `P < 0.35` es **BAJO**, `0.35 <= P < 0.75` es **MEDIO** (cuarentena/confirmación) y `P >= 0.75` es **ALTO** (bloqueo/alerta SOC). En `test.csv`, el Híbrido 10f captura el **`99.45%`** (`725/729`) de los ataques entre las bandas ALTO y MEDIO."*

### PREGUNTA 5: ¿Por qué BiLSTM v2 + Ensamble Híbrido 10f en lugar de DistilBERT en producción local?
> *"¿Por qué eligieron BiLSTM v2 y el Ensamble Híbrido 10f en lugar de ejecutar DistilBERT en el MVP?"*
- **Respuesta**: *"Nuestro entorno certificado es **CPU-only (`CUDA=False`)**. Bajo esa restricción entrenamos y auditamos en disco `PyTorch BiLSTM v2 Optimizado` (`F1-Macro 98.95%`, `p50=3.77 ms`, `p95=6.13 ms`) y el **Ensamble Híbrido Anti-Sesgo 10f** (`word SVM + char_wb 3-5 Platt + BiLSTM v2 + 7 IoCs`, `ROC-AUC 0.9999`, `F1-Macro 99.66%` / `99.71%` a `0.42`, `mean=35.41 ms`), muy por debajo del SLA `< 150 ms`. Por rigor empírico, `DistilBERT` quedó documentado en ADR-003 como extensión opcional para GPU sin fabricar métricas locales."*

### PREGUNTA 6: Ablación Anti-Sesgo en el Ensamble Híbrido (15f vs. 10f)
> *"¿Por qué excluyeron 5 features de longitud y mayúsculas en `train_hybrid.py`?"*
- **Respuesta**: *"Porque al auditar `val.csv` comprobamos que `Enron` y `Ling` vienen pre-lowercased en Zenodo (`uppercase_ratio = 0.0000`) frente a `0.120` en `nigerian_fraud`. Con la ablación 5-fold CV comparamos 15 features vs. 10 features limpias (`prob_svm`, `prob_char`, `prob_bilstm` + 7 IoCs incluyendo `has_bec_signal`), eliminando atajos de formato con un impacto mínimo de `-0.04 pp` (`99.80%` a `99.76%` F1 CV)."*

### PREGUNTA 7: Evaluación en Español NovaFin (`eval_es_novafin.csv`) y Resolución de Brecha BEC
> *"El corpus Zenodo está en inglés. ¿Cómo lograron que funcione en español peruano?"*
- **Respuesta**: *"Incorporamos `Ling.csv` (para eliminar el sesgo de minúsculas de Enron), creamos `400` correos bilingües de entrenamiento (`novafin_es_train.csv` solo en `train`/`val` con `0` fuga), retiramos palabras aisladas ambiguas como `'cuenta'` del lexicón de urgencia e implementamos **`has_bec_signal`** en `triage_engine.py`. Como resultado, en `data/eval_es_novafin.csv` ($N=60$), el Ensamble Híbrido 10f + guardrail pasó de `90.00%` Acc (`13.33%` FPR, `2` FN BEC) a **`96.67%` de exactitud, `100.00%` de recall (`0` FN BEC), `6.67%` de FPR ($\le 12.0\%$) y `0.9917` ROC-AUC**."*

### PREGUNTA 8: Gateway IMAP SSL (`BODY.PEEK[]`) y Alcance frente a SMTP
> *"¿El sistema bloquea correos en el servidor SMTP antes de que lleguen?"*
- **Respuesta**: *"No, profesor, nuestro prototipo no es un filtro MTA SMTP pre-entrega. El módulo `app/email_gateway.py` realiza **lectura pasiva vía IMAP4_SSL (puerto 993)** usando el comando **`BODY.PEEK[]`** cuando `mark_read=False`, de modo que analiza el correo sin alterar la bandera `\Seen` en la bandeja y sin almacenar contraseñas en disco ni en `.env`."*

### PREGUNTA 9: Validación de Entradas y Saneamiento HTML en `app/triage_engine.py`
> *"¿Qué pasa si un usuario o un correo malicioso envía HTML oculto, texto vacío o un correo gigante?"*
- **Respuesta**: *"`prepare_email_for_inference()` valida límites fail-fast (`subject <= 500`, `body <= 50,000`), limpia HTML con `strip_html_tags()` preservando los enlaces `<a href>` y eliminando `<script>`/`<style>`, y exige al menos `10` caracteres combinados tras la limpieza antes de invocar cualquier modelo."*

### PREGUNTA 10: Reproducibilidad y Pruebas Automatizadas
> *"¿Cómo garantizan que toda la aplicación y las métricas no fueron editadas a mano?"*
- **Respuesta**: *"Toda métrica del MVP y de los reportes proviene dinámicamente de `reports/*.json` generados por `prepare_dataset.py`, `train_*.py`, `benchmark_latency.py` y `evaluate_models.py`. Además ejecutamos **`pytest tests/ -v`** con **`75` pruebas (`33` gateway/multilingüe + `18` guardrails + `6` TDD calidad/ROI + `6` smoke MVP/`AppTest` + `6` de `audit_pdf.py` + `6` de `test_presentation.py`) pasando al 100%**."*

### PREGUNTA 11: Gestión de Costos PMI, ROI Positivo y Cronograma (Secciones 9.7 y 9.8)
> *"¿Cuánto costó construir esto, cómo eligieron el modelo más rentable y cuál es el presupuesto, ROI y cronograma para llevarlo a NovaFin?"*
- **Respuesta**: *"Separamos transparentemente el **MVP real (`S/ 0.00` desembolsados)** del **piloto productivo austero en NovaFin (`45` colaboradores, `480,000` correos/año)** según [`docs/architecture/cost-management-pmi.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/architecture/cost-management-pmi.md):"*
  - **Personal y Costo por Modelo (`9.7.1`–`9.7.2`)**: El equipo dedicó `280` horas valorizadas en `S/ 14,700` (`110h × S/ 60` + `90h × S/ 50` + `80h × S/ 45`), con gasto real de `S/ 0.00`. En operación, el **Ensamble Híbrido 10f** cuesta **`S/ 13,500/año`** (`S/ 281` por `10,000` correos, `35.41 ms`), logrando un **ahorro directo de `S/ 12,000` a `S/ 26,000/año`** frente a correr Transformers en nube GPU (`S/ 25,500` a `S/ 39,500/año`).
  - **Presupuesto Piloto Austero y ROI Realista (`9.7.3`–`9.7.4`)**: `CAPEX` Año 1 `S/ 18,000` + `OPEX` `S/ 13,500/año` + Reserva Contingencia `10%` (`S/ 3,150` Año 1 / `S/ 1,350` Año 2) = **Presupuesto Base Total `S/ 34,650` (Año 1), `S/ 14,850` (Año 2) y `S/ 49,500` (24 meses)**; con Reserva de Gestión `5%` (`S/ 1,733` / `S/ 743` / `S/ 2,475`), tope máximo `S/ 36,383` (Año 1). Con beneficio bruto base de `S/ 59,670/año` (`48,750` fraudes evitados + `10,920` ahorro TI; equilibrio en `S/ 23,730`), el **escenario Base** retorna **`+72.21%` en Año 1 (`5.3` meses *payback*)** y **`+141.09%` a 24 meses (`S/ 2.41` por cada sol invertido)**. Incluso en **Conservador** (`S/ 32,175/año`) retorna **`+30.00%` (`S/ 1.30` por sol)** a 24 meses.
  - **Controles y Cronograma PMI (`9.7.5` y `9.8`)**: 4 reglas prácticas alineadas a las 5 columnas de la Matriz RACI (`Tabla 9.1`, fila 6), desarrollo completo en **`16` semanas** (5 fases PMI) y despliegue piloto de **`12` semanas (3 meses)** ejecutando los `S/ 18,000` de inversión inicial. *(Para el guion en vivo de los 7 casos Streamlit, ver [`docs/guides/live-demo-playbook.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/guides/live-demo-playbook.md)).*

---

## 9. ESPECIALIZACIÓN Y PREPARACIÓN POR ROL DE INTEGRANTE

- **Julio Huaman (Datos & Evaluación)**: Curaduría 3A+3B+Ling (`43,332` $\rightarrow$ `26,808` reales) + `400` ES (`novafin_es_train.csv`), cascada de deduplicación (`14` exactos, `358` normalizados), splits (`19,083 / 4,099 / 4,026`, `test` 100% real), `eval_es_novafin.csv` (`60`), desglose por fuente (`metrics_by_source.json`) y análisis de errores (`error_analysis.md`).
- **Flavio Oré (Líder Técnico & Arquitectura IA)**: Arquitectura Offline vs. Online, `LinearSVC` calibrado (`C=1.0`), `BiLSTM Inicial` vs. `BiLSTM v2 Optimizado` (`max_mean`, `T=0.455`), **Ensamble Híbrido 10f** (`char_wb 3-5 Platt` + ablación 15f vs. 10f, `HybridExtraTrees`, umbral CS `0.42`), XAI (`permutation_importance`), protocolo de latencia CPU (`p50/p95`), PMI austero y adenda CPU-only en `ADR-003`.
- **Javier Zumaeta (Integración MVP & Gobernanza)**: `app/main.py` (3 motores, Híbrido 10f predeterminado), `app/triage_engine.py` (validación, saneamiento HTML, guardrail contextual, `has_bec_signal`, triaje ADR-002), `app/email_gateway.py` (IMAP SSL pasivo `BODY.PEEK[]`, Zero-Secret Isolation) y suite **`75 passed`** en `pytest`.

---

## 10. BANCO DE PREGUNTAS TRAMPA Y REPREGUNTAS BLITZ

| Si el Profesor te pregunta... | ❌ Lo que NUNCA debes responder | ✅ Lo que DEBES responder con rigor empírico |
| :--- | :--- | :--- |
| **"¿Por qué no llamaron a la API de OpenAI?"** | *"Porque cuesta dinero."* | *"Por privacidad financiera (Ley N° 29733), latencia y requisito C5: nuestros modelos corren 100% en CPU local entre `3.94 ms` (BiLSTM v2), `3.98 ms` (SVM) y `35.41 ms` (Híbrido 10f)."* |
| **"¿El `prepare_dataset.py` usa NLTK o BeautifulSoup?"** | *"Sí, limpia todo con NLTK y lematización."* | *"No: `prepare_dataset.py` hace curaduría 3A+3B+Ling y deduplicación normalizada por regex; el saneamiento HTML ocurre en tiempo de inferencia online con `strip_html_tags()` (`re` + `html.unescape`), y `train_baseline.py` usa `TfidfVectorizer` directamente."* |
| **"¿Qué hardware usaron y dónde está DistilBERT?"** | *"Corrimos DistilBERT en Colab y sacamos 98.6%."* | *"Todo el pipeline certificado corrió en CPU local (`CUDA=False`): SVM + BiLSTM v2 Optimizado + Híbrido 10f. DistilBERT quedó en ADR-003 como extensión opcional GPU sin métricas simuladas."* |
| **"¿El gateway bloquea correos antes de entrar al servidor?"** | *"Sí, bloquea el puerto SMTP."* | *"No: `email_gateway.py` lee de forma pasiva vía IMAP4_SSL con `BODY.PEEK[]` sin marcar `\Seen`; el bloqueo en producción requeriría integración milter/MTA."* |
| **"¿Cuánto costó el sistema y cuál es su ROI real?"** | *"Costó S/ 36,383 construir el prototipo."* | *"El MVP académico actual tuvo desembolso directo de **`S/ 0.00`** (`280` h valorizadas en `S/ 14,700`). El Presupuesto Base austero de **`S/ 34,650`** en Año 1 (máximo autorizado `S/ 36,383`, `S/ 49,500` en 24m) corresponde al piloto productivo de `12` semanas en NovaFin (`45` usuarios, `480k` correos/año), con ahorro de `S/ 12,000–26,000/año` frente a GPU en nube, recuperación en `5.3 meses` y `ROI Base +72.21%` (Año 1) / `+141.09%` (`S/ 2.41` por sol a 24m; `+30.00%` en Conservador)."* |

---

## 11. CHULETA DE MEMORIA DE ÚLTIMO MINUTO (CHEAT SHEET)

```text
┌────────────────────────────────────────────────────────────────────────┐
│           CHULETA EJECUTIVA SSOT — SENTINELPHISH (NOVAFIN)             │
├────────────────────────────────────────────────────────────────────────┤
│ • Curaduría 3A+3B+Ling: 43,332 crudos → -16,152 spam → -372 dups → 26,808 reales│
│ • Clases Zenodo   : 21,965 ham (81.93%) / 4,843 phish (18.07%) + 400 ES│
│ • Splits (seed=42): 19,083 train / 4,099 val / 4,026 test (100% real, 0 fuga) │
│ • Benchmark ES    : data/eval_es_novafin.csv (60 correos: 30/30)       │
│ • Baseline SVM    : C=1.0, Acc 99.83%, F1 99.71%, FPR 0.06%, 3.98 ms   │
│ • BiLSTM v2 Opt.  : len=256, max_mean, T=0.455, F1 98.95%, 3.94 ms     │
│ • Híbrido 10f(Def): ExtraTrees 10f, AUC 0.9999, F1 99.66%/99.71%(0.42), 35.41ms│
│ • Latencia p50/p95: SVM 3.54/6.26 | BiLSTM 3.77/6.13 | Híb 34.02/47.15 │
│ • Español + Guard : 96.67% Acc, 100.00% Recall (0 FN BEC), 6.67% FPR   │
│ • Costos & Crono PMI: MVP S/ 0.00 (280h=14.7k) | Base Y1 S/ 34.65k | ROI +72.2%/+141.1% (S/ 2.41/sol) | 16s+12s│
│ • MVP & Seguridad : 2 planos, BODY.PEEK[], HTML strip, 75 passed pytest│
└────────────────────────────────────────────────────────────────────────┘
```
