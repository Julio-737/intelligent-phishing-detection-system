# Documentación del Proyecto — Sistema Inteligente de Detección de Phishing

**Curso**: Inteligencia Artificial (38350) — UTP SJL · Ciclo 2026-2  
**Equipo**: Flavio Oré (Líder Técnico) · Julio Huaman (Datos & Evaluación) · Javier Zumaeta (MVP & Docs)  
**Organización Evaluada**: NovaFin Soluciones Financieras S.A.C.

---

## Descripción General

Este directorio contiene la documentación técnica y académica completa del sistema de detección de phishing basado en ML, Deep Learning y heurísticas deterministas (**SentinelPhish**). El proyecto implementa un pipeline de clasificación binaria (legítimo vs. phishing/fraude) con triaje de riesgo en tres niveles operativos (**BAJO**, **MEDIO**, **ALTO**) mediante umbrales de probabilidad post-inferencia (ADR-002) y guardrail contextual para textos en español y escenarios OOV.

- **Corpus de Entrenamiento (Variante 3A + 3B + Ling + ES)**: *Phishing Email Curated Datasets* — Champa et al. ([DOI: 10.5281/zenodo.8339691](https://doi.org/10.5281/zenodo.8339691)). De **`43,332`** registros crudos (`Nazario.csv`, `Nigerian_Fraud.csv`, `SpamAssasin.csv`, `Enron.csv`, `Ling.csv` ham-only), tras purgar `16,152` registros de spam comercial y eliminar `14` duplicados exactos + `358` normalizados, se consolidan **`26,808`** correos reales limpios (`21,965` ham / `4,843` phishing y fraude), complementados con `400` correos bilingües de entrenamiento (`data/novafin_es_train.csv` en `train`/`val`) para dividir estratificadamente en **`19,083` train / `4,099` val / `4,026` test** (`test.csv` 100% Zenodo real, `0` fuga), más **`60`** correos independientes en `data/eval_es_novafin.csv`.
- **Modelo Baseline**: TF-IDF (10k features, unigramas y bigramas) + `LinearSVC(C=1.0, class_weight='balanced')` calibrado (`CalibratedClassifierCV`, Isotonic, `cv=5`) en `models/svm_pipeline.joblib`.
- **Modelo Avanzado (Deep Learning)**: `BiLSTMTextClassifier` v2 optimizado en PyTorch CPU (`embed_dim=96`, `hidden_dim=96`, `max_seq_len=256`, `vocab_size=20,000`, `max_mean` pooling, `label_smoothing=0.03`, `Temperature=0.4553`) en `models/bilstm_classifier.pt`. *(DistilBERT queda documentado en ADR-003 como extensión opcional para GPU, no ejecutado ni simulado en entorno local CPU `CUDA=False`).*
- **Modelo Optimizado (Predeterminado)**: **Ensamble Híbrido Anti-Sesgo 10f (`HybridExtraTrees`)** entrenado por stacking en `data/val.csv` (`models/hybrid_ensemble.joblib`), combinando `prob_svm`, `prob_char` (`TF-IDF char_wb 3-5 Platt`), `prob_bilstm` y 7 señales IoC limpias (incl. `has_bec_signal`).
- **Prototipo MVP**: Aplicación Streamlit ([`app/main.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/main.py)) con motor puro ([`app/triage_engine.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/triage_engine.py)), gateway IMAP SSL pasivo `BODY.PEEK[]` ([`app/email_gateway.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/email_gateway.py)) y **`75 passed`** en `pytest` (`63` ML/guardrails/gateway/MVP + `6` `audit_pdf.py` + `6` `test_presentation.py`).

---

## Índice de Archivos del Directorio `docs/`

| Archivo | Propósito | Responsable | Estado |
| :--- | :--- | :--- | :---: |
| `adr/ADR-001-dataset-selection.md` | Justificación académica del corpus Zenodo y evolución a curaduría 3A+3B+Ling+ES | Flavio Oré | ✅ Sincronizado |
| `adr/ADR-002-triaje-multiclase.md` | Decisión arquitectónica del triaje por umbral de probabilidad y guardrail | Flavio Oré | ✅ Sincronizado |
| `adr/ADR-003-model-selection.md` | Selección de Deep Learning y adenda CPU-only (`BiLSTM v2 + Híbrido 10f`, DistilBERT opcional GPU) | Flavio Oré | ✅ Sincronizado |
| `data/data-card.md` | Data Card completo del corpus Zenodo (`26,808` reales + `400` ES) y `eval_es_novafin.csv` (`60`) | Julio Huaman | ✅ Sincronizado |
| `data/schema.md` | Esquemas de datos crudos, limpios, splits, `eval_es_novafin.csv`, tensores BiLSTM v2 y meta-features 10f | Julio Huaman | ✅ Sincronizado |
| `data/preprocessing-pipeline.md` | Documentación fiel al código real (`prepare_dataset.py`, `build_spanish_train_corpus.py`, `train_*.py`, `triage_engine.py`) | Julio Huaman | ✅ Sincronizado |
| `models/model-card-baseline.md` | Model Card de TF-IDF + `LinearSVC` calibrado ($C=1.0$) con métricas reales en `test.csv` | Flavio Oré | ✅ Sincronizado |
| `models/model-card-bilstm.md` | Model Card de PyTorch `BiLSTMTextClassifier` (Inicial vs. Optimizado v2) | Flavio Oré | ✅ Sincronizado |
| `models/model-card-hybrid.md` | Model Card del Ensamble Híbrido Anti-Sesgo 10f (`HybridExtraTrees`) y ablación 15f vs. 10f | Flavio Oré | ✅ Sincronizado |
| `models/model-card-distilbert.md` | Ficha de diseño de DistilBERT (no ejecutado en entorno local CPU; extensión opcional GPU) | Flavio Oré | ✅ Sincronizado |
| `models/experiment-log.md` | Registro sistemático de experimentos reales, latencia CPU y resultados en `eval_es_novafin.csv` | Julio Huaman | ✅ Sincronizado |
| `architecture/system-overview.md` | Arquitectura desacoplada en 2 planos (Offline vs. Online), contratos e IMAP pasivo | Flavio Oré | ✅ Sincronizado |
| `architecture/mvp-design.md` | Diseño del MVP Streamlit (`app/main.py`, `app/triage_engine.py`, `app/email_gateway.py`) y `75` tests | Javier Zumaeta | ✅ Sincronizado |
| [`architecture/cost-management-pmi.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/architecture/cost-management-pmi.md) | Costos PMI, ROI y Cronograma (Secciones 9.7 y 9.8): MVP `S/ 0.00` (`280 h = S/ 14,700`), Presupuesto Austero (`S/ 34,650` Y1), ROI Base `+72.21%` Y1 / `+141.09%` 24m (`+30.00%` Conservador) | Flavio Oré | ✅ Sincronizado |
| `guides/setup.md` | Guía de configuración del entorno local Windows (`.venv`, Python 3.12, descarga Zenodo) | Javier Zumaeta | ✅ Sincronizado |
| `guides/training.md` | Guía reproducible de curaduría 3A+3B+Ling+ES, entrenamiento de los 3 modelos, latencia y evaluación | Flavio Oré | ✅ Sincronizado |
| `guides/running-mvp.md` | Guía para ejecutar el MVP Streamlit, los 3 motores y la suite `pytest tests/ -v` | Javier Zumaeta | ✅ Sincronizado |
| `guides/oral-defense-study-guide.md` | Guía de defensa oral sincronizada con los 7 números de oro actuales, costos PMI y cronograma | Todo el equipo | ✅ Sincronizado |
| [`guides/live-demo-playbook.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/guides/live-demo-playbook.md) | Guion paso a paso con 7 casos verificados para demo en vivo Streamlit y resumen ejecutivo de 30 segundos | Todo el equipo | ✅ Sincronizado |
| `reports/avance1-observations.md` | Registro histórico de levantamiento de las 21 observaciones de Avance 1 | Todo el equipo | ✅ Histórico |

---

## Criterios de Aceptación Cuantitativos vs. Resultados Auditados (`data/test.csv`, $N=4,026$ reales)

| Métrica | Umbral Ex-Ante | Baseline (SVM) | BiLSTM v2 Opt. | Ensamble Híbrido 10f (`0.50` / CS `0.42`) | Estado |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Recall (clase phishing)** | $\ge 88.0\%$ | **99.31%** | **97.81%** | **99.31% / 99.45%** | ✅ Superado |
| **False Positive Rate (FPR)** | $\le 12.0\%$ | **0.06%** | **0.27%** | **0.09% / 0.09%** | ✅ Superado |
| **F1-Score Macro** | $\ge 85.0\%$ | **99.71%** | **98.95%** | **99.66% / 99.71%** | ✅ Superado |
| **ROC-AUC** | $\ge 0.9200$ | **0.9996** | **0.9991** | **0.9999** | ✅ Superado |
| **Latencia CPU (`mean` / `p95`)** | $\le 150.0\text{ ms}$ | **3.98 / 6.26 ms** | **3.94 / 6.13 ms** | **35.41 / 47.15 ms** | ✅ Superado |

*(En el benchmark independiente en español `data/eval_es_novafin.csv` con `N=60`, el **Ensamble Híbrido 10f** + guardrail contextual alcanza **`96.67%` de exactitud, `100.00%` de recall (`0` FN BEC), `6.67%` de FPR ($\le 12.0\%$) y `0.9917` ROC-AUC**).*

---

*Última sincronización SSOT: 2026-12-05 (métricas post-Ruta B en `reports/*.json`) — Equipo SentinelPhish (UTP 2026-2)*
