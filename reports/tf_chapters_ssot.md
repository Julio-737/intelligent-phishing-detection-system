# Paquete Copy-Paste Autosuficiente (SSOT) — Trabajo Final SentinelPhish

> **Proyecto**: SentinelPhish · Sistema Inteligente de Detección y Triaje de Phishing para NovaFin Soluciones Financieras S.A.C.  
> **Asignatura**: 38350: Inteligencia Artificial · UTP San Juan de Lurigancho · Ciclo 2026-2  
> **Docente**: Prof. Jimmy Johan Ramos Ruelas  
> **Equipo**: Flavio Gonzalo Oré Chávez (`U22235570`) · Julio Cesar Huaman Franco (`U17214595`) · Javier Enrique Zumaeta Cabello (`U24238256`)  
> **Fecha de consolidación empírica**: 16 de noviembre de 2026  

> **Instrucciones de uso para Julio y Javier**:  
> Copien y peguen literalmente el texto y las tablas de cada bloque en la sección correspondiente de **Google Drive Word** y **Google Slides**, sin modificar cifras decimales ni nombres técnicos. Todas las métricas provienen directamente de los reportes generados en disco (`reports/*.json`, `reports/*.csv`) y de las figuras regeneradas en `figures/*.png` con fecha 16/11/2026.

---

## BLOQUE 1: SSOT-RESUMEN-Y-CAP10

> **Destino en Google Drive Word**:  
> - **Preliminares**: *Resumen Ejecutivo* (Español) y *Abstract* (Inglés).  
> - **Capítulo X (Conclusiones)**: Reemplazo de los marcadores `[PEGAR CIFRA SSOT]` en las 5 conclusiones mapeadas 1:1 a `OE1`–`OE5`.

### 1.1 Resumen Ejecutivo (Español — listo para pegar)

En el presente trabajo final se diseñó, entrenó, evaluó e implementó **SentinelPhish**, un sistema inteligente de detección y triaje probabilístico de correos electrónicos de *phishing* y fraude digital orientado al entorno operativo de **NovaFin Soluciones Financieras S.A.C.** (fintech peruana de microcréditos y *factoring* digital con 45 colaboradores). Frente a la problemática interna simulada de una tasa de fallo del 18.5% ante ingeniería social, la solución integra un flujo *offline* de curaduría, entrenamiento y calibración en CPU con un flujo *online* local de inferencia y explicación heurística.

Para la conformación del corpus se aplicó la estrategia de curaduría **Variante 3A + 3B** sobre cuatro fuentes del repositorio Zenodo (`DOI: 10.5281/zenodo.8339691`), partiendo de **40,473 registros crudos** (`Enron.csv`, `SpamAssasin.csv`, `Nazario.csv` y `Nigerian_Fraud.csv`). Mediante el descarte explícito de **15,694 correos de *spam* comercial** (13,976 de Enron y 1,718 de SpamAssassin) y la limpieza y deduplicación exacta y normalizada previa a la partición, se consolidó un conjunto depurado de **24,407 correos únicos** (**19,564 legítimos** y **4,843 de *phishing*/fraude**, equivalente al **19.84%** de clase positiva). El corpus se dividió de manera estratificada por fuente y etiqueta en **70% entrenamiento (17,083)**, **15% validación (3,659)** y **15% prueba (3,665)**, verificando **0 colisiones normalizadas** entre particiones. Adicionalmente, se construyó el conjunto independiente en español peruano `eval_es_novafin.csv` con **60 correos** (30 legítimos y 30 de *phishing*/BEC distribuidos en 10 escenarios financieros) y cero colisiones con el corpus histórico.

Sobre estas particiones se entrenaron y compararon tres arquitecturas ejecutables localmente en CPU: (1) un modelo **Baseline** basado en TF-IDF (unigramas y bigramas, 10,000 características) y `LinearSVC` con calibración isotónica de 5 pliegues (`C=2.0`), que alcanzó en prueba **99.62% de exactitud**, **99.40% de F1-Macro**, **98.77% de *Recall***, **0.17% de FPR** y **0.9989 de ROC-AUC**; (2) un **Modelo Avanzado** neuronal secuencial **PyTorch BiLSTM Optimizado** con pesos de clase balanceados, `ReduceLROnPlateau` y *Early Stopping* sobre `val.csv` (detención en época 5 restaurando la época 3), que obtuvo **99.10% de exactitud**, **98.59% de F1-Macro**, **97.81% de *Recall***, **0.58% de FPR** y **0.9988 de ROC-AUC**; y (3) un **Modelo Optimizado (Ensamble Híbrido Anti-Sesgo de 8 características)** implementado con `HybridRandomForest`, seleccionado tras una ablación en validación cruzada de 5 pliegues sobre `val.csv` que excluyó 5 señales con sesgo de formato Enron. En el conjunto de prueba (`N = 3,665`), el Ensamble Híbrido logró **99.62% de exactitud**, **99.40% de F1-Macro**, **99.04% de *Recall* en *phishing***, **0.24% de FPR**, **0.9991 de ROC-AUC** y una captura operativa del **99.18%** de los ataques dentro de las bandas de alerta `MEDIO` y `ALTO` (ADR-002).

En la evaluación fuera de distribución sobre español financiero (`eval_es_novafin.csv`), los modelos crudos entrenados en inglés evidenciaron degradación por vocabulario fuera de distribución (*OOV*), alcanzando entre **46.67% y 53.33% de exactitud** y **73.33% a 100.00% de FPR**; al activar la capa de **guardrail contextual** de `triage_engine.py`, el desempeño convergió a **90.00% de exactitud (IC 95%: [81.67%, 96.67%])**, **93.33% de *Recall* (IC 95%: [83.33%, 100.00%])**, **89.99% de F1-Macro** y **13.33% de FPR**, persistiendo como brecha documentada 2 falsos negativos de *Business Email Compromise* (BEC) sutil sin indicadores técnicos clásicos. Asimismo, una auditoría de correos casi duplicados (`near_duplicate_audit.json`, similitud coseno TF-IDF $\ge 0.95$ contra `train.csv`) identificó 359 casos (`9.80%`) y confirmó mediante prueba de sensibilidad (`N = 3,306`) que el Ensamble Híbrido mantiene **99.27% de F1-Macro (-0.13 pp)** y **0.9989 de ROC-AUC** sin depender de plantillas repetidas. Bajo un protocolo uniforme en CPU estrictamente aislado de I/O de red (`batch_size=1`, muestra estratificada `N=200` × `3` repeticiones = `600` mediciones tras `20` de calentamiento, `network_io_ms=0.0`), las latencias medias y p95 fueron **5.17 ms / 8.84 ms** para Baseline, **4.02 ms / 6.00 ms** para BiLSTM Optimizado y **20.23 ms / 23.05 ms** para el Ensamble Híbrido, todas por debajo del umbral operativo de 150 ms. Finalmente, el prototipo funcional en Streamlit integró los tres motores, saneamiento HTML, lectura pasiva IMAP SSL mediante `BODY.PEEK[]` y explicabilidad de indicadores de compromiso (IoCs), superando **57 pruebas automatizadas (`pytest tests/ -v`)** sin fallos.

---

### 1.2 Abstract (Inglés — listo para pegar)

This final project presents the design, training, empirical evaluation, and implementation of **SentinelPhish**, an intelligent phishing detection and probabilistic triage system tailored to the operational context of **NovaFin Soluciones Financieras S.A.C.** (a Peruvian microcredit and digital factoring fintech with 45 employees). Addressing an internal study baseline of an 18.5% failure rate against social engineering, the system combines an offline CPU-based curation, training, and calibration pipeline with an interactive local online triage interface.

Dataset curation followed the **Variant 3A + 3B** strategy across four sources from the Zenodo phishing corpus (`DOI: 10.5281/zenodo.8339691`), starting from **40,473 raw records** (`Enron.csv`, `SpamAssasin.csv`, `Nazario.csv`, and `Nigerian_Fraud.csv`). After discarding **15,694 commercial spam messages** (13,976 from Enron and 1,718 from SpamAssassin) and applying exact plus normalized deduplication prior to splitting, a clean corpus of **24,407 unique emails** was obtained (**19,564 legitimate** and **4,843 phishing/fraud**, **19.84%** positive ratio). Stratified 70/15/15 partitioning by source and label produced **17,083 training**, **3,659 validation**, and **3,665 test** samples with **zero normalized leakage** across splits. In addition, an independent Spanish evaluation benchmark (`eval_es_novafin.csv`) comprising **60 emails** across 10 Peruvian financial scenarios (30 legitimate, 30 phishing/BEC) was constructed with zero overlap against the English corpus.

Three local CPU models were trained and benchmarked: (1) a **Baseline** combining TF-IDF (1–2 n-grams, 10,000 features) and isotonically calibrated `LinearSVC` (`C=2.0`), achieving **99.62% accuracy**, **99.40% Macro-F1**, **98.77% recall**, **0.17% FPR**, and **0.9989 ROC-AUC** on the test set; (2) an **Advanced Model**, an **Optimized PyTorch BiLSTM** trained with balanced class weights, `ReduceLROnPlateau`, and early stopping on `val.csv` (halted at epoch 5, restoring epoch 3), reaching **99.10% accuracy**, **98.59% Macro-F1**, **97.81% recall**, **0.58% FPR**, and **0.9988 ROC-AUC**; and (3) an **Optimized Model (8-feature Anti-Bias Hybrid Ensemble)** based on `HybridRandomForest`, selected through a 5-fold cross-validation ablation study on `val.csv` that removed 5 Enron format-biased features. On the held-out test set (`N = 3,665`), the Hybrid Ensemble achieved **99.62% accuracy**, **99.40% Macro-F1**, **99.04% recall**, **0.24% FPR**, **0.9991 ROC-AUC**, and captured **99.18%** of attacks within the `MEDIUM` and `HIGH` ADR-002 triage bands.

On out-of-distribution Spanish evaluation (`eval_es_novafin.csv`), raw English-trained models exhibited severe out-of-vocabulary false positive inflation (**46.67%–53.33% accuracy**, **73.33%–100.00% FPR**). Enabling the contextual guardrail in `triage_engine.py` raised operational performance across all three engines to **90.00% accuracy (95% CI: [81.67%, 96.67%])**, **93.33% recall (95% CI: [83.33%, 100.00%])**, **89.99% Macro-F1**, and **13.33% FPR**, while leaving 2 subtle Business Email Compromise (BEC) false negatives devoid of technical indicators as an explicitly documented limitation. A TF-IDF near-duplicate audit (`cosine >= 0.95` vs. `train.csv`) flagged 359 test emails (`9.80%`) and proved via sensitivity re-evaluation (`N = 3,306`) that the Hybrid Ensemble retains **99.27% Macro-F1 (-0.13 pp)** and **0.9989 ROC-AUC**. Under a uniform local CPU latency protocol strictly isolated from network I/O (`batch_size=1`, stratified `N=200` × `3` repetitions = `600` measurements after `20` warmup runs, `network_io_ms=0.0`), mean / p95 latencies were **5.17 ms / 8.84 ms** for Baseline SVM, **4.02 ms / 6.00 ms** for Optimized BiLSTM, and **20.23 ms / 23.05 ms** for the Hybrid Ensemble, all well within the 150 ms operational budget. The resulting Streamlit MVP integrates all three engines, HTML sanitization, passive IMAP SSL inspection via `BODY.PEEK[]`, and IoC explainability, passing **57 automated tests (`pytest tests/ -v`)**.

---

### 1.3 Conclusiones para el Capítulo X (Mapeo 1:1 con `OE1`–`OE5` — listo para pegar)

