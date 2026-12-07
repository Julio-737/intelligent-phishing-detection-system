# Matriz de Control de Calidad y Rúbrica Oficial: Trabajo Final (TF)

## Sistema Inteligente de Detección de Phishing mediante NLP y Aprendizaje Profundo

> **Documento de Control y Auditoría Académica - RDD (Receipt-Driven Development)**  
> **Ciclo Académico**: 2026-2 | **Sede**: San Juan de Lurigancho (SJL)  
> **Asignatura**: 38350: Inteligencia Artificial  
> **Docente Titular**: Prof. Jimmy Johan Ramos Ruelas  
> **Organización Caso de Estudio**: NovaFin Soluciones Financieras S.A.C.  
> **Objetivo de Calificación**: Excelencia Académica (Nota Vigesimal: 20/20 | Protección PPA $\ge 17.00$ Décimo Superior)

---

### Metadatos del Equipo y Gobernanza Académica

| Rol / Responsabilidad | Integrante | Código UTP | Correo Institucional | Especialidad |
| :--- | :--- | :--- | :--- | :--- |
| **Líder Técnico & Arquitectura IA** | Oré Chávez, Flavio Gonzalo | **U22235570** | `u22235570@utp.edu.pe` | Arquitectura de Software & NLP |
| **Ingeniería de Datos & Evaluación** | Huaman Franco, Julio Cesar | **U17214595** | `u17214595@utp.edu.pe` | Preprocesamiento & Métricas |
| **Integración MVP & Gobernanza** | Zumaeta Cabello, Javier Enrique | **U24238256** | `u24238256@utp.edu.pe` | Fullstack MVP & Seguridad Ética |

---

## 1. Firewall de Autoría y Aislamiento de Propiedad Intelectual

> [!IMPORTANT]
> **Directiva de Confinamiento de Repositorio (Authorship Firewall)**:
>
> 1. Este proyecto (`coursework/2026-2-final-term/ia/`) constituye el entregable grupal y colaborativo para la evaluación de UTP.
> 2. Se encuentra **estrictamente aislado** del proyecto individual del repositorio `systems/sentinel-gate/` (candidato de propiedad intelectual para la exoneración de examen de admisión de la Maestría VUT FIT Brno).
> 3. Queda prohibido compartir historial de Git, commits cruzados o dependencias circulares entre ambos módulos.

---

## 2. Checklist de Requisitos Técnicos Mínimos del TF (5 Componentes Mandatorios)