1. **Conclusión 1 (vinculada a `OE1` — Curaduría sin fuga y dominio bilingüe)**: Se consolidó un corpus depurado libre de *spam* comercial bajo la estrategia Variante 3A + 3B a partir de 40,473 correos crudos, descartando 15,694 registros de *spam* (13,976 de Enron y 1,718 de SpamAssassin) y 372 duplicados (14 exactos y 358 normalizados) antes de la partición estratificada, obteniéndose **24,407 correos limpios** (19,564 legítimos y 4,843 de *phishing*/fraude; 19.84% positivos) distribuidos en **17,083** de entrenamiento, **3,659** de validación y **3,665** de prueba con **0 solapamientos normalizados** entre particiones. Asimismo, se construyó el conjunto independiente en español `data/eval_es_novafin.csv` (**60 correos** en 10 escenarios de *factoring* y microcréditos, 0 colisiones), dejando acotado que el corpus de entrenamiento es histórico y en idioma inglés.
2. **Conclusión 2 (vinculada a `OE2` — Modelo Baseline calibrado)**: Se entrenó y calibró en CPU local el modelo base **TF-IDF + LinearSVC con calibración isotónica de 5 pliegues** (`C=2.0`, seleccionado exclusivamente sobre `val.csv`), logrando en `test.csv` (umbral binario `0.50`) una **exactitud de 99.62%**, **F1-Macro de 99.40% (IC 95%: [99.06%, 99.70%])**, **Precision de 99.31%**, **Recall de 98.77%**, **FPR de 0.17%** (5 falsos positivos y 9 falsos negativos) y **ROC-AUC de 0.9989** en un tiempo de entrenamiento de **49.99 segundos**, consolidándose como filtro rápido de primera línea con latencia media de **5.17 ms** (`p50 = 4.37 ms`, `p95 = 8.84 ms`).
3. **Conclusión 3 (vinculada a `OE3` — Modelo Avanzado y Modelo Optimizado Híbrido)**: Se desarrolló el **PyTorch BiLSTM Optimizado** con pesos de clase balanceados, `ReduceLROnPlateau` y *Early Stopping* sobre `val.csv` (detención en la época 5 restaurando la época 3), superando a la variante inicial en validación (`99.01%` vs. `98.46%` F1-Macro, reduciendo falsos positivos de 25 a 12) y alcanzando en `test.csv` **99.10% de exactitud**, **98.59% de F1-Macro**, **97.81% de Recall** y **0.9988 de ROC-AUC**. Posteriormente, mediante ablación en validación cruzada de 5 pliegues sobre `val.csv`, se construyó el **Modelo Optimizado (Ensamble Híbrido Anti-Sesgo de 8 características, `HybridRandomForest`)** eliminando 5 señales de formato sesgadas por Enron; este ensamble alcanzó en `test.csv` **99.62% de exactitud**, **99.40% de F1-Macro (IC 95%: [99.06%, 99.70%])**, **99.04% de Recall (IC 95%: [98.35%, 99.59%])**, **0.24% de FPR** y **0.9991 de ROC-AUC**, reduciendo los falsos negativos a 7 y superando a ambos modelos individuales en equilibrio integral de detección.
4. **Conclusión 4 (vinculada a `OE4` — Evaluación integral, incertidumbre, bandas ADR-002, español NovaFin, latencia CPU y análisis de errores)**: En el esquema operativo de tres bandas (ADR-002: `<0.35 / 0.35–0.75 / >=0.75`) sobre `test.csv`, el Ensamble Híbrido capturó el **99.18%** de los ataques entre las bandas `MEDIO` y `ALTO` (frente a 98.77% del Baseline y 98.08% del BiLSTM), manteniendo una tasa de falsos negativos críticos en `BAJO` de solo **0.82%** (6 correos) y una retención de legítimos de **0.31%** (9 correos), mientras que la evaluación desagregada por fuente confirmó un *Recall* de **98.72%** en `nazario` y **99.19%** en `nigerian_fraud`, y la prueba de sensibilidad excluyendo 359 *near-duplicates* ($\ge 0.95$) mantuvo **99.27% de F1-Macro (-0.13 pp)**. En el benchmark controlado en español (`eval_es_novafin.csv`), el *guardrail* contextual redujo la tasa de falsos positivos desde **73.33%–100.00%** (modelos crudos fuera de distribución) hasta **13.33%**, alcanzando **90.00% de exactitud (IC 95%: [81.67%, 96.67%])**, **93.33% de Recall** y **89.99% de F1-Macro**, aunque se identificaron **4 falsos positivos** en correos legítimos con léxico de urgencia y **2 falsos negativos** en ataques BEC sutiles de cambio de cuenta bancaria sin URLs ni adjuntos. Todas las arquitecturas cumplieron la cota de latencia CPU menor a 150 ms (`batch_size=1`, `N=200×3=600` mediciones, `network_io_ms=0.0`): **5.17 ms** (`p50 = 4.37 ms`, `p95 = 8.84 ms`) en SVM, **4.02 ms** (`p50 = 3.52 ms`, `p95 = 6.00 ms`) en BiLSTM y **20.23 ms** (`p50 = 19.92 ms`, `p95 = 23.05 ms`, `p99 = 27.75 ms`) en el Ensamble Híbrido.
5. **Conclusión 5 (vinculada a `OE5` — Prototipo funcional MVP y marco ético)**: Se implementó y verificó en entorno controlado la aplicación web local **SentinelPhish** (`app/main.py`, `app/triage_engine.py`, `app/email_gateway.py`) con el Ensamble Híbrido como motor predeterminado, selector de los tres modelos, saneamiento HTML contra XSS, lectura pasiva IMAP SSL mediante `BODY.PEEK[]` sin alterar el estado `\Seen`, y trazabilidad de IoCs en tres bandas de riesgo, aprobando **57 de 57 pruebas automatizadas (`pytest tests/ -v`)** en 25.63 segundos. Su uso queda estrictamente acotado como herramienta de apoyo *Human-in-the-Loop* en laboratorio controlado, requiriendo adecuación organizacional y técnica adicional (DPIA, enmascaramiento PII y corpus nativo en español) antes de un eventual despliegue productivo conforme a la Ley N° 29733.

---

## BLOQUE 2: SSOT-CAP3

> **Destino en Google Drive Word**: **Capítulo III (Fundamentos Teóricos de IA)** — Guía de verificación rápida para Julio (`JH-04` / `JH-05`).

### 2.1 Tecnologías de IA Realmente Utilizadas en la Solución

El Capítulo III debe desarrollar **exclusivamente** los fundamentos matemáticos y algorítmicos de las cinco tecnologías implementadas y ejecutadas en el repositorio:

1. **Representación Textual TF-IDF (*Term Frequency–Inverse Document Frequency*) con n-gramas (1, 2)**:
   - Implementado mediante `TfidfVectorizer(ngram_range=(1, 2), max_features=10000, sublinear_tf=True, strip_accents="unicode", stop_words="english")` en `scripts/train_baseline.py`.
   - Pondera la relevancia léxica de unigramas y bigramas aplicando escala sublinear ($1 + \log(\text{tf})$) para atenuar repeticiones artificiales en correos extensos.
2. **Clasificador Lineal de Margen Máximo (`LinearSVC`) con Calibración Isotónica de Probabilidades**:
   - Implementado mediante `LinearSVC(C=2.0, class_weight="balanced", max_iter=3000, random_state=42)` envuelto en `CalibratedClassifierCV(cv=5, method="isotonic")`.
   - Convierte la función de decisión no probabilística del hiperplano separador en probabilidades calibradas $P(y=1 \mid x) \in [0, 1]$ aptas para los umbrales ADR-002.
3. **Red Neuronal Recurrente Bidireccional (`BiLSTM`) en PyTorch**:
   - Implementada en `scripts/train_bilstm.py` (`BiLSTMTextClassifier`): capa `nn.Embedding` con índice de relleno `padding_idx=0`, capa `nn.LSTM` bidireccional, operación de *Max-Pooling* temporal enmascarado sobre tokens válidos (`token_ids != 0`), capa densa `Linear -> ReLU -> Dropout -> Linear`, función de pérdida `CrossEntropyLoss` ponderada por clase, optimizador `AdamW`, planificador `ReduceLROnPlateau`, recorte de gradiente (`clip_grad_norm_=1.0`) y parada temprana (*Early Stopping*) sobre `val_loss`.
4. **Meta-Clasificador Híbrido (Stacking) con `RandomForestClassifier` y Señales Estructurales Limpias**:
   - Implementado en `scripts/train_hybrid.py` (`HybridRandomForest`, `n_estimators=200, max_depth=6, class_weight="balanced", random_state=42`).
   - Combina mediante aprendizaje por ensamble de nivel 2 las probabilidades continuas de los dos modelos base (`prob_svm`, `prob_bilstm`) con **6 indicadores deterministas de compromiso (IoC)** extraídos por `app/triage_engine.py`: conteo de URLs, presencia de IP directa, TLD sospechoso, *typosquatting* respecto a dominios confiables, extensiones adjuntas peligrosas y conteo de léxico de urgencia multilingüe.
5. **Motor Heurístico de Guardrail Contextual, Triaje Multibanda (ADR-002) y Métricas de Evaluación**:
   - Capa determinista post-inferencia (`apply_contextual_guardrail()` y `classify_triage_risk()` en `app/triage_engine.py`) que modula probabilidades crudas ante contexto libre de IoCs o dominios institucionales verificados (`P <= 0.05`) y escala amenazas con IoCs armados (`P >= 0.85`), proyectando la salida a las bandas **BAJO (< 0.35)**, **MEDIO (0.35–0.75)** y **ALTO (>= 0.75)**.
   - Métricas formales: Accuracy, Precision, Recall, F1-Macro, ROC-AUC, Tasa de Falsos Positivos (FPR), matriz de confusión y percentiles de latencia (`p50`, `p95`, `p99`).

### 2.2 Aclaración Crítica para Redacción de Cap. III (Qué NO debe incluirse)

- **NO incluir** explicaciones teóricas de **CNN (Redes Convolucionales para texto)**, **Naive Bayes**, **XGBoost**, ni algoritmos no entrenados en este proyecto.
- **NO incluir** descripciones de **BeautifulSoup**, **NLTK**, *stemming* ni **lematización** como componentes del sistema (el sistema usa expresiones regulares compiladas en Python y `html.unescape()`).
- **DistilBERT / Transformers**: únicamente puede mencionarse de forma comparativa en el **Capítulo II (Estado del Arte)** o como **línea de trabajo futuro con GPU dedicada (Capítulo XI)**; **no** forma parte de los pesos entrenados ni de la arquitectura implementada en `models/` o `app/`.

---

## BLOQUE 3: SSOT-CAP4

> **Destino en Google Drive Word**: **Capítulo IV (Datos, Curaduría y Análisis Exploratorio)** — secciones `4.1` a `4.4` listas para copiar y pegar.

### 4.1 Origen del Corpus y Estrategia de Curaduría (Variante 3A + 3B)

El conjunto de datos principal proviene del corpus público de correos electrónicos compilado y estandarizado por Champa et al. (2024), disponible en Zenodo bajo el identificador `DOI: 10.5281/zenodo.8339691`. Con el objetivo de garantizar que la clase positiva represente exclusivamente amenazas de ingeniería social, *phishing* y fraude financiero —evitando la contaminación conceptual observada en etapas iniciales al mezclar *spam* comercial masivo como si fuera *phishing*—, se implementó la estrategia de curaduría reproducible **Variante 3A + 3B** en `scripts/download_data.py` y `scripts/prepare_dataset.py`:

- **Variante 3A (Purga de *spam* comercial)**: De los archivos `Enron.csv` y `SpamAssasin.csv` se descartaron explícitamente los **15,694 registros etiquetados como *spam* (`label=1`)** (13,976 de Enron y 1,718 de SpamAssassin), conservando únicamente sus **19,882 correos legítimos (`label=0`)**.
- **Variante 3B (Ampliación pura de la clase positiva dentro del mismo DOI Zenodo)**: Para compensar el tamaño acotado de `Nazario.csv` (`1,565` correos de *phishing* clásico) sin reintroducir *spam* comercial, se incorporó el archivo `Nigerian_Fraud.csv` (`3,332` correos de fraude 419 e ingeniería social financiera) perteneciente al mismo repositorio Zenodo (`DOI: 10.5281/zenodo.8339691`).

La Tabla 4.1 detalla la trazabilidad numérica exacta desde los archivos crudos descargados hasta el conjunto depurado final.

**Tabla 4.1. Cascada exacta de curaduría, limpieza y deduplicación pre-split (Variante 3A + 3B)**

| Etapa / Fuente | Registros Crudos | Legítimos (`label=0`) | Phishing / Fraude (`label=1`) | Spam Descartado (`3A`) | Filas Conservadas / Resultantes |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `Nazario.csv` (`nazario`) | 1,565 | 0 | 1,565 | 0 | 1,565 |
| `Nigerian_Fraud.csv` (`nigerian_fraud`) | 3,332 | 0 | 3,332 | 0 | 3,332 |
| `SpamAssasin.csv` (`spamassassin`) | 5,809 | 4,091 | 1,718 *(spam)* | 1,718 | 4,091 |
| `Enron.csv` (`enron`) | 29,767 | 15,791 | 13,976 *(spam)* | 13,976 | 15,791 |
| **Subtotal post-filtro Variante 3A + 3B** | **40,473** | **19,882** | **4,897** | **15,694** | **24,779** |
| Filtro de vacíos o nulos | — | — | — | — | -0 (`24,779`) |
| Filtro de longitud (`< 10` caracteres) | — | — | — | — | -0 (`24,779`) |
| Deduplicación por texto exacto | — | — | — | — | -14 (`24,765`) |
| Deduplicación por texto normalizado (`\s+`, minúsculas) | — | — | — | — | -358 (`24,407`) |
| **Corpus Limpio Final (`phishing_dataset_clean.csv`)** | **40,473** | **19,564 (80.16%)** | **4,843 (19.84%)** | **15,694** | **24,407 (100.00%)** |

En el corpus limpio resultante (`N = 24,407`), la clase legítima se distribuye en **15,474 correos de `enron`** (63.40% del total) y **4,090 de `spamassassin`** (16.76%), mientras que la clase positiva se compone de **3,291 correos de `nigerian_fraud`** (13.48%) y **1,552 de `nazario`** (6.36%).

### 4.2 Partición Estratificada sin Fuga y Benchmark Independiente en Español

Para erradicar cualquier fuga de datos (*data leakage*) derivada de correos idénticos con variaciones de espacios o mayúsculas, la deduplicación normalizada (`re.sub(r'\s+', ' ', text.lower().strip())`) se ejecutó **antes** de dividir el conjunto de datos. Posteriormente, se realizó una partición estratificada **70% / 15% / 15%** agrupada por la tupla `(source, label)` con semilla fija `random_state = 42`. La Tabla 4.2 presenta los conteos verificados de cada partición y de la auditoría de integridad.