| ID | Componente Mandatorio | Criterio Técnico Exigido | Estado | Evidencia / Ubicación |
| :---: | :--- | :--- | :---: | :--- |
| **C1** | **Ingeniería y Calidad de Datos** | Curaduría Variante 3A+3B+Ling (`43,332` $\rightarrow$ `26,808` Zenodo reales: `21,965` ham / `4,843` phishing-fraude) + `400` ES (`novafin_es_train.csv` en `train`/`val`), división estratificada (`19,083 / 4,099 / 4,026`, `test` 100% real, `0` fuga) y `eval_es_novafin.csv` (`60` ES). | [x] | Cap. IV / [`scripts/prepare_dataset.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/prepare_dataset.py) / [`reports/dataset_audit.json`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/dataset_audit.json) |
| **C2** | **Modelo Base (Baseline Clásico)** | Implementación de `TF-IDF (10k, 1-2 gramas)` + `LinearSVC(C=1.0)` calibrado isotónicamente (`cv=5`) como cota cuantitativa inferior obligatoria (`F1-Macro 99.71%`, `Recall 99.31%`, `mean = 3.98 ms`). | [x] | Cap. VI (6.1) / [`scripts/train_baseline.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/train_baseline.py) / `models/svm_pipeline.joblib` |
| **C3** | **Modelo Avanzado Deep Learning y Optimizado** | Implementación en CPU local (`CUDA=False`, ADR-003) de **`PyTorch BiLSTM v2 Optimizado`** (`BiLSTMTextClassifier`, `F1-Macro 98.95%`, `mean = 3.94 ms`) y **`Ensamble Híbrido Anti-Sesgo 10f`** (`HybridExtraTrees`, `ROC-AUC 0.9999`, `F1-Macro 99.66%` / `99.71%` CS `0.42`, `mean = 35.41 ms`). *(`DistilBERT` acotado como extensión opcional GPU sin métricas simuladas).* | [x] | Cap. VI (6.2) / [`scripts/train_bilstm.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/train_bilstm.py) / [`scripts/train_hybrid.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/train_hybrid.py) |
| **C4** | **Experimentación Sistemática** | Comparativa rigurosa en `test.csv` ($N=4,026$ reales) y `eval_es_novafin.csv` ($N=60$): Baseline vs. BiLSTM v2 vs. Ensamble Híbrido 10f, con IC 95% bootstrap, latencia CPU (`N=200×3=600`), análisis por fuente (5 fuentes reales) y análisis cualitativo de errores. | [x] | Cap. VII / [`reports/model_comparison.json`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/model_comparison.json) / [`reports/comparison_table.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/comparison_table.md) |
| **C5** | **Aplicación Funcional Local (MVP)** | Prototipo web interactivo en Streamlit (`app/main.py`) + motor puro (`app/triage_engine.py`) + gateway IMAP SSL pasivo `BODY.PEEK[]` (`app/email_gateway.py`). Inferencia 100% local CPU + triaje post-inferencia ADR-002 (**BAJO / MEDIO / ALTO**) + guardrail contextual + `has_bec_signal`. **Cero APIs externas de pago**. | [x] | Cap. VIII / [`app/`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/README.md) / `pytest tests/ -v` (`75 passed`) |

---

## 3. Checklist Estructural Capítulo por Capítulo (Estructura Formal I - XII)

### Páginas Preliminares

- [x] **Portada Oficial**: Conforme a la normativa gráfica de la UTP SJL (logos vigentes, título completo, código de asignatura 38350, nombres completos con códigos de alumno, docente Jimmy Johan Ramos Ruelas, ciclo 2026-2).
- [x] **Dedicatoria**: Dedicatorias individuales personalizadas para los tres autores (Flavio Gonzalo Oré Chávez, Julio Cesar Huaman Franco, Javier Enrique Zumaeta Cabello).
- [x] **Agradecimientos**: Reconocimiento a la facultad, asesor docente y a la organización colaboradora NovaFin Soluciones Financieras S.A.C.
- [x] **Resumen Ejecutivo (Abstract)**:
  - Síntesis en español e inglés (Abstract).
  - Planteamiento del problema en el sector microfinanciero con la métrica clave de vulnerabilidad: **18.5% de tasa de fallo en simulacros internos de spear-phishing en NovaFin**.
  - Resultados cuantitativos reales certificados en CPU local (`BiLSTM v2 Optimizado` `F1-Macro 98.95%`, `Ensamble Híbrido Anti-Sesgo 10f` `F1-Macro 99.66%` / `99.71%` con umbral cost-sensitive `0.42`, `Recall 99.31%` / `99.45%`, `ROC-AUC 0.9999`, latencia `mean = 35.41 ms`).
  - Palabras clave (Keywords): Phishing detection, NLP, BiLSTM, Hybrid Ensemble, TF-IDF, LinearSVC, Triaje de riesgo, Factoring digital.
- [x] **Índices Formales**:
  - [x] Tabla de Contenido general con numeración decimal estricta.
  - [x] Índice de Tablas.
  - [x] Índice de Figuras y Diagramas de Arquitectura.

---

### CAPÍTULO I. PLANTEAMIENTO DEL PROBLEMA

- [x] **1.1 Descripción de la organización o contexto**:
  - Presentación detallada de **NovaFin Soluciones Financieras S.A.C.**
  - Rubro: Microcréditos a PYMEs y operaciones de Factoring digital en Lima Metropolitana.
  - Estructura: 45 colaboradores, alta dependencia del canal de correo electrónico corporativo para la validación de pagarés y cesión de facturas negociables.
- [x] **1.2 Situación problemática**:
  - Exposición a ataques sofisticados de ingeniería social, spear phishing y Business Email Compromise (BEC).
  - Suplantación de identidad de proveedores, cesionarios de factoring y entidades tributarias (SUNAT) / CAVALI.
  - Vulnerabilidad crítica en la pasarela de aprobación manual de desembolsos crediticios.
- [x] **1.3 Evidencia del problema**:
  - Datos de ciberamenazas en Perú: Reportes Fortinet FortiGuard 2023 (>15 mil millones de intentos de ciberataques en la región), Check Point Research 2024 (Perú entre los países más atacados por phishing bancario).
  - Reportes del Centro Nacional de Seguridad Digital (CNSD - PCM): incremento del 35% en incidentes de fraude electrónico.
  - Evidencia interna de NovaFin: Auditoría de seguridad revela un **18.5% de vulnerabilidad (tasa de clic y apertura de enlaces sospechosos)** en simulacros internos.
- [x] **1.4 Pregunta de investigación**:
  - Formulación: *¿En qué medida el desarrollo de un sistema inteligente basado en Procesamiento de Lenguaje Natural (NLP), redes neuronales secuenciales (`BiLSTM`) y ensamble híbrido anti-sesgo con triaje post-inferencia en tres niveles de criticidad (Bajo, Medio, Alto) optimiza la detección temprana de correos fraudulentos en CPU local para NovaFin Soluciones Financieras S.A.C.?*
- [x] **1.5 Objetivo general**:
  - Desarrollar un sistema inteligente de detección y triaje de correos de phishing mediante técnicas de NLP y Deep Learning en CPU local, clasificando binariamente los correos y priorizándolos en tres niveles de criticidad (Bajo, Medio, Alto) para reducir el riesgo de fraude transaccional en NovaFin Soluciones Financieras S.A.C.
- [x] **1.6 Objetivos específicos (5 Objetivos Medibles)**:
  - **OE1**: Construir y depurar un corpus libre de spam comercial (Variante 3A+3B+Ling: `26,808` reales) más `400` correos bilingües de entrenamiento (`novafin_es_train.csv` en `train`/`val`) sin fuga entre splits (`19,083 / 4,099 / 4,026`, `test` 100% real) y benchmark independiente en español (`eval_es_novafin.csv`, `60` correos).
  - **OE2**: Desarrollar un modelo base (baseline) mediante `TF-IDF + LinearSVC` calibrado isotónicamente (`cv=5`, `C=1.0`) como cota cuantitativa inferior de rendimiento.
  - **OE3**: Diseñar, entrenar y optimizar en CPU local un modelo avanzado de Deep Learning (`PyTorch BiLSTM v2 Optimizado`) y un modelo optimizado por stacking (`Ensamble Híbrido Anti-Sesgo 10f`), acoplados a la capa de triaje post-inferencia de tres niveles (ADR-002).
  - **OE4**: Evaluar y comparar sistemáticamente el desempeño predictivo, la incertidumbre bootstrap (IC 95%), la latencia CPU (`batch_size=1`, `N=200×3=600`), el desglose por fuente y el análisis de errores entre Baseline, BiLSTM v2 Optimizado y Ensamble Híbrido 10f.
  - **OE5**: Desplegar un prototipo funcional (MVP) en entorno web local (`Streamlit`) que integre el pipeline de inferencia, guardrail contextual, señal `has_bec_signal`, explicabilidad IoC y lectura pasiva IMAP SSL (`BODY.PEEK[]`), validado mediante pruebas automatizadas (`pytest`).
- [x] **1.7 Justificación**:
  - **Valor Tecnológico**: Transición de filtros perimetrales estáticos hacia combinación de representación dispersa (TF-IDF + LinearSVC), subpalabras de caracteres (`char_wb 3-5`), secuencia neuronal bidireccional (BiLSTM v2) y 7 señales IoC limpias en CPU local sin dependencias externas.
  - **Valor Académico**: Contrastación empírica reproducible entre Baseline lineal calibrado, Deep Learning secuencial (`BiLSTM v2`) y stacking híbrido anti-sesgo (dejando `DistilBERT` documentado en ADR-003 como extensión opcional GPU).
  - **Valor Empresarial**: Reducción de pérdidas económicas directas por desembolsos no autorizados en factoring y salvaguarda de la reputación corporativa de NovaFin.
  - **Valor Económico**: MVP académico a desembolso directo `S/ 0.00` en CPU local (`280` horas valorizadas en `S/ 14,700`); ahorro de `S/ 12,000` a `S/ 26,000/año` frente a GPU en la nube y escenario base austero de piloto productivo (`Base Y1 S/ 34,650`) con `ROI +72.21%` (Año 1) / `+141.09%` (`S/ 2.41` por sol a 24 meses, recuperación en `5.3 meses`) y `+30.00%` en escenario conservador (Sección 9.7).
  - **Valor Social**: Protección del ecosistema de financiamiento para micro y pequeñas empresas usuarias de factoring ante estafas de intermediarios apócrifos.
- [x] **1.8 Relevancia del Proyecto**:
  - Impacto directo en la resiliencia operativa de entidades financieras no bancarias y validación de pipelines de Machine Learning gobernados en producción.
- [x] **1.9 Alcance y Límites Técnicos**:
  - **Alcance**: Análisis de componentes textuales (asunto, cuerpo, URLs extraídas tras saneamiento HTML), clasificación binaria + triaje en 3 bandas (ADR-002), guardrail contextual y lectura IMAP SSL pasiva (`BODY.PEEK[]`).
  - **Límites / Exclusiones**: No realiza detonación dinámica en sandbox de adjuntos binarios ejecutables, ni bloqueo SMTP pre-entrega a nivel de servidor MTA ni validación DNS (SPF/DKIM/DMARC).

---

### CAPÍTULO II. ESTADO DEL ARTE

- [x] **Revisión de Literatura Reciente (12 Artículos Científicos de Alto Impacto)**:
  1. Alkhalil et al. (2021) - Phishing detection using machine learning and feature selection.
  2. Alhogail & Kalkha (2021) - Adversarial phishing email detection using BERT.
  3. Catal et al. (2022) - Evaluation of deep learning classifiers on email classification.
  4. Das et al. (2020) - SoK: A comprehensive evaluation of phishing detection mechanisms.
  5. Fang et al. (2019) - Phishing email detection using improved RCNN with multi-head attention.
  6. Li et al. (2020) - Deep learning architectures for financial cybersecurity text classification.
  7. Sanh et al. (2019) - DistilBERT: A distilled version of BERT; smaller, faster, cheaper.
  8. Smadi et al. (2018) - Neural network-based phishing detection using behavioral features.
  9. ENISA (2025) - Threat Landscape Report on Social Engineering and Financial Targeting.
  10. Ahmed et al. (2026) - Hybrid Transformer approaches for multilingual financial fraud detection.
  11. Linh et al. (2026) - Context-aware token embeddings for early phishing classification.
  12. Bhavana & Rao (2025) - Multiclass risk ranking in modern email filtering gateways.
- [x] **Matriz Comparativa Obligatoria (Tabla 2.1)**:
  - Formato estricto: `[Autor y Año | Problema Abordado | Dataset Empleado | Técnica de IA | Arquitectura | Métricas Clave | Resultados | Limitaciones Identificadas]`.
- [x] **Diferenciación Explícita de la Propuesta**:
  - Respuesta rigurosa a *¿Qué diferencia a nuestra propuesta de las investigaciones existentes?*:
    1. **Triaje en 3 niveles de criticidad operativa (ADR-002)** (`BAJO < 0.35`, `MEDIO [0.35, 0.75)`, `ALTO >= 0.75`) desacoplado de la clasificación binaria para priorizar la cola de auditoría sin corromper etiquetas.
    2. **Ensamble Híbrido Anti-Sesgo 10f + Guardrail Contextual + `has_bec_signal`**: ablación contra sesgo de formato `Enron + Ling` (15f $\rightarrow$ 10f), subpalabras `char_wb (3-5)` y reglas IoC deterministas adaptadas al ecosistema peruano de factoring (CAVALI/SUNAT/NovaFin).
    3. **Ejecución 100% CPU-Only Sub-40 ms**: `BiLSTM v2` (`3.94 ms` mean), `LinearSVC` (`3.98 ms` mean) y `Ensamble Híbrido 10f` (`35.41 ms` mean, `p95 = 47.15 ms`), muy por debajo del SLA de `150 ms` sin requerir GPUs dedicadas en producción.

---

### CAPÍTULO III. FUNDAMENTOS DE INTELIGENCIA ARTIFICIAL
>
> [!NOTE]
> Regla de Cero Relleno Teórico: Exclusivamente fundamentos de las técnicas empleadas en la solución real (y referencia teórica acotada a ADR-003).

- [x] **3.1 Machine Learning Tradicional, TF-IDF y Calibración Isotónica**:
  - Modelo de espacio vectorial y ponderación TF-IDF (*Term Frequency - Inverse Document Frequency*) con unigramas/bigramas (`sublinear_tf=True`, `max_features=10,000`).
  - Máquinas de Vectores de Soporte Lineales (`LinearSVC`, regularización L2, `class_weight='balanced'`) y transformación de márgenes a probabilidades calibradas mediante regresión isotónica (`CalibratedClassifierCV`, `cv=5`).
- [x] **3.2 Redes Neuronales Recurrentes y BiLSTM (`PyTorch`)**:
  - Limitaciones de RNN simples (desvanecimiento del gradiente) y celdas LSTM (compuertas de olvido, entrada y salida).
  - Arquitectura bidireccional (`BiLSTMTextClassifier` v2: `Embedding(96)` $\rightarrow$ `BiLSTM(96×2)` $\rightarrow$ `Pooling max_mean` $\rightarrow$ `FC(64)+ReLU` $\rightarrow$ `FC(2) / Temperature(0.4553)`) entrenada con `CrossEntropyLoss` ponderada + `label_smoothing=0.03`.
- [x] **3.3 Ensambles Híbridos (Stacking ExtraTrees) y Ablación Anti-Sesgo**:
  - Meta-aprendizaje por stacking (`HybridExtraTrees`) integrando probabilidades calibradas (`prob_svm`, `prob_char` Platt, `prob_bilstm`) y 7 señales estructurales IoC deterministas limpias (incl. `has_bec_signal`) tras estudio de ablación (15f vs. 10f).
- [x] **3.4 Heurísticas Deterministas, Guardrail Contextual y Marco Teórico Opcional GPU (`DistilBERT`)**:
  - Fundamento de la capa post-inferencia ADR-002 y modulación contextual (`apply_contextual_guardrail`) para mitigar OOV en español.
  - Síntesis acotada de arquitectura Transformer / destilación (`DistilBERT`, Sanh et al., 2019) exclusivamente como línea de extensión opcional en GPU documentada en ADR-003.

---

### CAPÍTULO IV. DATOS Y PREPROCESAMIENTO

- [x] **4.1 Descripción del Dataset (Variante 3A + 3B + Ling & Corpus ES)**:
  - Fuente base: *Phishing Email Curated Datasets* ([Champa et al., 2024](https://doi.org/10.5281/zenodo.8339691), DOI `10.5281/zenodo.8339691`): `Nazario.csv` (`1,565`), `Nigerian_Fraud.csv` (`3,332`), `SpamAssasin.csv` (`5,809`), `Enron.csv` (`29,767`), `Ling.csv` (`2,859`) $\rightarrow$ `43,332` crudos.
  - Purga Variante 3A: descarte de `16,152` registros de spam comercial (`13,976` Enron + `1,718` SpamAssassin + `458` Ling ham-only); consolidación en **`26,808` correos Zenodo reales limpios** (`21,965` ham `81.93%` / `4,843` phishing y fraude 419 `18.07%`) más `400` correos bilingües `novafin_es_train.csv` (`200` ham / `200` phishing-BEC, exclusivamente en `train` y `val`).
  - Etiqueta binaria (`label`: `0` = legítimo/ham, `1` = phishing/fraude) + atributo `source`; complementado con `data/eval_es_novafin.csv` (`60` correos en español: `30` ham / `30` phishing-BEC en 10 escenarios NovaFin).
- [x] **4.2 Análisis Exploratorio de Datos (EDA)**:
  - Distribución por clase y por fuente (`figures/class_distribution.png`), top-15 unigramas y bigramas TF-IDF sobre `train.csv` (`figures/top_ngrams_phishing.png`).
  - Diagnóstico de sesgo de formato en `Enron.csv` y `Ling.csv` (`mean_uppercase_ratio = 0.0000` por pre-lowercasing en Zenodo) frente a `Nigerian_Fraud.csv` (`0.120`).
- [x] **4.3 Calidad de Datos y Tratamiento de Anomalías**:
  - Cascada determinista en `scripts/prepare_dataset.py`: descarte de vacíos/nulos (`0`), textos `<10` chars (`0`), duplicados exactos (`14`) y duplicados normalizados (`358`).
  - Verificación anti-fuga (`reports/dataset_audit.json`): `0` solapamientos normalizados entre `train`, `val`, `test` y `eval_es_novafin.csv`; `0` registros `label=1` de Enron/SpamAssassin/Ling; `test.csv` 100% Zenodo real (`0` sintéticos).
  - Compensación de desbalance (`81.93% / 18.07%` en Zenodo limpio) mediante `class_weight='balanced'` y `CrossEntropyLoss(weight=[0.614233, 2.688504])`.
- [x] **4.4 Preprocesamiento Textual y Partición Estratificada**:
  - Partición estratificada previa a cualquier ajuste de vectorizador/vocabulario por `(source, label)` con `random_state=42`: **`19,083` train / `4,099` val / `4,026` test** (`test.csv` 100% fuentes Zenodo reales).
  - Pipeline A (`train_baseline.py`): `TfidfVectorizer` directo (`10k`, 1–2 gramas, `strip_accents="unicode"`, `stop_words="english"`).
  - Pipeline B (`train_bilstm.py`): tokenización regex `\b\w+\b` en minúsculas (`vocab_size=20,000`, `max_seq_len=256`, `<pad>=0`, `<unk>=1`).
  - Pipeline C online (`app/triage_engine.py`): validación de longitudes, `strip_html_tags()` (`re` + `html.unescape` preservando `<a href>` y eliminando `<script>`/`<style>`) y extracción de 7 IoCs limpios (incl. `has_bec_signal`).

---

### CAPÍTULO V. DISEÑO DE LA SOLUCIÓN DE IA

- [x] **5.1 Arquitectura General del Sistema (2 Planos: Offline vs. Online)**:
  - Diagrama de flujo end-to-end desacoplado (`scripts/` para curaduría, entrenamiento y benchmark vs. `app/` para inferencia pura e interfaz Streamlit).
- [x] **5.2 Capa de Ingesta, Saneamiento y Gateway IMAP Pasivo**:
  - Parseo RFC 822/2047 en `app/email_gateway.py` con lectura pasiva **`BODY.PEEK[]`** (`mark_read=False`, sin alterar `\Seen`; no es bloqueo SMTP pre-entrega MTA) y aislamiento estricto de credenciales en memoria.
  - Validación fail-fast (`subject <= 500`, `body <= 50,000`, `combined >= 10`) y saneamiento HTML en `app/triage_engine.py`.
- [x] **5.3 Motor de Inferencia CPU Local y Guardrail Contextual**:
  - Carga en memoria (`@st.cache_resource`) de `models/hybrid_ensemble.joblib` (predeterminado), `models/svm_pipeline.joblib` y `models/bilstm_classifier.pt`.
  - Aplicación de `apply_contextual_guardrail()` (`has_zero_iocs` / `has_trusted_workflow` $\le 0.05$; `has_high_risk_iocs` $\ge 0.85$; URL sospechosa aislada $\ge 0.42$).
- [x] **5.4 Módulo de Triaje Post-Inferencia en 3 Niveles (ADR-002)**:
  - **Nivel BAJO ($P < 0.35$)**: Tránsito operativo normal.
  - **Nivel MEDIO ($0.35 \le P < 0.75$)**: Cuarentena preventiva y confirmación telefónica/documental.
  - **Nivel ALTO ($P \ge 0.75$)**: Bloqueo operativo y alerta inmediata a TI/SOC con ratificación humana.
- [x] **5.5 Interfaz de Reporte, Telemetría y Explicabilidad**:
  - Veredicto con probabilidad calibrada, banda de criticidad, latencia local y desglose de factores IoC + telemetría SSOT desde `reports/*.json`.

---

### CAPÍTULO VI. DESARROLLO DE MODELOS

- [x] **6.1 Modelo Baseline (`TF-IDF + LinearSVC Calibrado`)**:
  - `TfidfVectorizer` (`ngram_range=(1, 2)`, `max_features=10,000`, `sublinear_tf=True`) + `LinearSVC(class_weight='balanced')` calibrado con `CalibratedClassifierCV(method='isotonic', cv=5)`.
  - Búsqueda de `C` sobre `data/val.csv` en `{0.25, 0.5, 1.0, 2.0}` $\rightarrow$ ganador **`C=1.0`** (`val_f1_macro = 0.998391`, `val_roc_auc = 0.999955`).
- [x] **6.2 Modelo Avanzado (`PyTorch BiLSTM v2 Optimizado`) y Modelo Optimizado (`Ensamble Híbrido Anti-Sesgo 10f`)**:
  - Comparativa controlada `BiLSTM Inicial` (`embed=64`, `hidden=64`, `len=100`, `vocab=12k`, `val_f1_macro=99.44%`) vs. **`BiLSTM v2 Optimizado`** (`embed=96`, `hidden=96`, `len=256`, `vocab=20k`, pooling `max_mean`, `label_smoothing=0.03`, `T=0.4553`, `class_weights=[0.614233, 2.688504]`, `models/bilstm_classifier.pt`).
  - **`Ensamble Híbrido Anti-Sesgo 10f` (`HybridExtraTrees`, `models/hybrid_ensemble.joblib`)**: meta-clasificador entrenado por stacking en `data/val.csv` (`Stratified 5-fold CV`) tras ablación 15f vs. 10f excluyendo las 5 features de formato sesgadas por `Enron + Ling` (`cv_f1_macro=0.997587`, umbral cost-sensitive 5:1 = `0.42`).
  - `DistilBERT`: mantenido como extensión futura opcional para entornos con GPU CUDA conforme a ADR-003.
- [x] **6.3 Configuración Experimental**:
  - Partición estratificada idéntica (`train 19,083 / val 4,099 / test 4,026`, `random_state=42`).
  - Hiperparámetros BiLSTM v2 Optimizado: `AdamW(lr=0.0015, weight_decay=1e-4)`, `batch_size=128`, `dropout=0.35`, `max_epochs=5`, `CrossEntropyLoss` ponderada + Temperature Scaling.
  - Entorno documentado: CPU local (`device="cpu"`, `cuda_available=false`, `12` CPUs, `torch_num_threads=8`, Python `3.12.6`, PyTorch `2.14.1+cpu`, scikit-learn `1.9.1`).
- [x] **6.4 Optimización y Regularización**:
  - `Early Stopping` (`patience=2`) sobre `val_loss`, `ReduceLROnPlateau` (`factor=0.5, patience=1`), gradient clipping (`clip_grad_norm = 1.0`), calibración Platt (`method='sigmoid'`) para `char_wb (3-5)` y eliminación de `class_weight='balanced'` en el nivel-2 para preservar probabilidades calibradas.

---

### CAPÍTULO VII. RESULTADOS Y EVALUACIÓN

- [x] **7.1 Métricas de Evaluación e Incertidumbre Estadística**:
  - Accuracy, Precision, Recall, F1-Macro, F1-Weighted, ROC-AUC, FPR, FNR e intervalos de confianza Bootstrap 95% (`n_bootstrap=1000`, `seed=42`).
- [x] **7.2 Tabla Comparativa Oficial (Tabla 7.1 — `reports/comparison_table.md`)**:
  - **Baseline (`LinearSVC` Calibrado)**: F1-Macro `99.71%`, Acc `99.83%`, Recall `99.31%`, FPR `0.06%`, ROC-AUC `0.9996`, Train `21.26 s`, Latencia CPU `3.98 / 3.54 / 6.26 ms` (`mean / p50 / p95`).
  - **Modelo Avanzado (`PyTorch BiLSTM v2 Optimizado`)**: F1-Macro `98.95%`, Acc `99.38%`, Recall `97.81%`, FPR `0.27%`, ROC-AUC `0.9991`, Train `622.57 s`, Latencia CPU `3.94 / 3.77 / 6.13 ms`.
  - **Modelo Optimizado (`Ensamble Híbrido Anti-Sesgo 10f`)**: a umbral `0.50` logra F1-Macro **`99.66%`**, Acc **`99.80%`**, Recall **`99.31%`**, FPR `0.09%`, ROC-AUC **`0.9999`**, Train `81.77 s`, Latencia CPU `35.41 / 34.02 / 47.15 ms` (`p99 = 64.55 ms`); con umbral cost-sensitive 5:1 (`0.42`) alcanza F1-Macro **`99.71%`**, Acc **`99.83%`** y Recall **`99.45%`** (`4` FN vs. `5` FN del Baseline).
- [x] **7.3 Matrices de Confusión, Curvas ROC y Desglose por Fuente**:
  - Matrices en `data/test.csv` ($N=4,026$): SVM (`3,295/2/5/724`), BiLSTM v2 (`3,288/9/16/713`), Híbrido 10f (`3,294/3/5/724` a `0.50`; `3,294/3/4/725` a `0.42`; corrige `20` errores de BiLSTM).
  - Desglose por fuente (`metrics_by_source.json`, 5 fuentes reales incl. `Ling 100.00%` 0 FP), bandas de triaje ADR-002 (`triage_bands_report.json`: `99.45%` captura en `ALTO+MEDIO` para Híbrido 10f) y curvas ROC (`figures/roc_curve_comparison.png`).
- [x] **7.4 Análisis de Errores e Impacto en NovaFin (`eval_es_novafin.csv`)**:
  - Contraste financiero del trade-off asimétrico FP vs. FN en factoring.
  - Evaluación independiente en español (`data/eval_es_novafin.csv`, $N=60$): el guardrail eleva al Ensamble Híbrido 10f de `86.67%` (crudo) a **`96.67%`** de exactitud (`Recall = 100.00%`, `0` FN BEC, `FPR = 6.67% <= 12.0%`, `ROC-AUC = 0.9917`), resolviendo la brecha previa de FPR y BEC sutil.

---

### CAPÍTULO VIII. APLICACIÓN DE INTELIGENCIA ARTIFICIAL (MVP)

- [x] **8.1 Arquitectura e Integración Técnica**:
  - Frontend interactivo desarrollado en **Streamlit** (`app/main.py`) desacoplado de `app/triage_engine.py` y `app/email_gateway.py`.
  - Modelos embebidos en ejecución estrictamente local (`models/*.joblib`, `models/*.pt`); cero APIs externas de LLM.
- [x] **8.2 Flujo Funcional Demostrativo**:
  - Paso 1: Ingreso manual en Simulador (o 3 casos predefinidos NovaFin) o lectura IMAP SSL pasiva con `BODY.PEEK[]`.
  - Paso 2: Validación fail-fast (`subject <= 500`, `body <= 50,000`, `combined >= 10`) y saneamiento HTML preservando `<a href>`.
  - Paso 3: Inferencia local con selección de motor (`Ensamble Híbrido 10f` predeterminado, `Baseline SVM`, `BiLSTM v2 Optimizado`) y telemetría real.
  - Paso 4: Semáforo de criticidad ADR-002 (**BAJO**, **MEDIO**, **ALTO**), guardrail contextual e indicadores IoC explicables (incl. `has_bec_signal`).
  - Paso 5: Verificación mediante `pytest tests/ -v` (**`75 passed`**) y `AppTest` headless de Streamlit.

---

### CAPÍTULO IX. ÉTICA Y GOBERNANZA DE IA

- [x] **9.1 Mitigación de Sesgo Algorítmico**:
  - Ablación anti-sesgo 15f vs. 10f frente al pre-lowercasing de `Enron + Ling` y evaluación de falsos positivos en MYPEs informales (`eval_es_novafin.csv` + guardrail).
- [x] **9.2 Privacidad de la Información y Tratamiento de PII**:
  - Cero datos reales de clientes NovaFin; aislamiento de credenciales IMAP en memoria (Zero-Secret Isolation) y brecha transparente frente a la **Ley N° 29733** (Ley de Protección de Datos Personales de Perú).
- [x] **9.3 Explicabilidad de la IA (XAI)**:
  - `permutation_importance` en `train_hybrid.py` (`prob_char = 0.5006` Gini `0.5539`, `prob_svm = 0.0008` Gini `0.3572`, `prob_bilstm = 0.0007` Gini `0.0887`) + auditoría transparente de los 7 IoCs deterministas y razones del guardrail en el MVP.
- [x] **9.4 Seguridad del Modelo ante Amenazas Adversariales**:
  - Resiliencia frente a HTML oculto (`<script>`/`<style>` removidos preservando `<a href>`), validación fail-fast de longitud y detección de IP directa, TLDs riesgosos, typosquatting, extensiones ejecutables y señal BEC.
- [x] **9.5 Uso Responsable y Human-in-the-Loop**:
  - Política de aislamiento: los correos clasificados en **MEDIO** o **ALTO** requieren revisión/ratificación por el analista o oficial de seguridad de NovaFin antes del bloqueo definitivo de desembolsos.
- [x] **9.6 Marco de Gobernanza Operativa**:
  - **Matriz RACI** de 6 actividades definida para ciclo de vida del modelo, **monitoreo** periódico de *data/concept drift* y protocolo formal de **reentrenamiento** y escalamiento de incidentes.
- [x] **9.7. Gestión de Costos (Enfoque PMI), Retorno de Inversión y Controles (Tablas 9.2–9.6)**:
  - Documentado en [`docs/architecture/cost-management-pmi.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/architecture/cost-management-pmi.md): personal y valorización (`S/ 0.00` real; `280 h = S/ 14,700`), costo comparativo por modelo (`480k` correos/año; Híbrido `S/ 13,500/año`, `S/ 281/10k`), presupuesto piloto austero (`CAPEX S/ 18,000`, `OPEX S/ 13,500/año`, Presupuesto Base `S/ 34,650` Año 1 / `S/ 14,850` Año 2 / `S/ 49,500` 24m, Máximo Autorizado `S/ 36,383` Año 1), sensibilidad ROI realista (`Conservador +30.00%` 24m / `Base +72.21%` Año 1 y `+141.09%` a 24m con `S/ 2.41` por sol y payback `5.3 meses`) y 4 controles prácticos PMI alineados a la Matriz RACI (`Tabla 9.1`, fila 6).
- [x] **9.8. Cronograma PMI de Desarrollo (`16 semanas`) y Despliegue Piloto (`12 semanas` / `CAPEX S/ 18,000`, Tablas 9.7–9.8)**:
  - Fases PMI de desarrollo (Inicio, Planificación, Ejecución, Monitoreo y Control, Cierre) y hoja de ruta de 3 meses para puesta en producción en NovaFin.

---

### CAPÍTULO X. CONCLUSIONES

- [x] **Exactamente 5 Conclusiones Cuantitativas y Empíricas** (Vinculadas 1 a 1 con OE1–OE5):
  - **Conclusión 1 (Vinculada a OE1)**: Curaduría Variante 3A+3B+Ling (`43,332` $\rightarrow$ `26,808` Zenodo reales limpios: `21,965` ham / `4,843` phishing-fraude) + `400` ES (`novafin_es_train.csv` en `train`/`val`); splits `19,083 / 4,099 / 4,026` (`test.csv` 100% real, `0` fuga) y `eval_es_novafin.csv` (`60` correos).
  - **Conclusión 2 (Vinculada a OE2)**: Desempeño exacto del Baseline `TF-IDF + LinearSVC(C=1.0)` calibrado (`F1-Macro 99.71%`, `Recall 99.31%`, `FPR 0.06%`, `ROC-AUC 0.9996`, latencia CPU `mean = 3.98 ms`, `p95 = 6.26 ms`) y `95.00%` Acc (`93.33%` Recall, `3.33%` FPR) con guardrail en `eval_es_novafin.csv`.
  - **Conclusión 3 (Vinculada a OE3)**: Efectividad en CPU local de **`PyTorch BiLSTM v2 Optimizado`** (`F1-Macro 98.95%`, `Recall 97.81%`, `ROC-AUC 0.9991`, `mean = 3.94 ms`, `p95 = 6.13 ms`) y del **`Ensamble Híbrido Anti-Sesgo 10f`** (`F1-Macro 99.66%` a `0.50` / `99.71%` a `0.42`, `Recall 99.31%` / `99.45%`, `ROC-AUC 0.9999`, `mean = 35.41 ms`, `p95 = 47.15 ms`), eliminando el sesgo de formato `Enron + Ling`.
  - **Conclusión 4 (Vinculada a OE4)**: Contraste comparativo en `test.csv` (el Híbrido 10f corrige `20` errores de BiLSTM, logra `99.45%` captura `ALTO+MEDIO` y con umbral cost-sensitive `0.42` reduce FN a `4/729`) y en `eval_es_novafin.csv` (el Híbrido 10f + guardrail alcanza `96.67%` Acc, `100.00%` Recall con `0` FN BEC, `6.67%` FPR $\le 12.0\%$ y `0.9917` AUC).
  - **Conclusión 5 (Vinculada a OE5)**: Validación operativa del MVP local (`Streamlit` + `triage_engine.py` + `email_gateway.py` con `BODY.PEEK[]`), cumpliendo el SLA $< 150\text{ ms}$ en CPU (`3.94–35.41 ms` media), viabilidad económica PMI del piloto austero (`ROI Base +72.21%` Año 1 / `+141.09%` y `S/ 2.41` por sol a 24m, `Conservador +30.00%` 24m, MVP a `S/ 0.00`), cronograma (`16` semanas desarrollo + `12` semanas piloto) y verificado al 100% con **`75 passed`** en `pytest tests/ -v`.

---

### CAPÍTULO XI. RECOMENDACIONES

- [x] **Recomendación 1 (Ampliación de Corpus Local)**: Recolección y anotación continua de correos fraudulentos y BEC sutil reales en español del ecosistema financiero peruano en producción (facturación SUNAT, CAVALI, operaciones Yape/Plin y cambios de CCI).
- [x] **Recomendación 2 (Integración Corporativa MTA/Plugins)**: Evolución desde inspección pasiva IMAP `BODY.PEEK[]` hacia conectores milter/MTA o add-ins para Google Workspace / Microsoft 365.
- [x] **Recomendación 3 (Pipeline MLOps y Monitoreo Continuo)**: Reentrenamiento periódico gobernado por deriva de datos y verificación de calibración/umbrales ADR-002.
- [x] **Recomendación 4 (Evaluación GPU de Transformers y Análisis Multimodal)**: Reproducir `DistilBERT`/`BETO` multilingüe (`ADR-003`) en infraestructura GPU dedicada e incorporar análisis de adjuntos/facturas en futuras iteraciones.

---

### CAPÍTULO XII. REFERENCIAS BIBLIOGRÁFICAS

- [x] Formato estricto según **Normas APA (7ma edición)** y apéndices técnicos de soporte.
- [x] Coincidencia verificada entre citas en texto y lista de referencias.
- [x] Depuración de enlaces URL y códigos DOI válidos (`10.5281/zenodo.8339691`).
- [x] Deduplicación absoluta de fuentes bibliográficas (incluyendo `Linh et al. (2026)` sin duplicados).
- [x] Inclusión de referencias metodológicas de Gestión de Costos PMI: **`PMI (2017; 2021)`** (*PMBOK Guide* 6.ª y 7.ª edición) alineadas con la Sección 9.7.

---

## 4. Matriz de Auditoría y Verificación RDD (Receipt-Driven Development)

| Hito / Entregable | Mecanismo de Verificación Técnica | Comando / Script de Verificación | Criterio de Aceptación RDD | Estado |
| :--- | :--- | :--- | :--- | :---: |
| **Pipeline de Datos 3A+3B+Ling+ES** | Curaduría, corpus ES, deduplicación, splits y benchmark ES | `.\.venv\Scripts\python.exe scripts\build_spanish_train_corpus.py`, `scripts\prepare_dataset.py` y `scripts\build_eval_es.py` | `26,808` Zenodo reales + `400` ES (`19,083 / 4,099 / 4,026`), `0` fuga (`dataset_audit.json`) y `60` en `eval_es_novafin.csv`. | [x] |
| **Baseline TF-IDF + SVM** | Entrenamiento, búsqueda de `C=1.0` y calibración isotónica | `.\.venv\Scripts\python.exe scripts\train_baseline.py` | `models/svm_pipeline.joblib` y `reports/baseline_metrics.json` (`F1-Macro 99.71%`). | [x] |
| **Modelo Avanzado BiLSTM v2** | Entrenamiento CPU Inicial vs. Optimizado (`max_mean`, `T=0.455`) | `.\.venv\Scripts\python.exe scripts\train_bilstm.py` | `models/bilstm_classifier.pt` y `reports/bilstm_training_log.json` (`F1-Macro 98.95%`). | [x] |
| **Ensamble Híbrido 10f** | Stacking en `val.csv` (`char_wb` + `SVM` + `BiLSTM` + `7 IoCs`), ablación 15f vs. 10f y XAI | `.\.venv\Scripts\python.exe scripts\train_hybrid.py` | `models/hybrid_ensemble.joblib` y `reports/hybrid_training_log.json` (`ROC-AUC 0.9999`, `F1 99.66%` / `99.71%` a `0.42`). | [x] |
| **Benchmark y Evaluación** | Latencia CPU (`N=200×3=600`) y métricas completas | `.\.venv\Scripts\python.exe scripts\benchmark_latency.py` y `scripts\evaluate_models.py` | `latency_benchmark.json`, `model_comparison.json`, `comparison_table.md`, `error_analysis.*` y `8` figuras PNG. | [x] |
| **Aplicación MVP y Tests** | Suite unitaria/integración (`gateway`, 5 idiomas, guardrails, calidad/ROI, `AppTest`, `audit_pdf`, `presentation`) | `.\.venv\Scripts\python.exe -m pytest tests\ -v` | **`75 passed`**, `0` fallos, latencias CPU `3.94–35.41 ms` (`< 150 ms`). | [x] |
| **Presentación Final TF (PPTX)** | Generación programática 16:9 SSOT (15 láminas + 12 imágenes + notas) | `.\.venv\Scripts\python.exe scripts\build_presentation.py` | `Presentacion_SentinelPhish_UTP.pptx` sin solapes, aspect ratio `< 2.5%` error y 0 cifras obsoletas. | [x] |
| **Documento Final TF (PDF)** | Auditoría automatizada de capítulos, cifras y gobernanza | `.\.venv\Scripts\python.exe scripts\audit_pdf.py --pdf "<ruta_pdf>"` | **`21/21 checks PASS`**, `0` cifras obsoletas, 12 capítulos, 5 conclusiones en Cap. X. | [x] |

---

## 5. Criterios de Calificación Vigesimal del Jurado (Rúbrica UTP 20/20)

| Dimensión Evaluada | Ponderación | Criterio para Calificación Sobresaliente (19 - 20) | Criterio de Riesgo / Deficiente (< 13) |
| :--- | :---: | :--- | :--- |
| **1. Rigor Metodológico y Datos (Cap. I - IV)** | **20%** | Problema contextualizado en NovaFin con evidencia empírica clara (`18.5%` tasa de fallo). Corpus Zenodo limpio (`26,808`) + `400` ES en `train`/`val`, splits estratificados con `0` fuga (`test` 100% real) + `eval_es_novafin.csv`. | Problema genérico sin empresa real, datos crudos sin limpiar o partición sin validación adecuada. |
| **2. Modelamiento y Solución de IA (Cap. V - VI)** | **25%** | Implementación rigurosa de Baseline (`TF-IDF + LinearSVC` calibrado), Modelo Avanzado (`PyTorch BiLSTM v2 Optimizado`) y Modelo Optimizado (`Ensamble Híbrido Anti-Sesgo 10f`) con ablación y control de calibración (`DistilBERT` acotado en ADR-003). | Solo un modelo implementado, uso de APIs de terceros sin entrenamiento propio, ausencia de baseline o métricas simuladas. |
| **3. Evaluación Experimental (Cap. VII)** | **20%** | Comparativa cuantitativa exhaustiva (`F1-Macro`, `precision`, `recall`, `ROC-AUC`, IC 95%, latencia CPU `p50/p95`). Matrices de confusión, análisis por 5 fuentes y evaluación en español `eval_es_novafin.csv` (`96.67% Acc, 6.67% FPR, 100% Rec`). | Solo se reporta Accuracy general, ausencia de matrices de confusión, comparaciones no normalizadas. |
| **4. Funcionalidad del Prototipo MVP (Cap. VIII)** | **15%** | Prototipo web interactivo funcional en Streamlit con los 3 modelos locales cargados, respuesta en tiempo real, semáforo de criticidad ADR-002, guardrail contextual, señal BEC, `BODY.PEEK[]` y `75 passed` en `pytest`. | Prototipo no funcional, pantallas estáticas sin modelo real, errores en tiempo de ejecución. |
| **5. Gobernanza, Ética y Conclusiones (Cap. IX - XII)** | **20%** | Análisis ético profundo (sesgo `Enron + Ling`, privacidad Ley N° 29733, XAI, defensas adversariales, Matriz RACI 6 filas, presupuesto austero PMI). Exactamente 5 conclusiones cuantitativas alineadas 1 a 1 con los OEs. Referencias APA 7ma impecables. | Sección ética omitida o genérica, conclusiones sin sustento cuantitativo, referencias desactualizadas o mal citadas. |