**Tabla 4.2. Distribución por partición (Train / Val / Test), fuentes y verificación de cero fuga**

| Partición | Archivo | Total | Ham (`0`) | Phishing / Fraude (`1`) | Ratio Positivo | `enron` (`0`) | `spamassassin` (`0`) | `nigerian_fraud` (`1`) | `nazario` (`1`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Entrenamiento (70%)** | `data/train.csv` | 17,083 | 13,694 | 3,389 | 19.84% | 10,831 | 2,863 | 2,303 | 1,086 |
| **Validación (15%)** | `data/val.csv` | 3,659 | 2,934 | 725 | 19.81% | 2,321 | 613 | 493 | 232 |
| **Prueba (15%)** | `data/test.csv` | 3,665 | 2,936 | 729 | 19.89% | 2,322 | 614 | 495 | 234 |
| **Total Limpio** | `phishing_dataset_clean.csv` | **24,407** | **19,564** | **4,843** | **19.84%** | **15,474** | **4,090** | **3,291** | **1,552** |

La verificación automatizada registrada en `reports/dataset_audit.json` confirmó **0 solapamientos normalizados** entre `train–val`, `train–test` y `val–test`, así como **0 registros de *spam* comercial (`label=1`)** provenientes de Enron o SpamAssassin.

Complementariamente, para controlar **correos casi duplicados (*near-duplicates*)** con variaciones mínimas de plantilla o encabezados que escapan a la deduplicación textual exacta/normalizada, se ejecutó `scripts/audit_near_duplicates.py` (`reports/near_duplicate_audit.json`), computando la similitud coseno TF-IDF (unigramas y bigramas, `max_features=30000`, `sublinear_tf=True`, norma L2) entre cada correo de `data/test.csv` (`3,665`) y todo `data/train.csv` (`17,083`). Se identificaron **359 correos en `test.csv` (`9.80%`)** con similitud coseno máxima $\ge 0.95$ frente a algún correo de entrenamiento (desagregados en **196 / 2,322 [`8.44%`]** en `enron`, **34 / 234 [`14.53%`]** en `nazario`, **115 / 495 [`23.23%`]** en `nigerian_fraud` —plantillas 419 recurrentes— y **14 / 614 [`2.28%`]** en `spamassassin`), reteniendo **3,306 correos estrictamente distintos (`90.20%`)** sobre los cuales se ejecuta la prueba de sensibilidad reportada en la sección 7.1.2.

Adicionalmente, dado que el corpus público Zenodo es histórico y está redactado en inglés, se construyó mediante `scripts/build_eval_es.py` un **benchmark independiente en español peruano** (`data/eval_es_novafin.csv`) contextualizado en las operaciones reales de microcrédito y *factoring* digital de **NovaFin Soluciones Financieras S.A.C.** Este conjunto consta de **60 correos balanceados** (**30 legítimos `label=0`** y **30 amenazas `label=1`**) distribuidos equitativamente en **10 escenarios operativos** (6 correos por escenario):
- *Escenarios legítimos (`label=0`)*: `cavali_liquidacion_legitima` (6), `sunat_comprobante_legitimo` (6), `novafin_portal_interno_legitimo` (6), `mype_cliente_informal_sin_ioc` (6) y `borde_legitimo_palabras_sensibles` (6).
- *Escenarios de amenaza (`label=1`)*: `suplantacion_typosquatting_institucional` (6), `cosecha_credenciales_urgencia_coercitiva` (6), `enlace_tld_riesgo_o_ip_directa` (6), `adjunto_ejecutable_o_comprimido` (6) y `borde_spear_phishing_sutil_bec` (6).

Se verificó programáticamente la existencia de **0 valores nulos**, **0 duplicados internos** y **0 colisiones normalizadas** contra `train.csv`, `val.csv` y `test.csv`.

### 4.3 Calidad, Desbalance de Clases y Sesgo de Formato por Fuente

El análisis de calidad y exploración (EDA) permitió identificar dos características estructurales determinantes para el diseño de los modelos:

1. **Desbalance moderado controlado (19.84% positivo)**: Al purgar los 15,694 registros de *spam* comercial, la proporción natural del corpus quedó en ~4:1 (19,564 ham frente a 4,843 *phishing*/fraude). En lugar de recurrir a sobremuestreo sintético (*oversampling*) o submuestreo destructivo que reduciría la diversidad de correos legítimos, se decidió **preservar la totalidad del *ham* limpio** y mitigar el desbalance mediante ponderación algorítmica (`class_weight='balanced'` en LinearSVC y RandomForest, y `CrossEntropyLoss` ponderada con pesos `[0.623740, 2.520360]` calculados exclusivamente sobre `train.csv` en BiLSTM).
2. **Sesgo de formato de fuente en Enron**: El diagnóstico sobre `val.csv` (`reports/hybrid_training_log.json`) demostró que la fuente `enron` (que aporta el 79.11% de los correos legítimos) proviene pre-convertida a minúsculas en el repositorio Zenodo (`mean_uppercase_ratio = 0.000000`, `mean_html_tag_count = 0.000000`), en contraste con `nazario` (`uppercase_ratio = 0.075709`) y `nigerian_fraud` (`uppercase_ratio = 0.130772`, `mean_char_len_log = 7.8021`). Este hallazgo fundamentó la **ablación anti-sesgo** en `scripts/train_hybrid.py`, excluyendo del meta-clasificador las cinco variables de formato y longitud (`char_len_log`, `word_count_log`, `uppercase_ratio`, `exclamation_count`, `html_tag_count`) para evitar que el modelo aprendiera atajos espurios basados en mayúsculas o extensión del texto.

*(Insertar aquí las figuras EDA regeneradas en `figures/`)*:
- **Figura 4.1**: `figures/class_distribution.png` — Distribución global limpia (Variante 3A+3B, `N = 24,407`), partición estratificada sin fuga (`Train 17,083 / Val 3,659 / Test 3,665`) y desglose real por fuente (`enron`, `spamassassin`, `nigerian_fraud`, `nazario`).
- **Figura 4.2**: `figures/top_ngrams_phishing.png` — Top 15 unigramas y Top 15 bigramas calculados dinámicamente mediante `TfidfVectorizer` sobre los correos `label=1` de `data/train.csv`.

### 4.4 Preprocesamiento Fiel al Código Implementado

El procesamiento textual en SentinelPhish es minimalista, determinista y auditado en código fuente. **No se utilizan librerías externas como BeautifulSoup, NLTK ni procesos de lematización o *stemming***. Cada etapa cumple un rol específico según el módulo:

1. **Consolidación y normalización para deduplicación (`scripts/prepare_dataset.py`)**:
   - Lectura CSV en UTF-8 con respaldo `latin-1` (`_read_csv_with_fallback`).
   - Unificación de asunto y cuerpo cuando existen por separado mediante `subject + " \n\n " + body` (`_build_combined_email_text`).
   - Normalización de espacios y minúsculas exclusivamente para detección de duplicados e integridad entre particiones mediante `re.sub(r"\s+", " ", str(text).lower().strip())`.
2. **Saneamiento HTML y validación en puerta de entrada (`app/email_gateway.py` y `app/triage_engine.py`)**:
   - La función `strip_html_tags()` emplea expresiones regulares compiladas y `html.unescape()` nativo de Python: primero extrae y preserva la URL destino dentro de enlaces `<a href="...">texto</a>` como ` texto url `; luego sustituye etiquetas de salto (`<br>`, `<p>`, `<div>`, `<tr>`) por `\n`; elimina bloques `<style>` y `<script>`; remueve cualquier etiqueta restante (`<[^>]+>`); resuelve entidades HTML y compacta líneas vacías.
   - Antes de la inferencia interactiva, `prepare_email_for_inference()` valida límites (`asunto <= 500` caracteres, `cuerpo <= 50,000` caracteres, `combinado >= 10` caracteres) y sanea HTML si `RAW_HTML_TAG_PATTERN` detecta etiquetas.
3. **Vectorización y tokenización específica por modelo**:
   - **Baseline (`scripts/train_baseline.py`)**: `TfidfVectorizer(ngram_range=(1, 2), max_features=10000, sublinear_tf=True, strip_accents="unicode", stop_words="english")`.
   - **BiLSTM (`scripts/train_bilstm.py`)**: Tokenización mediante expresión regular `re.compile(r"\b\w+\b")` sobre el texto en minúsculas (`raw_text.lower()`), vocabulario construido únicamente sobre `train.csv` con tokens especiales `<pad>=0` y `<unk>=1`, truncado y relleno (*padding*) a la derecha hasta `max_seq_len` (`100` en versión inicial, `180` en versión optimizada).
   - **Extracción de metadatos estructurales limpios (`app/triage_engine.py`)**: La función `extract_clean_structural_vector()` calcula de forma determinista seis señales IoC libres de sesgo de formato: `url_count`, `has_ip_url`, `has_suspicious_tld` (12 TLDs de riesgo), `has_typosquatting` (7 términos críticos fuera de `TRUSTED_DOMAINS`), `has_dangerous_ext` (15 extensiones ejecutables/comprimidas) y `urgency_hit_count` (57 términos coercitivos multilingües ES/EN/PT/FR/DE).

---

## BLOQUE 4: SSOT-CAP6

> **Destino en Google Drive Word**: **Capítulo VI (Desarrollo y Experimentación de Modelos)** — secciones `6.1` a `6.4` listas para copiar y pegar.

### 6.1 Modelo Baseline (`TF-IDF + Calibrated LinearSVC`)

El modelo base se implementó en `scripts/train_baseline.py` como un `Pipeline` de `scikit-learn` compuesto por un vectorizador `TfidfVectorizer` (unigramas y bigramas, `max_features=10000`, `sublinear_tf=True`, `strip_accents="unicode"`, `stop_words="english"`) seguido de un clasificador lineal `LinearSVC(class_weight="balanced", max_iter=3000, random_state=42)` calibrado con `CalibratedClassifierCV(cv=5, method="isotonic")` para producir probabilidades continuas compatibles con las bandas ADR-002.

Para garantizar rigor experimental sin fuga hacia el conjunto de prueba, la selección del hiperparámetro de regularización $C \in \{0.25, 0.5, 1.0, 2.0\}$ se realizó **exclusivamente sobre `data/val.csv`** (`N = 3,659`), maximizando la tupla `(val_f1_macro, val_roc_auc)` en un tiempo total de búsqueda de `230.0724 s` (Tabla 6.1).

**Tabla 6.1. Búsqueda de hiperparámetro `C` del Baseline exclusivamente en `data/val.csv` (`N = 3,659`)**

| Candidato `C` | Val Accuracy | Val F1-Macro | Val ROC-AUC | Val Precision (Phishing) | Val Recall (Phishing) | Val FPR | Tiempo Ajuste (s) | Seleccionado |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `0.25` | 99.62% | 99.40% | 0.999170 | 99.58% | 98.48% | 0.10% | 54.05 | No |
| `0.50` | 99.64% | 99.44% | 0.999181 | 99.58% | 98.62% | 0.10% | 49.50 | No |
| `1.00` | 99.67% | 99.48% | 0.999831 | 99.58% | 98.76% | 0.10% | 52.45 | No |
| **`2.00`** | **99.70%** | **99.53%** | **0.999823** | **99.72%** | **98.76%** | **0.07%** | **55.39** | **Sí** |

Con `C = 2.0`, el ajuste definitivo del modelo sobre `train.csv` (`N = 17,083`) requirió **49.9853 s**, generando el artefacto `models/svm_pipeline.joblib` (**0.7525 MB**) y alcanzando en `val.csv` la matriz de confusión `TN=2932, FP=2, FN=9, TP=716`.

### 6.2 Modelo Avanzado (`PyTorch BiLSTM Optimizado`)

Como modelo neuronal secuencial profundo se diseñó `BiLSTMTextClassifier` en `scripts/train_bilstm.py`, orientado a capturar dependencias contextuales de orden de palabras que los modelos *bag-of-ngrams* ignoran. Su arquitectura consta de:
1. Capa de incrustación (`nn.Embedding`) con `padding_idx=0`.
2. Regularización `nn.Dropout` sobre secuencias de *embeddings*.
3. Capa recurrente bidireccional `nn.LSTM(bidirectional=True, batch_first=True)`.
4. **Max-Pooling temporal enmascarado** sobre posiciones reales (`token_ids != 0`), evitando que el relleno `<pad>` distorsione la representación del correo.
5. Cabeza densa de clasificación: `Linear(2 * hidden_dim, 32) -> ReLU -> Dropout -> Linear(32, 2)`.

Para abordar el desbalance del corpus (19.84% positivo) y prevenir el sobreajuste, la configuración optimizada incorporó: `vocab_size = 20,000`, `max_seq_len = 180`, `embed_dim = 128`, `hidden_dim = 128`, `dropout = 0.35`, `CrossEntropyLoss` ponderada con pesos balanceados calculados exclusivamente sobre `train.csv` (`[0.623740, 2.520360]`), optimizador `AdamW(lr=0.001, weight_decay=1e-4)`, planificador `ReduceLROnPlateau(factor=0.5, patience=1)`, recorte de gradiente (`clip_grad_norm = 1.0`) y **Early Stopping** (`patience = 2`) monitoreando `val_loss` hasta un máximo de 6 épocas.

El entrenamiento completo en CPU tomó **1036.0424 s** (17.27 min), deteniéndose tempranamente en la **época 5** y restaurando los pesos de la **época 3** con `best_val_loss = 0.028578` (Tabla 6.2). El artefacto optimizado quedó serializado en `models/bilstm_classifier.pt` (**11.1820 MB**).

**Tabla 6.2. Historial por época del PyTorch BiLSTM Optimizado sobre `data/val.csv` (`N = 3,659`)**

| Época | Learning Rate | Train Loss | Val Loss | Val Accuracy | Val F1-Macro | Val ROC-AUC | Val Precision (Phishing) | Val Recall (Phishing) | Duración (s) | Checkpoint |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `0.001` | 0.338574 | 0.069037 | 98.06% | 97.00% | 0.997289 | 93.14% | 97.38% | 241.74 | Mejor temporal |
| 2 | `0.001` | 0.077503 | 0.047079 | 98.77% | 98.07% | 0.998867 | 96.32% | 97.52% | 227.90 | Mejor temporal |
| **3** | **`0.001`** | **0.043946** | **0.028578** | **99.37%** | **99.01%** | **0.999630** | **98.35%** | **98.48%** | **225.78** | **Óptimo restaurado** |
| 4 | `0.001` | 0.027069 | 0.033983 | 99.15% | 98.68% | 0.999459 | 96.89% | 98.90% | 225.53 | Sin mejora (1/2) |
| 5 | `0.001` | 0.024867 | 0.030378 | 98.99% | 98.42% | 0.999625 | 96.36% | 98.62% | 115.07 | *Early Stop* (2/2) |

### 6.3 Configuración Experimental Completa

La Tabla 6.3 consolida el entorno físico, las versiones de software y todos los hiperparámetros empleados para garantizar la reproducibilidad integral de los experimentos.

**Tabla 6.3. Ficha experimental y configuración reproducible de hardware, software e hiperparámetros**

| Dimensión Experimental | Especificación Exacta Verificada en Disco |
| :--- | :--- |
| **Sistema Operativo y Hardware** | `Windows-11-10.0.26200-SP0` · CPU local `12` núcleos lógicos (`device=cpu`, `cuda_available=false`, `torch_num_threads=8`) |
| **Semilla Global (`seed`)** | `42` (`random`, `numpy`, `torch.manual_seed`, `StratifiedKFold`, `LinearSVC`, `RandomForestClassifier`) |
| **Versiones de Librerías** | Python `3.12.6` · `torch 2.14.1+cpu` · `scikit-learn 1.9.1` · `joblib 1.6.0` · `pandas 3.0.6` · `numpy 2.5.4` · `matplotlib 3.11.2` · `seaborn 0.13.2` |
| **Particiones del Dataset (3A+3B)** | `train.csv` (`17,083`), `val.csv` (`3,659`), `test.csv` (`3,665`) + benchmark independiente `eval_es_novafin.csv` (`60`) |
| **Baseline (`svm_pipeline.joblib`)** | `TfidfVectorizer(ngram_range=(1,2), max_features=10000, sublinear_tf=True, strip_accents="unicode", stop_words="english")` + `CalibratedClassifierCV(LinearSVC(C=2.0, class_weight="balanced", max_iter=3000), cv=5, method="isotonic")` |
| **BiLSTM Inicial (`bilstm_initial.pt`)** | `embed_dim=64`, `hidden_dim=64`, `max_seq_len=100`, `vocab_size=12000`, `epochs=3`, `batch_size=128`, `lr=0.003` (`AdamW`, `wd=1e-4`), `dropout=0.3`, `CrossEntropyLoss` sin pesos |
| **BiLSTM Optimizado (`bilstm_classifier.pt`)** | `embed_dim=128`, `hidden_dim=128`, `max_seq_len=180`, `vocab_size=20000`, `max_epochs=6` (parada en época 5, mejor época 3), `batch_size=128`, `lr=0.001` (`AdamW`, `wd=1e-4`), `dropout=0.35`, `CrossEntropyLoss(weight=[0.623740, 2.520360])`, `ReduceLROnPlateau(factor=0.5, patience=1)`, `clip_grad_norm=1.0`, `EarlyStopping(patience=2)` |
| **Ensamble Híbrido (`hybrid_ensemble.joblib`)** | Meta-clasificador `RandomForestClassifier(n_estimators=200, max_depth=6, class_weight="balanced", random_state=42, n_jobs=1)` sobre 8 características limpias entrenado en `val.csv` (5-fold `StratifiedKFold`) |

### 6.4 Optimización BiLSTM, Ablación Anti-Sesgo y Ensamble Híbrido

El proceso de optimización comprendió dos frentes complementarios verificados sobre `data/val.csv`:

#### A. Comparativa BiLSTM Inicial vs. BiLSTM Optimizado (`val.csv`)

La incorporación de mayor capacidad de representación (`embed_dim/hidden_dim` de 64 a 128, `max_seq_len` de 100 a 180, `vocab_size` de 12,000 a 20,000), regularización con *dropout* `0.35`, ponderación de clases, recorte de gradiente y *Early Stopping* mejoró sustancialmente el desempeño en `val.csv` (Tabla 6.4): la exactitud subió en **+0.36 puntos porcentuales** (99.02% → 99.37%), el **F1-Macro en +0.55 pp** (98.46% → 99.01%) y la **Precision en *phishing* en +1.73 pp** (96.62% → 98.35%), reduciendo a menos de la mitad los falsos positivos en validación (de **25** a **12**).

**Tabla 6.4. Comparación BiLSTM Inicial vs. BiLSTM Optimizado sobre `data/val.csv` (`N = 3,659`)**

| Variante BiLSTM | Épocas / Parada | Val Loss | Accuracy | Precision (Phishing) | Recall (Phishing) | F1-Macro | ROC-AUC | FPR | Matriz (`TN/FP/FN/TP`) | Tiempo (s) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **BiLSTM Inicial** | 3 / Sin Early Stop | 0.027650 | 99.02% | 96.62% | 98.48% | 98.46% | 0.9995 | 0.85% | `2909 / 25 / 11 / 714` | 159.84 |
| **BiLSTM Optimizado** | 5 (best=3) / Early Stop | 0.028578 | **99.37%** | **98.35%** | **98.48%** | **99.01%** | **0.9996** | **0.41%** | **`2922 / 12 / 11 / 714`** | 1036.04 |
| **Delta (Opt − Ini)** | — | +0.000928 | **+0.36 pp** | **+1.73 pp** | 0.00 pp | **+0.55 pp** | +0.0001 | **-0.44 pp** | `-13 FP` | +876.20 |

#### B. Ablación Anti-Sesgo (Full-13 vs. Clean-8) y Selección del Ensamble Híbrido (`val.csv`)

Con el objetivo de combinar la sensibilidad léxica del Baseline SVM, la lectura secuencial del BiLSTM Optimizado y señales heurísticas estructurales sin contaminar `test.csv`, se evaluaron tres familias de meta-clasificadores (`HybridLogisticStacker`, `HybridHistGB` e `HybridRandomForest`) mediante **validación cruzada estratificada de 5 pliegues sobre `val.csv`**. Adicionalmente, se ejecutó un estudio de ablación comparando un vector de **13 características (`Full-13`)** frente a un vector limpio anti-sesgo de **8 características (`Clean-8`: `prob_svm`, `prob_bilstm`, `url_count`, `has_ip_url`, `has_suspicious_tld`, `has_typosquatting`, `has_dangerous_ext`, `urgency_hit_count`)** que excluye las cinco variables de formato dependientes de la fuente Enron (`char_len_log`, `word_count_log`, `uppercase_ratio`, `exclamation_count`, `html_tag_count`) descritas en la sección 4.3.

**Tabla 6.5. Estudio de ablación y comparación CV 5-fold del Ensamble Híbrido en `data/val.csv` (`N = 3,659`)**

| Conjunto de Features | Meta-Clasificador Candidato | Accuracy (CV) | F1-Macro (CV) | ROC-AUC (CV) | Precision (CV) | Recall (CV) | FPR (CV) | Tiempo CV (s) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Full-13** *(con señales de formato)* | `HybridLogisticStacker` | 99.73% | 99.57% | 0.999953 | 99.05% | 99.59% | 0.24% | 0.0905 |
| **Full-13** *(con señales de formato)* | `HybridHistGB` | 99.81% | 99.70% | 0.999818 | 99.59% | 99.45% | 0.10% | 1.4003 |
| **Full-13** *(con señales de formato)* | `HybridRandomForest` | 99.84% | 99.74% | 0.999875 | 99.59% | 99.59% | 0.10% | 4.7906 |
| **Clean-8** *(Anti-sesgo)* | `HybridLogisticStacker` | 99.70% | 99.53% | 0.998646 | 99.05% | 99.45% | 0.24% | 0.0923 |
| **Clean-8** *(Anti-sesgo)* | `HybridHistGB` | 99.75% | 99.61% | 0.998472 | 99.59% | 99.17% | 0.10% | 1.2768 |
| **Clean-8** *(Seleccionado)* | **`HybridRandomForest`** | **99.75% (`±0.16%`)** | **99.61% (`±0.25%`)** | **0.999345** | **99.31%** | **99.45%** | **0.17%** | **4.9084** |

La diferencia entre `Clean-8` y `Full-13` en `HybridRandomForest` fue mínima (**-0.08 pp en Accuracy**, **-0.13 pp en F1-Macro** y **-0.000530 en ROC-AUC**), demostrando que excluir el sesgo de formato Enron preserva prácticamente intacta la capacidad predictiva mientras protege la generalización ante correos reales con uso normal de mayúsculas o formato HTML. El modelo ganador `HybridRandomForest` (`Clean-8`) se reajustó sobre todo `val.csv` en **1.0904 s** (tiempo total de entrenamiento **7.9950 s**, tras **20.2013 s** de extracción de meta-características), quedando serializado en `models/hybrid_ensemble.joblib` (**0.6041 MB**).

El análisis de explicabilidad por importancia de permutación en `val.csv` (Tabla 6.6) confirma que las dos probabilidades base dominan la decisión del ensamble (`prob_svm`: `0.487433`; `prob_bilstm`: `0.184110`), complementadas por `url_count` (`0.001374`) y `urgency_hit_count` (`0.000129`, con importancia nativa de `0.158503` en los árboles), mientras que las banderas discretas de IoCs extremos (`has_ip_url`, `has_suspicious_tld`, `has_typosquatting`, `has_dangerous_ext`) tienen permutación nula en el corpus histórico de texto plano pero resultan determinantes frente a amenazas dirigidas modernas.

**Tabla 6.6. Importancia XAI de las 8 características del Ensamble Híbrido (`HybridRandomForest`, `val.csv`)**

| Ranking | Característica (`feature`) | Importancia por Permutación (F1-Macro) | Importancia Nativa (Gini RF) | Coeficiente Estandarizado (`LogisticStacker`) |
| :---: | :--- | :---: | :---: | :---: |
| 1 | `prob_svm` | `0.487433 ± 0.007536` | `0.451944` | `+3.077566` |
| 2 | `prob_bilstm` | `0.184110 ± 0.003673` | `0.381990` | `+2.289105` |
| 3 | `url_count` | `0.001374 ± 0.000420` | `0.007259` | `-0.096632` |
| 4 | `urgency_hit_count` | `0.000129 ± 0.000431` | `0.158503` | `-0.102476` |
| 5 | `has_suspicious_tld` | `0.000000 ± 0.000000` | `0.000221` | `-0.013851` |
| 6 | `has_dangerous_ext` | `0.000000 ± 0.000000` | `0.000083` | `-0.055189` |
| 7 | `has_ip_url` | `0.000000 ± 0.000000` | `0.000000` | `0.000000` |
| 8 | `has_typosquatting` | `0.000000 ± 0.000000` | `0.000000` | `0.000000` |

---

## BLOQUE 5: SSOT-CAP7

> **Destino en Google Drive Word**: **Capítulo VII (Resultados, Análisis de Errores y Evaluación Operativa)** — listo para copiar y pegar íntegro.

### 7.1 Tabla Comparativa Oficial de Modelos en `data/test.csv` (`N = 3,665`)

La evaluación final sobre el conjunto reservado `data/test.csv` (**3,665 correos**: **2,936 legítimos** y **729 *phishing*/fraude**) se ejecutó de forma dinámica mediante `scripts/evaluate_models.py`, cargando los pesos reales desde `models/`. Los **umbrales evaluados** están explícitamente documentados en `reports/model_comparison.json` (`evaluated_thresholds`) y en la columna `binary_threshold` de `reports/predictions_test.csv` y `reports/predictions_eval_es.csv`: **umbral binario = `0.50`** para métricas de clasificación discreta y **bandas ADR-002** (`BAJO < 0.35`, `MEDIO [0.35, 0.75)`, `ALTO >= 0.75`) para el triaje operativo. La Tabla 7.1 cumple con el formato comparativo obligatorio exigido por la guía académica (`Baseline | Modelo avanzado | Modelo optimizado`), verificando el cumplimiento de todos los criterios de aceptación cuantitativos (`Recall >= 88%`, `FPR <= 12%`, `F1-Macro >= 85%`, `ROC-AUC >= 0.92`, `Latencia CPU <= 150 ms`).

**Tabla 7.1. Comparación oficial de los tres modelos sobre `data/test.csv` (`N = 3,665`, umbral binario `0.50`)**

| Rol | Modelo | Accuracy | Precision (Phishing) | Recall (Phishing) | F1-Macro | ROC-AUC | FPR | Tiempo Entrenamiento | Latencia CPU (`mean / p50 / p95 / p99`) | Matriz (`TN / FP / FN / TP`) | Veredicto |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Baseline** | TF-IDF + LinearSVC Calibrado | 99.62% (`0.996180`) | **99.31%** (`0.993103`) | 98.77% (`0.987654`) | 99.40% (`0.993994`) | 0.9989 (`0.998932`) | **0.17%** (`0.001703`) | 49.99 s | **5.17 / 4.37 / 8.84 / 10.39 ms** | `2931 / 5 / 9 / 720` | Cumple cota base (filtro rápido) |
| **Modelo avanzado** | PyTorch BiLSTM Optimizado | 99.10% (`0.990996`) | 97.67% (`0.976712`) | 97.81% (`0.978052`) | 98.59% (`0.985880`) | 0.9988 (`0.998831`) | 0.58% (`0.005790`) | 1036.04 s | **4.02 / 3.52 / 6.00 / 17.32 ms** | `2919 / 17 / 16 / 713` | Competitivo en secuencias |
| **Modelo optimizado** | **Ensamble Híbrido Anti-Sesgo (`HybridRandomForest`, 8f)** | **99.62%** (`0.996180`) | 99.04% (`0.990398`) | **99.04%** (`0.990398`) | **99.40%** (`0.994007`) | **0.9991** (`0.999094`) | 0.24% (`0.002384`) | 8.00 s *(meta)* | **20.23 / 19.92 / 23.05 / 27.75 ms** | **`2929 / 7 / 7 / 722`** | **Óptimo integral (F1-Macro y ROC-AUC)** |

*Interpretación comparativa*: En el conjunto de prueba en inglés, tanto el Baseline SVM como el Ensamble Híbrido alcanzan `99.62%` de exactitud y `99.40%` de F1-Macro, pero el **Ensamble Híbrido** obtiene el mayor **Recall (99.04%, solo 7 FN frente a 9 del SVM y 16 del BiLSTM)** y el mayor **ROC-AUC (0.9991)**, consolidándose como el motor predeterminado del sistema al minimizar las amenazas no detectadas sin sacrificar especificidad (`99.76%`).

#### 7.1.1 Incertidumbre Estadística: Intervalos de Confianza Bootstrap 95% (`n_bootstrap = 1,000`)

Para cuantificar la incertidumbre estadística de las métricas evaluadas al umbral binario `0.50`, `scripts/evaluate_models.py` ejecutó **1,000 remuestreos Bootstrap estratificados** (`random_state = 42`, guardados bajo `confidence_intervals_95` en `reports/model_comparison.json` y en `reports/comparison_table.md`).

**Tabla 7.1b. Intervalos de Confianza Bootstrap 95% en `data/test.csv` (`N = 3,665`)**

| Modelo | Accuracy (IC 95%) | F1-Macro (IC 95%) | Recall Phishing (IC 95%) | Precision Phishing (IC 95%) | FPR (IC 95%) | ROC-AUC (IC 95%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline SVM** | 99.62% `[99.40%, 99.81%]` | 99.40% `[99.06%, 99.70%]` | 98.77% `[97.94%, 99.45%]` | 99.31% `[98.63%, 99.86%]` | 0.17% `[0.03%, 0.34%]` | 0.9989 `[0.9973, 1.0000]` |
| **BiLSTM Optimizado** | 99.10% `[98.80%, 99.40%]` | 98.59% `[98.13%, 99.06%]` | 97.81% `[96.71%, 98.77%]` | 97.67% `[96.51%, 98.75%]` | 0.58% `[0.31%, 0.89%]` | 0.9988 `[0.9980, 0.9995]` |
| **Híbrido Anti-Sesgo 8f** | **99.62% `[99.40%, 99.81%]`** | **99.40% `[99.06%, 99.70%]`** | **99.04% `[98.35%, 99.59%]`** | 99.04% `[98.24%, 99.72%]` | 0.24% `[0.07%, 0.44%]` | **0.9991 `[0.9979, 0.9999]`** |

Incluso en los extremos inferiores conservadores de los IC 95% (`Recall >= 98.35%`, `F1-Macro >= 99.06%`, `ROC-AUC >= 0.9979`, `FPR <= 0.44%`), el Ensamble Híbrido supera holgadamente todos los criterios de aceptación de NovaFin.

#### 7.1.2 Prueba de Sensibilidad ante Correos Similares (*Near-Duplicates* TF-IDF $\ge 0.95$)

Para verificar empíricamente que el rendimiento reportado no depende de plantillas casi duplicadas entre `train.csv` y `test.csv`, `scripts/audit_near_duplicates.py` (`reports/near_duplicate_audit.json`) re-evaluó los tres modelos sobre el subconjunto estricto **`N_filtrado = 3,306`** (`2,726` ham / `580` phishing) tras excluir los **359 correos (`9.80%`)** con similitud coseno TF-IDF $\ge 0.95$ respecto a entrenamiento (Tabla 7.1c).

**Tabla 7.1c. Prueba de sensibilidad excluyendo *near-duplicates* ($\cos \ge 0.95$, `N_filtrado = 3,306` vs. `N = 3,665`)**

| Modelo | F1-Macro (`Full → Sin Near-Dup`) | Delta F1-Macro | Recall (`Full → Sin Near-Dup`) | FPR (`Full → Sin Near-Dup`) | ROC-AUC (`Full → Sin Near-Dup`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Baseline SVM** | `99.40% → 99.27%` | `-0.13 pp` | `98.77% → 98.45%` | `0.17% → 0.18%` | `0.9989 → 0.9987` |
| **BiLSTM Optimizado** | `98.59% → 98.33%` | `-0.26 pp` | `97.81% → 97.41%` | `0.58% → 0.62%` | `0.9988 → 0.9985` |
| **Ensamble Híbrido 8f** | **`99.40% → 99.27%`** | **`-0.13 pp`** | **`99.04% → 98.79%`** | **`0.24% → 0.26%`** | **`0.9991 → 0.9989`** |

La variación es mínima (`-0.13 pp` en F1-Macro y `-0.0002` en ROC-AUC para el Ensamble Híbrido), confirmando que la capacidad discriminativa generaliza genuinamente sobre correos inéditos y no depende de memorización de plantillas.

### 7.2 Desempeño Desagregado por Fuente (`data/test.csv`)

Dado que las cuatro fuentes del corpus presentan estilos discursivos distintos, la Tabla 7.2 desagrega el rendimiento real por fuente (`reports/metrics_by_source.json`).

**Tabla 7.2. Métricas reales por fuente en `data/test.csv` (`N = 3,665`)**

| Fuente (`source`) | Clase Real / N | Modelo | Accuracy | Recall Phishing | FPR | Prob. Media | Mediana Prob. | `TN / FP / FN / TP` | Bandas (`BAJO / MEDIO / ALTO`) |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`enron`** | Ham (`0`) / `2,322` | Baseline SVM | **99.78%** | N/A | **0.22%** | 0.003382 | 0.000000 | `2317 / 5 / 0 / 0` | `2315 / 5 / 2` |
| **`enron`** | Ham (`0`) / `2,322` | BiLSTM Optimizado | 99.40% | N/A | 0.60% | 0.007692 | 0.000434 | `2308 / 14 / 0 / 0` | `2306 / 9 / 7` |
| **`enron`** | Ham (`0`) / `2,322` | Ensamble Híbrido 8f | 99.74% | N/A | 0.26% | 0.005838 | 0.000017 | `2316 / 6 / 0 / 0` | `2315 / 3 / 4` |
| **`spamassassin`** | Ham (`0`) / `614` | Baseline SVM | **100.00%** | N/A | **0.00%** | 0.000878 | 0.000000 | `614 / 0 / 0 / 0` | `614 / 0 / 0` |
| **`spamassassin`** | Ham (`0`) / `614` | BiLSTM Optimizado | 99.51% | N/A | 0.49% | 0.006415 | 0.000611 | `611 / 3 / 0 / 0` | `610 / 4 / 0` |
| **`spamassassin`** | Ham (`0`) / `614` | Ensamble Híbrido 8f | 99.84% | N/A | 0.16% | 0.008219 | 0.000473 | `613 / 1 / 0 / 0` | `612 / 2 / 0` |
| **`nazario`** | Phishing (`1`) / `234` | Baseline SVM | 98.29% | 98.29% | N/A | 0.982275 | 1.000000 | `0 / 0 / 4 / 230` | `4 / 1 / 229` |
| **`nazario`** | Phishing (`1`) / `234` | BiLSTM Optimizado | 97.01% | 97.01% | N/A | 0.966355 | 0.999794 | `0 / 0 / 7 / 227` | `6 / 3 / 225` |
| **`nazario`** | Phishing (`1`) / `234` | **Ensamble Híbrido 8f** | **98.72%** | **98.72%** | N/A | 0.982539 | 0.999622 | `0 / 0 / 3 / 231` | **`2 / 3 / 229`** |
| **`nigerian_fraud`** | Fraude 419 (`1`) / `495` | Baseline SVM | 98.99% | 98.99% | N/A | 0.988672 | 1.000000 | `0 / 0 / 5 / 490` | `5 / 2 / 488` |
| **`nigerian_fraud`** | Fraude 419 (`1`) / `495` | BiLSTM Optimizado | 98.18% | 98.18% | N/A | 0.981589 | 0.999737 | `0 / 0 / 9 / 486` | `8 / 2 / 485` |
| **`nigerian_fraud`** | Fraude 419 (`1`) / `495` | **Ensamble Híbrido 8f** | **99.19%** | **99.19%** | N/A | 0.990223 | 0.999622 | `0 / 0 / 4 / 491` | **`4 / 1 / 490`** |

Se observa que el **Ensamble Híbrido** supera a ambos modelos base en **las dos fuentes de amenaza**: reduce los falsos negativos en *phishing* dirigido (`nazario`) de 4 (SVM) y 7 (BiLSTM) a **3** (`98.72%` Recall), y en fraude 419 (`nigerian_fraud`) de 5 (SVM) y 9 (BiLSTM) a **4** (`99.19%` Recall). En `spamassassin` y `enron` mantiene falsos positivos sumamente acotados (1 y 6 correos, respectivamente).

### 7.3 Evaluación Operativa en Tres Bandas ADR-002 (`val.csv` y `test.csv`)

La política de triaje probabilístico **ADR-002** asigna cada correo a **BAJO** ($P < 0.35$, tránsito normal), **MEDIO** ($0.35 \le P < 0.75$, cuarentena preventiva y validación telefónica) o **ALTO** ($P \ge 0.75$, bloqueo y alerta al SOC). La Tabla 7.3 expone la distribución real en `val.csv` y `test.csv` (`reports/triage_bands_report.json`).

**Tabla 7.3. Distribución y KPIs operativos en tres bandas ADR-002 (`val.csv` y `test.csv`)**

| Split | Modelo | Banda `BAJO` (`Ham / Phish`) | Banda `MEDIO` (`Ham / Phish`) | Banda `ALTO` (`Ham / Phish`) | Captura Ataques `ALTO+MEDIO` | FN Críticos en `BAJO` | Legítimos Retenidos `MEDIO+ALTO` | Legítimos Bloqueados en `ALTO` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `val.csv` (`3,659`) | Baseline SVM | `2,937` (`2930 / 7`) | `6` (`3 / 3`) | `716` (`1 / 715`) | 99.03% (`718/725`) | 7 (`0.97%`) | 4 (`0.14%`) | 1 (`0.03%`) |
| `val.csv` (`3,659`) | BiLSTM Optimizado | `2,929` (`2919 / 10`) | `12` (`7 / 5`) | `718` (`8 / 710`) | 98.62% (`715/725`) | 10 (`1.38%`) | 15 (`0.51%`) | 8 (`0.27%`) |
| `val.csv` (`3,659`) | **Ensamble Híbrido 8f** | `2,929` (`2929 / 0`) | `7` (`5 / 2`) | `723` (`0 / 723`) | **100.00%** (`725/725`) | **0 (`0.00%`)** | 5 (`0.17%`) | **0 (`0.00%`)** |
| `test.csv` (`3,665`) | Baseline SVM | `2,938` (`2929 / 9`) | `8` (`5 / 3`) | `719` (`2 / 717`) | 98.77% (`720/729`) | 9 (`1.23%`) | 7 (`0.24%`) | 2 (`0.07%`) |
| `test.csv` (`3,665`) | BiLSTM Optimizado | `2,930` (`2916 / 14`) | `18` (`13 / 5`) | `717` (`7 / 710`) | 98.08% (`715/729`) | 14 (`1.92%`) | 20 (`0.68%`) | 7 (`0.24%`) |
| `test.csv` (`3,665`) | **Ensamble Híbrido 8f** | `2,933` (`2927 / 6`) | `9` (`5 / 4`) | `723` (`4 / 719`) | **99.18%** (`723/729`) | **6 (`0.82%`)** | 9 (`0.31%`) | 4 (`0.14%`) |

En `test.csv`, la zona gris `MEDIO` permitió al Ensamble Híbrido interceptar `4` ataques adicionales que habrían escapado bajo un umbral binario alto (`0.75`), logrando una captura conjunta `ALTO + MEDIO` del **99.18%** (`723` de `729` ataques) y dejando pasar únicamente `6` falsos negativos críticos hacia `BAJO` (`0.82%`).

### 7.4 Benchmark Independiente en Español NovaFin (`data/eval_es_novafin.csv`, `N = 60`)

La Tabla 7.4 contrasta el comportamiento de los tres modelos en estado **crudo** (sin protección idiomática) frente a su desempeño operativo al activar la capa de **guardrail contextual** (`apply_contextual_guardrail()` en `app/triage_engine.py`).

**Tabla 7.4. Desempeño en español financiero peruano (`data/eval_es_novafin.csv`, N = 60: 30 ham / 30 phishing)**

| Modelo | Modalidad | Accuracy | Precision | Recall | F1-Macro | ROC-AUC | FPR | Matriz (`TN / FP / FN / TP`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline SVM** | Crudo *(sin guardrail)* | 53.33% | 52.17% | 80.00% | 49.76% | 0.5283 | 73.33% | `8 / 22 / 6 / 24` |
| **BiLSTM Optimizado** | Crudo *(sin guardrail)* | 50.00% | 50.00% | 100.00% | 33.33% | 0.6722 | 100.00% | `0 / 30 / 0 / 30` |
| **Ensamble Híbrido 8f** | Crudo *(sin guardrail)* | 46.67% | 48.28% | 93.33% | 31.82% | 0.3206 | 100.00% | `0 / 30 / 2 / 28` |
| **Baseline SVM** | **+ Guardrail Contextual** | **90.00%** | **87.50%** | **93.33%** | **89.99%** | 0.8911 | **13.33%** | **`26 / 4 / 2 / 28`** |
| **BiLSTM Optimizado** | **+ Guardrail Contextual** | **90.00%** | **87.50%** | **93.33%** | **89.99%** | **0.9100** | **13.33%** | **`26 / 4 / 2 / 28`** |
| **Ensamble Híbrido 8f** | **+ Guardrail Contextual** | **90.00%** | **87.50%** | **93.33%** | **89.99%** | 0.8622 | **13.33%** | **`26 / 4 / 2 / 28`** |

*Hallazgo crítico de generalización e incertidumbre (IC 95% Bootstrap, `N = 60`)*: Sin el *guardrail*, los modelos entrenados exclusivamente en inglés colapsan en español legítimo debido al fenómeno de vocabulario fuera de distribución (*OOV*), produciendo entre **22 y 30 falsos positivos sobre 30 correos legítimos** (`73.33%–100.00%` FPR). Con el *guardrail* activo (umbral binario `0.50`), los tres motores convergen a **90.00% de exactitud (`IC 95%: [81.67%, 96.67%]`)**, **89.99% de F1-Macro (`IC 95%: [81.62%, 96.67%]`)**, **93.33% de Recall (`IC 95%: [83.33%, 100.00%]`)**, **87.50% de Precision (`IC 95%: [77.78%, 96.67%]`)** y **13.33% de FPR (`IC 95%: [3.33%, 26.67%]`)**, con ROC-AUC de `0.8911 [0.7928, 0.9739]` (SVM), `0.9100 [0.8211, 0.9750]` (BiLSTM) y `0.8622 [0.7500, 0.9561]` (Híbrido). La mayor amplitud de estos intervalos refleja de forma transparente el tamaño muestral acotado (`N = 60`) del benchmark en español.

### 7.5 Protocolo Uniforme de Latencia en CPU (`reports/latency_benchmark.json`)

Las latencias se midieron bajo condiciones idénticas en la misma máquina CPU (`12` núcleos lógicos, `torch_num_threads = 8`, `batch_size = 1`, `20` correos de calentamiento descartados) mediante **`3` repeticiones completas** sobre una muestra fija estratificada reproducible de **`N = 200` correos** de `data/test.csv` (`random_state = 42`, total **`600` mediciones por modelo**), desglosando tiempo de preprocesamiento (`prep_ms`) e inferencia (`infer_ms`).

- **Aislamiento explícito de red (`network_isolation`)**: `network_io_ms = 0.0` — la inferencia local en CPU está estrictamente separada del I/O de red IMAP SSL (`app/email_gateway.py`), que se ejecuta de forma asíncrona e independiente antes de invocar el motor de triaje.
- **Distribución de longitudes de entrada (`input_length_stats`, `N = 200`)**:
  - *Caracteres*: `min = 33`, `media = 1,786.48`, `p50 = 1,156.0`, `p95 = 5,050.35`, `p99 = 9,525.45`, `max = 18,042`.
  - *Palabras*: `min = 6`, `media = 318.22`, `p50 = 204.5`, `p95 = 914.5`, `p99 = 1,423.16`, `max = 2,816`.

**Tabla 7.5. Benchmark uniforme de latencia en CPU (`batch_size = 1`, `N = 200 × 3 = 600` mediciones, `warmup = 20`, `network_io_ms = 0.0`)**

| Modelo | `prep_ms` (`mean / p50 / p95`) | `infer_ms` (`mean / p50 / p95`) | Total `mean ± std` (ms) | Total `p50` (ms) | Total `p95` (ms) | Total `p99` (ms) | Consistencia `p50` por Repetición (ms) | Cumple SLA (`<= 150 ms`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline (LinearSVC Calibrado)** | 1.02 / 0.87 / 1.96 | 4.16 / 3.45 / 7.16 | **5.17 ± 2.04** | **4.37** (`4.3652`) | **8.84** (`8.8442`) | **10.39** (`10.3857`) | `[4.81, 4.10, 4.25]` | Sí |
| **BiLSTM Optimizado (PyTorch CPU)** | 0.19 / 0.16 / 0.39 | 3.83 / 3.33 / 5.73 | **4.02 ± 2.81** | **3.52** (`3.5215`) | **6.00** (`5.9966`) | **17.32** (`17.3195`) | `[3.69, 3.43, 3.46]` | Sí |
| **Ensamble Híbrido 8f (`HybridRandomForest`)** | 1.77 / 1.49 / 3.40 | 18.46 / 18.27 / 20.16 | **20.23 ± 1.80** | **19.92** (`19.9200`) | **23.05** (`23.0528`) | **27.75** (`27.7494`) | `[20.06, 19.85, 19.79]` | Sí |

Desglose interno del tiempo medio total del **Ensamble Híbrido (`20.23 ms`)**: inferencia completa SVM (`4.37 ms` medio / `4.28 ms` p50), inferencia completa BiLSTM (`3.82 ms` medio / `3.65 ms` p50), extracción de 6 señales estructurales (`0.56 ms` medio / `0.40 ms` p50) e inferencia del meta-clasificador `RandomForestClassifier` de 200 árboles (`11.48 ms` medio / `11.46 ms` p50). La estabilidad entre las 3 repeticiones es alta (`p50` de `20.06`, `19.85` y `19.79 ms`) e incluso en el percentil 99 (`27.75 ms`), el sistema opera muy por debajo de la cota operativa de `150 ms` por correo.

### 7.6 Análisis de Errores Explícito (Falsos Positivos y Falsos Negativos Reales)

La auditoría cuantitativa y cualitativa de errores (`reports/error_analysis.json` y `reports/error_analysis.md`) documenta todos los fallos residuales en `test.csv` y `eval_es_novafin.csv`.

#### A. Conteos y complementariedad en `data/test.csv` (`N = 3,665`)

**Tabla 7.6. Conteo exacto de errores en `data/test.csv` por modelo y fuente**

| Modelo | FP Totales | FN Totales | Errores Totales | FP `enron` | FP `spamassassin` | FN `nazario` | FN `nigerian_fraud` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline (TF-IDF + LinearSVC)** | 5 | 9 | 14 | 5 | 0 | 4 | 5 |
| **Modelo Avanzado (BiLSTM Optimizado)** | 17 | 16 | 33 | 14 | 3 | 7 | 9 |
| **Modelo Optimizado (Ensamble Híbrido 8f)** | **7** | **7** | **14** | 6 | 1 | **3** | **4** |

En el análisis de complementariedad, el Ensamble Híbrido **corrigió 2 errores del Baseline SVM** y **22 errores del BiLSTM Optimizado**, introduciendo 2 errores nuevos respecto al SVM y compartiendo **9 errores difíciles** comunes a los tres modelos.

#### B. Ejemplos Reales Anonimizados en `data/test.csv` (Ensamble Híbrido)

- **Falsos Positivos (Ham marcado como Phishing)**:
  - `TEST-2411` (`enron`, real=`0`, pred=`1`, `P=0.9997`, banda `ALTO`): *"your confirmation is needed please reply to this email message to confirm your subscription to enl - dailyupdate - txt . your email address has been entered for a subscription t..."* — Correo legítimo de confirmación de lista corporativa con patrón léxico idéntico a campañas de *phishing* ("confirmation is needed", "reply to this email").
  - `TEST-3291` (`enron`, real=`0`, pred=`1`, `P=0.9895`, banda `ALTO`): *"investment to all whom it may concern : i keep receiving such unsolicited messages ( please , see below ) that represent an obvious scam . is there any way to block out the mess..."* — Reenvío corporativo interno que discute o cita un *scam* en su cuerpo, arrastrando vocabulario de fraude hacia la clase positiva.
  - `TEST-0566` (`enron`, real=`0`, pred=`1`, `P=0.8774`, banda `ALTO`): *"request for payroll reclassification the following payroll reclassification request has been submitted for your approval . click on this link to view document - - >"* — Notificación interna de nómina con llamado directo a enlace ("click on this link to view document").
- **Falsos Negativos (Phishing / Fraude no detectado)**:
  - `TEST-0555` (`nigerian_fraud`, real=`1`, pred=`0`, `P=0.0001`, banda `BAJO`): *"Re: Monkey costumes No luck this weekend with light colored or brown sweats. We looked in the mall, target and kohl's and only some dark colored sweats. There are lots of clothe..."* — Ruido de etiqueta o correo señuelo cotidiano sin indicadores de fraude en su texto.
  - `TEST-1345` (`nigerian_fraud`, real=`1`, pred=`0`, `P=0.0170`, banda `BAJO`): *"From the smile and comfort of your home. A wide selection of drugs for your choice on our site. Over 600 medications currently in stock at great pricing in our internet drugstor..."* — Anuncio farmacéutico redactado sin urgencia coercitiva ni URL explícita en el fragmento analizado.
  - `TEST-2093` (`nazario`, real=`1`, pred=`0`, `P=0.0438`, banda `BAJO`): *"SHIPPING DOCUMENT Good morning Please find attached the commercial invoice. packing list and Bill of lading. Thanks Grace Hunn Redirecting..."* — Ataque breve tipo BEC/malware basado en adjunto comercial ("commercial invoice") sin URL ni léxico de alerta.
  - `TEST-2495` (`nazario`, real=`1`, pred=`0`, `P=0.3254`, banda `BAJO`): *"Adobe Acrobat Reader Security update Adobe Reader DC User, Your adobe security update for all DC user's has been delivered. To be upto date with our latest security features, yo..."* — Suplantación de actualización corporativa redactada en tono neutro de soporte técnico.

#### C. Ejemplos Reales Anonimizados y Desglose por Escenario en `data/eval_es_novafin.csv`

- **Falsos Positivos Crudos (sin guardrail, resueltos cuando no hay IoCs o el dominio es confiable)**:
  - `NVF-ES-024` (`mype_cliente_informal_sin_ioc`, real=`0`, pred=`1` crudo, `P=0.9955` crudo): *"Agradecimiento por desembolso recibido hoy Buenas tardes estimado asesor, Solo para confirmar que ya visualizamos el abono de la operación de descuento en nuestra cuenta empresa..."* -> **Corregido a `BAJO` (`P=0.05`)** por `apply_contextual_guardrail()` al presentar 0 URLs sospechosas, 0 términos de urgencia y 0 extensiones peligrosas.
  - `NVF-ES-022` (`mype_cliente_informal_sin_ioc`, real=`0`, pred=`1` crudo, `P=0.9949` crudo): *"Confirmación de cita para evaluación en planta - Arequipa Buenas noches, Confirmo que el ingeniero de planta estará disponible el jueves a las 09:30 horas en el Parque Industria..."* -> **Corregido a `BAJO`** por ausencia total de IoCs.
  - `NVF-ES-005` (`cavali_liquidacion_legitima`, real=`0`, pred=`1` crudo en SVM, `P=0.9873` crudo): *"Programación de Mantenimiento Dominical Portal FACTRACK Estimado participante NovaFin, El domingo de 02:00 a 04:00 horas se realizará una ventana de mantenimiento preventivo en..."* -> **Corregido a `BAJO`** por contener únicamente enlace confiable `cavali.com.pe` (`has_trusted_workflow`).
- **Falsos Negativos Crudos rescatados por Guardrail y Brechas Abiertas con Guardrail**:
  - *Rescatados por Guardrail*: `NVF-ES-041` (`enlace_tld_riesgo_o_ip_directa`, real=`1`, `P_raw=0.3577` Híbrido / `0.0234` SVM): *"Acceso al visor directo de expedientes crediticios SBS Por disposición normativa, debe validar su reporte de central de riesgos ingresando directamente a [URL:45.134.26.19] ante..."* — Escalado automáticamente a banda **ALTO (`>= 0.85`)** por detección de IP directa en la URL. De igual forma, `NVF-ES-044` (`adjunto_ejecutable_o_comprimido`, real=`1`, `P_raw=0.4808` Híbrido / `0.0483` SVM) con `Comprobantes_Factoring_Oct2026.zip` fue escalado a **ALTO** por extensión comprimida riesgosa.
  - *Errores residuales con Guardrail activo (`4 FP + 2 FN`)*:
    - **4 Falsos Positivos residuales**: `3` en `borde_legitimo_palabras_sensibles` (correos internos legítimos que contienen palabras como *"urgente"*, *"suspensión"* o *"clave"* sin dominio verificado en su texto) y `1` en `mype_cliente_informal_sin_ioc`.
    - **2 Falsos Negativos residuales (brecha abierta)**: ambos pertenecen al escenario `borde_spear_phishing_sutil_bec` (ataques *Business Email Compromise* en español que solicitan cordialmente el cambio de cuenta bancaria/CCI para un pago de *factoring* sin incluir URLs, adjuntos ejecutables ni vocabulario coercitivo).

#### D. Síntesis de Causas Raíz y Mitigaciones

1. **Sesgo de formato Enron**: Resuelto mediante ablación anti-sesgo en `train_hybrid.py` (exclusión de 5 variables de longitud y mayúsculas).
2. **Falsos positivos en español legítimo fuera de distribución (OOV)**: Mitigado en producción local mediante `apply_contextual_guardrail()` (`P <= 0.05` cuando `has_zero_iocs` o `has_trusted_workflow`).
3. **Falsos negativos en BEC sutil en español sin IoCs**: Documentado como brecha abierta; requiere recolección futura de corpus financiero en español y clasificadores de intención de cambio de cuenta/CCI (Capítulo XI).
4. **Falsos negativos en correos largos o con adjunto sin enlace**: Parcialmente mitigado por la combinación no lineal SVM + BiLSTM + 6 señales IoC del Ensamble Híbrido (`7` FN totales en `test.csv`).

### 7.7 Mapa Oficial de Figuras PNG Regeneradas (`figures/`, fecha 16/11/2026)

**Tabla 7.7. Inventario exacto de figuras definitivas para insertar en Word y Slides**

| Archivo PNG Definitivo (`figures/`) | Capítulo / Uso Sugerido | Descripción Empírica |
| :--- | :--- | :--- |
| `figures/class_distribution.png` | Cap. IV (`4.3`) y Slide 4 | Distribución global limpia (`24,407`), splits sin fuga (`17,083 / 3,659 / 3,665`) y desglose por 4 fuentes |
| `figures/top_ngrams_phishing.png` | Cap. IV (`4.3`) | Top 15 unigramas y bigramas TF-IDF de la clase positiva en `data/train.csv` |
| `figures/confusion_matrix_svm.png` | Cap. VII (`7.1`) | Matriz de confusión en `test.csv` del Baseline (`TN=2931, FP=5, FN=9, TP=720`) |
| `figures/roc_curve_svm.png` | Cap. VII (`7.1`) *(opcional)* | Curva ROC individual del Baseline SVM (`AUC = 0.9989`) |
| `figures/confusion_matrix_bilstm.png` | Cap. VII (`7.1`) | Matriz de confusión en `test.csv` del BiLSTM Optimizado (`TN=2919, FP=17, FN=16, TP=713`) |
| `figures/confusion_matrix_hybrid.png` | Cap. VII (`7.1`) y Slide 7 | Matriz de confusión en `test.csv` del Ensamble Híbrido 8f (`TN=2929, FP=7, FN=7, TP=722`) |
| `figures/roc_curve_comparison.png` | Cap. VII (`7.1`) y Slide 7 | Curvas ROC comparadas de los 3 modelos reales en `test.csv` |
| `figures/comparison_metrics.png` | Cap. VII (`7.1`) y Slide 7 | Barras comparativas de Accuracy, Precision, Recall, F1-Macro y ROC-AUC en `test.csv` |

*(Nota: Las 3 figuras obsoletas de octubre `confusion_matrix_distilbert.png`, `roc_curves.png` y `model_comparison_barchart.png` fueron archivadas en `docs/archive-oct2026/`, por lo que `figures/` contiene únicamente las 8 figuras vigentes más `figures/mvp/`.)*

---

## BLOQUE 6: SSOT-CAP8-Y-APENDICE

> **Destino en Google Drive Word**: **Capítulo VIII (Aplicación Funcional — MVP)** y **Apéndice A (Reproducibilidad y Manifiesto de Artefactos)** — listo para copiar y pegar.

### 8.1 Arquitectura y Operación del Prototipo Funcional MVP (`app/`)

El prototipo funcional **SentinelPhish** se construyó en **Streamlit** (`app/main.py`) sobre una arquitectura modular desacoplada de la capa de entrenamiento, ejecutándose íntegramente en CPU local sin dependencias de APIs externas ni envío de correos corporativos a terceros.

1. **Motor de Inferencia Multi-Modelo (`app/main.py` y `app/triage_engine.py`)**:
   - Carga en caché (`@st.cache_resource`) los tres modelos serializados desde disco (`models/hybrid_ensemble.joblib`, `models/svm_pipeline.joblib` y `models/bilstm_classifier.pt`) y lee dinámicamente la telemetría real desde `reports/*.json` (`@st.cache_data`).
   - Establece el **Ensamble Híbrido Anti-Sesgo 8f** como motor predeterminado, permitiendo conmutar en tiempo real entre **Ensamble Híbrido 8f**, **Baseline (LinearSVC Calibrado)** y **PyTorch BiLSTM Optimizado**.
   - Expone el panel de explicabilidad **XAI** con las señales detectadas (URLs clasificadas en *Dominio Verificado*, *Alerta de URL* o *Enlace Web Estándar*, términos de urgencia multilingüe y extensiones peligrosas), además de un inspector técnico con la probabilidad cruda de cada componente y el vector estructural de 6 señales limpias.
2. **Validación de Entradas, Saneamiento HTML y Guardrail Contextual (`app/triage_engine.py`)**:
   - `prepare_email_for_inference()` aplica validación *fail-fast* de fronteras (`asunto <= 500` caracteres, `cuerpo <= 50,000` caracteres, longitud combinada `>= 10` caracteres tras limpieza) y sanea HTML crudo con `strip_html_tags()` (remoción de `<script>`, `<style>` y etiquetas HTML preservando enlaces `<a href>`).
   - `apply_contextual_guardrail()` modula la probabilidad cruda antes del triaje ADR-002 (`<0.35` Bajo, `0.35–0.75` Medio, `>=0.75` Alto): limita `P <= 0.05` cuando existen cero IoCs o exclusivamente dominios institucionales verificados (`TRUSTED_DOMAINS`, incluyendo `cavali.com.pe`, `sunat.gob.pe`, `novafin.com.pe`, banca peruana y `gob.pe`), y escala a `>= 0.85` (ALTO) ante extensiones peligrosas, IPs directas o coerción combinada.
3. **Gateway de Correo IMAP SSL Pasivo (`app/email_gateway.py`)**:
   - Implementa una **consulta *pull* pasiva** sobre el puerto `993` mediante `imaplib.IMAP4_SSL` con contexto TLS por defecto (`ssl.create_default_context()`) y *timeout* configurable (`15.0 s`). No actúa como pasarela SMTP pre-entrega ni intercepta tráfico en tránsito; inspecciona los últimos mensajes de `INBOX` bajo política estricta de solo lectura (`client.select("INBOX", readonly=True)` y comando **`BODY.PEEK[]`** cuando `mark_read=False`) para no alterar la bandera `\Seen` del usuario.
   - Decodifica cabeceras RFC 2047 y partes MIME (`text/plain`, `text/html`, listado de nombres de adjuntos sin descargar ni ejecutar binarios). Las credenciales se mantienen exclusivamente en memoria de sesión (`st.session_state` / `type="password"`) con aislamiento total de secretos (cero almacenamiento en disco ni volcado en logs).

### 8.2 Verificación Empírica Automatizada (`pytest tests/ -v`)

La integridad funcional, validación de entradas, saneamiento HTML, lectura pasiva `BODY.PEEK[]`, explicabilidad multilingüe (ES, EN, PT, FR, DE), activación del *guardrail* contextual y arranque *headless* de la interfaz Streamlit fueron verificados mediante la suite automatizada en `.venv\Scripts\python.exe -m pytest tests/ -v`:

- **Resultado observado**: **`57 passed in 25.63s`** (0 fallos, 0 pruebas omitidas), distribuidas en:
  - `tests/test_email_gateway_and_multilingual.py`: validación de argumentos IMAP, parseo RFC 822, dominios confiables/léxico y triaje multilingüe en los 3 motores (ES, EN, PT, FR, DE).
  - `tests/test_guardrails_rdd.py`: verificación de correos legítimos en español sin IoCs (`BAJO`), enlaces institucionales verificados (`BAJO`), ataques con IP directa/extensión peligrosa (`ALTO`), los 3 casos predefinidos de NovaFin en los 3 motores y rechazo *fail-fast* de entradas fuera de `[0, 1]` o umbrales inválidos.
  - `tests/test_mvp_and_models_smoke.py`: inferencia conjunta real de los 3 modelos, uso estricto de `BODY.PEEK[]` en modo pasivo y `(RFC822)` solo cuando `mark_read=True`, validación de límites/saneamiento HTML, coherencia exacta de la telemetría del *sidebar* contra `reports/*.json` y prueba *smoke* `AppTest` de Streamlit.

*(Insertar aquí las capturas verificadas de la interfaz en `http://localhost:8501`: Caso 1 Factura Legítima en Riesgo Bajo con Guardrail Activo, Caso 3 Spear Phishing Crítico en Riesgo Alto con IoCs XAI, y pestaña Bandeja en Vivo IMAP SSL).*

---

### Apéndice A: Protocolo de Reproducibilidad y Manifiesto de Artefactos

#### A.1 Entorno de Ejecución y Semilla

- **Sistema operativo**: `Windows-11-10.0.26200-SP0`
- **Hardware**: CPU `12` núcleos lógicos (`torch_num_threads = 8`, sin GPU CUDA)
- **Intérprete y dependencias reales ejecutadas**: Python `3.12.6` (`.venv\Scripts\python.exe`), `scikit-learn 1.9.1`, `torch 2.14.1+cpu`, `joblib 1.6.0`, `pandas 3.0.6`, `numpy 2.5.4`, `matplotlib 3.11.2`, `seaborn 0.13.2`, `streamlit>=1.28.0`, `pytest 9.2.0`. *(Nota: aunque `requirements.txt` conserva referencias declarativas heredadas a `beautifulsoup4`, `nltk` y `transformers`, estos paquetes no se utilizan en ningún script ni módulo de `app/`).*
- **Semilla aleatoria determinista**: `42` en todas las etapas de muestreo, partición estratificada y entrenamiento.

#### A.2 Secuencia Exacta de Comandos CLI para Reproducción Completa

Ejecutar desde la raíz del proyecto (`coursework/2026-2-final-term/ia/`):

```powershell
# 1. Descarga de los 4 archivos Zenodo (DOI: 10.5281/zenodo.8339691)
.\.venv\Scripts\python.exe scripts\download_data.py

# 2. Curaduría Variante 3A+3B, deduplicación pre-split y partición 70/15/15
.\.venv\Scripts\python.exe scripts\prepare_dataset.py

# 3. Generación del benchmark independiente en español NovaFin (60 correos)
.\.venv\Scripts\python.exe scripts\build_eval_es.py

# 4. Generación dinámica de figuras EDA (300 DPI)
.\.venv\Scripts\python.exe scripts\generate_eda_figures.py

# 5. Entrenamiento del Baseline (búsqueda C en val.csv + calibración isotónica)
.\.venv\Scripts\python.exe scripts\train_baseline.py

# 6. Entrenamiento del Modelo Avanzado (BiLSTM Inicial vs. Optimizado con Early Stopping)
.\.venv\Scripts\python.exe scripts\train_bilstm.py

# 7. Ablación anti-sesgo y entrenamiento del Ensamble Híbrido 8f sobre val.csv
.\.venv\Scripts\python.exe scripts\train_hybrid.py

# 8. Protocolo uniforme de latencia CPU (batch=1, warmup=20, N=200x3=600, red aislada)
.\.venv\Scripts\python.exe scripts\benchmark_latency.py

# 9. Evaluación integral de los 3 modelos, IC 95% Bootstrap, bandas ADR-002, fuentes, español y análisis de errores
.\.venv\Scripts\python.exe scripts\evaluate_models.py

# 10. Auditoría de correos similares (near-duplicates TF-IDF >= 0.95) y prueba de sensibilidad
.\.venv\Scripts\python.exe scripts\audit_near_duplicates.py

# 11. Verificación automatizada del MVP y guardrails (57 tests)
.\.venv\Scripts\python.exe -m pytest tests/ -v

# 12. Despliegue local de la aplicación web Streamlit
.\.venv\Scripts\streamlit.exe run app\main.py
```

#### A.3 Manifiesto de Artefactos Generados en Disco

| Categoría | Ruta Relativa | Tamaño / Contenido Verificado |
| :--- | :--- | :--- |
| **Datos curados** | `data/phishing_dataset_clean.csv` | `24,407` correos limpios (Variante 3A+3B) |
| **Splits estratificados** | `data/train.csv`, `data/val.csv`, `data/test.csv` | `17,083` / `3,659` / `3,665` correos (0 fuga normalizada) |
| **Benchmark ES** | `data/eval_es_novafin.csv` | `60` correos en español financiero (10 escenarios, 0 colisiones) |
| **Modelos serializados** | `models/svm_pipeline.joblib` (`0.7525 MB`), `models/bilstm_initial.pt` (`3.4258 MB`), `models/bilstm_classifier.pt` (`11.1820 MB`), `models/hybrid_ensemble.joblib` (`0.6041 MB`) | Pesos entrenados reproducibles en CPU |
| **Reportes de auditoría** | `reports/dataset_audit.json`, `reports/baseline_metrics.json`, `reports/bilstm_training_log.json`, `reports/hybrid_training_log.json` | Trazabilidad completa de curaduría, entrenamiento y ablación |
| **Reportes de evaluación** | `reports/model_comparison.json`, `reports/comparison_table.md`, `reports/metrics_by_source.json`, `reports/triage_bands_report.json`, `reports/latency_benchmark.json`, `reports/near_duplicate_audit.json`, `reports/error_analysis.json`, `reports/error_analysis.md`, `reports/predictions_test.csv`, `reports/predictions_eval_es.csv` | Métricas con IC 95% Bootstrap, umbrales explícitos, near-duplicates, bandas ADR-002, español, latencia CPU (3 reps) y FP/FN reales |
| **Figuras 300 DPI** | `figures/class_distribution.png`, `figures/top_ngrams_phishing.png`, `figures/confusion_matrix_svm.png`, `figures/roc_curve_svm.png`, `figures/confusion_matrix_bilstm.png`, `figures/confusion_matrix_hybrid.png`, `figures/roc_curve_comparison.png`, `figures/comparison_metrics.png` | Gráficos generados dinámicamente el 16/11/2026 |

---

## BLOQUE 7: SSOT-SLIDES

> **Destino en Google Slides (`Slide 4` a `Slide 10`)**: Tablas compactas, viñetas ejecutivas y referencia exacta del archivo PNG a pegar en cada lámina (para Javier en `JZ-06`).

### Slide 4 — Curaduría de Datos sin Fuga (Variante 3A + 3B)
- **Insertar figura**: `figures/class_distribution.png`
- **Viñetas ejecutivas**:
  - **Origen**: 4 fuentes Zenodo (`DOI: 10.5281/zenodo.8339691`) = **40,473 correos crudos**.
  - **Variante 3A**: Purga de **15,694 correos de *spam* comercial** (13,976 Enron + 1,718 SpamAssassin).
  - **Variante 3B**: Ampliación con `Nigerian_Fraud.csv` (`3,332` fraude 419) junto a `Nazario.csv` (`1,565` *phishing*).
  - **Limpieza pre-split**: `-14` duplicados exactos y `-358` normalizados → **24,407 limpios** (`19,564` ham / `4,843` positivos, **19.84%**).
  - **Splits 70/15/15** (`seed=42`): Train `17,083` · Val `3,659` · Test `3,665` (**0 colisiones normalizadas**).
  - **Benchmark independiente ES**: `eval_es_novafin.csv` (**60 correos**, 10 escenarios NovaFin, 0 colisiones).

### Slide 5 — Arquitectura Offline vs. Online + Triaje ADR-002
- **Diagrama / Viñetas clave** *(confirmación alineada con `JZ-02`)*:
  - **Flujo Offline**: Zenodo 3A+3B → deduplicación pre-split → Baseline SVM (`val.csv`) + BiLSTM Optimizado (`Early Stopping` en `val.csv`) + Ablación `Clean-8` → Ensamble Híbrido `HybridRandomForest`.
  - **Flujo Online (CPU local)**: Entrada manual o **IMAP SSL pasivo (`BODY.PEEK[]`, puerto 993)** → validación y saneamiento HTML (`strip_html_tags`) → inferencia **Ensamble Híbrido 8f** → **Guardrail Contextual** (`P <= 0.05` sin IoCs / dominios confiables; `P >= 0.85` con IoCs armados) → Triaje ADR-002 (**BAJO `<0.35`**, **MEDIO `0.35–0.75`**, **ALTO `>=0.75`**).

### Slide 6 — Modelos Entrenados y Optimización (`val.csv`)
- **Tabla compacta de configuración y optimización**:

| Modelo | Rol | Arquitectura / Hiperparámetros Clave | Selección / Optimización (`val.csv`) |
| :--- | :--- | :--- | :--- |
| **Baseline** | Filtro rápido | `TF-IDF (1–2, 10k)` + `LinearSVC (C=2.0, balanced)` + Calibración Isotónica (5-fold) | Búsqueda `C` en `val.csv` (`49.99 s` ajuste; `0.75 MB`) |
| **Modelo Avanzado** | Secuencial profundo | `BiLSTM (embed=128, hidden=128, len=180, vocab=20k, dropout=0.35)` + `CrossEntropy` ponderada | `Early Stopping` época 5 (restaura 3): F1-Macro `99.01%` vs `98.46%` inicial (`-13 FP`) |
| **Modelo Optimizado** | **Motor Principal** | `HybridRandomForest (200 árboles, depth=6, balanced)` sobre **8 features limpias** (`prob_svm`, `prob_bilstm`, `6 IoCs`) | Ablación anti-sesgo en `val.csv` (excluye 5 señales Enron): CV F1-Macro **`99.61%`** |

### Slide 7 — Resultados Comparativos, Incertidumbre, Español NovaFin, Latencia y Errores
- **Insertar figuras**: `figures/comparison_metrics.png`, `figures/roc_curve_comparison.png` y `figures/confusion_matrix_hybrid.png` *(si se divide en Slide 7A y 7B, colocar métricas + ROC en 7A y matriz híbrida + español/errores/latencia en 7B)*.
- **Umbrales evaluados**: Clasificación binaria = **`0.50`** · Bandas ADR-002 = **`< 0.35` / `0.35–0.75` / `>= 0.75`**.
- **Tabla compacta principal (`data/test.csv`, `N = 3,665`, con IC 95% Bootstrap `n=1000`)**:

| Rol | Modelo | Accuracy | Recall (Phish, IC 95%) | F1-Macro (IC 95%) | ROC-AUC | FPR | Latencia CPU (`mean / p95`, 3 reps) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Baseline | LinearSVC Calibrado | 99.62% | 98.77% `[97.94, 99.45]` | 99.40% `[99.06, 99.70]` | 0.9989 | 0.17% | 5.17 / 8.84 ms |
| Modelo avanzado | PyTorch BiLSTM Optimizado | 99.10% | 97.81% `[96.71, 98.77]` | 98.59% `[98.13, 99.06]` | 0.9988 | 0.58% | 4.02 / 6.00 ms |
| **Modelo optimizado** | **Ensamble Híbrido 8f** | **99.62%** | **99.04% `[98.35, 99.59]`** | **99.40% `[99.06, 99.70]`** | **0.9991** | **0.24%** | **20.23 / 23.05 ms** |

- **Viñetas de cierre de evaluación**:
  - **3 Bandas ADR-002 y Near-Duplicates (`test.csv`)**: El Híbrido captura **99.18%** de ataques en `ALTO+MEDIO` (solo `6` FN críticos en `BAJO`); excluyendo `359` *near-duplicates* ($\cos \ge 0.95$, `N=3,306`), mantiene **`99.27%` F1-Macro (`-0.13 pp`)** y **`0.9989` ROC-AUC**.
  - **Español NovaFin (`eval_es_novafin.csv`, N=60)**: Modelos crudos `46.67%–53.33%` Acc (`73.33%–100%` FPR por OOV) → **con Guardrail Contextual: `90.00%` Acc `[81.67, 96.67]`, `93.33%` Recall `[83.33, 100.00]`, `89.99%` F1-Macro, `13.33%` FPR**.
  - **Latencia aislada de red (`network_io_ms=0.0`, `N=200×3=600`) y Errores**: Todos `< 150 ms` (Híbrido `p50=19.92 ms`, `p99=27.75 ms`; `p50` de entrada `1,156` chars / `204.5` palabras); en `test.csv` (`7 FP` y `7 FN`); en español con guardrail (`4 FP` urgencia legítima y **`2 FN` en BEC sutil** sin IoCs).

### Slide 8 — Demostración Funcional del MVP (Streamlit)
- **Insertar capturas**: Captura limpia de Caso 1 (Factura Legítima en Riesgo Bajo con Guardrail Activo), Caso 3 (Spear Phishing en Riesgo Alto con IoCs XAI) y pestaña Bandeja en Vivo IMAP SSL.
- **Viñetas ejecutivas**:
  - **Motor predeterminado**: Ensamble Híbrido 8f en `app/main.py` con conmutación en vivo a SVM y BiLSTM.
  - **Seguridad y pasividad**: Validación de longitud (`<= 500` asunto / `<= 50,000` cuerpo), saneamiento HTML y **IMAP SSL `BODY.PEEK[]`** (no marca `\Seen` ni guarda contraseñas en disco).
  - **Verificación automatizada (`pytest tests/ -v`)**: **`57 passed` en `25.63 s`** (multilingüe ES/EN/PT/FR/DE, guardrails, `BODY.PEEK[]` y smoke *headless*).

### Slide 9 — Ética, Privacidad y Gobernanza
- **Viñetas ejecutivas alineadas a Cap. IX (`JZ-01`)**:
  - **Sesgo mitigado**: Purga 3A+3B sin *spam*, evaluación por fuente y ablación anti-sesgo de formato Enron (`Clean-8`).
  - **Privacidad (Ley N° 29733 acotada)**: Entrenamiento con datos públicos sin PII real; **no constituye cumplimiento productivo pleno** (requiere DPIA, enmascaramiento de DNI/CCI y registro ANPD antes de producción).
  - **Explicabilidad y Uso Responsable**: Panel XAI con IoCs + apoyo *Human-in-the-Loop* (prohibido bloqueo irreversible sin revisión en bandas Media/Alta).
  - **Gobernanza (6 ítems + RACI)**: Responsables de modelo y datos, auditoría trimestral, monitoreo mensual de *drift*, reentrenamiento trimestral o ante caída (`Recall < 88%` o `FPR > 12%`) y escalamiento SOC.

### Slide 10 — 5 Conclusiones (1:1 con `OE1`–`OE5`) y Recomendaciones
- **5 Conclusiones con cifras SSOT**:
  1. **`OE1` (Datos)**: Corpus 3A+3B depurado de `40,473` → **`24,407` correos** (`19.84%` positivos, `0` fuga normalizada) + **`60` correos ES NovaFin** (`0` colisiones).
  2. **`OE2` (Baseline)**: `TF-IDF + LinearSVC` (`C=2.0`) logra **`99.62%` Acc**, **`99.40%` F1-Macro `[99.06, 99.70]`**, **`98.77%` Recall**, **`0.17%` FPR** y **`5.17 ms`** de latencia media (`p95=8.84 ms`).
  3. **`OE3` (Avanzado y Híbrido)**: `BiLSTM Optimizado` mejora a **`99.01%` F1-Macro** en `val.csv`; el **Ensamble Híbrido `Clean-8`** alcanza **`99.62%` Acc**, **`99.40%` F1-Macro `[99.06, 99.70]`**, **`99.04%` Recall** y **`0.9991` ROC-AUC** en `test.csv`.
  4. **`OE4` (Evaluación Integral)**: Captura **`99.18%`** en bandas `ALTO+MEDIO` y **`99.27%` F1-Macro** sin *near-duplicates* (`N=3,306`); en español con *guardrail* alcanza **`90.00%` Acc**, **`93.33%` Recall** y **`13.33%` FPR** (brecha de `2` FN BEC sutil); latencias CPU `< 150 ms` (`5.17` / `4.02` / `20.23 ms`, red aislada).
  5. **`OE5` (MVP y Ética)**: Prototipo Streamlit con **`BODY.PEEK[]`**, *guardrail* y XAI verificado con **`57/57` pruebas `pytest` aprobadas** bajo gobernanza *Human-in-the-Loop*.
- **Recomendaciones clave (Cap. XI)**:
  - Recolectar corpus corporativo nativo en español peruano (incluyendo BEC de cambio de CCI).
  - Migrar de consulta *pull* IMAP a pasarela SMTP/MTA o complemento M365/Google Workspace.
  - Automatizar telemetría de *drift*, *sandbox* de adjuntos/redirecciones y DPIA Ley N° 29733 previa a producción.
