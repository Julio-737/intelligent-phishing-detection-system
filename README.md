# Sistema Inteligente de Detección de Phishing mediante NLP y Aprendizaje Profundo

> **Trabajo Final (TF) — Inteligencia Artificial (38350)**  
> **Universidad Tecnológica del Perú (UTP) — Sede San Juan de Lurigancho (SJL)**  
> **Ciclo Académico**: 2026-2  
> **Docente Titular**: Prof. Jimmy Johan Ramos Ruelas  
> **Organización Caso de Estudio**: NovaFin Soluciones Financieras S.A.C.  
> **Objetivo de Calificación**: Excelencia Académica (Nota Vigesimal: 20/20 · Protección PPA $\ge 17.00$ Décimo Superior)

---

## 1. Integrantes del Equipo y Gobernanza de Roles

| Integrante | Código UTP | Correo Institucional | Rol Principal | Especialidad / Enfoque |
| :--- | :---: | :--- | :--- | :--- |
| **Oré, Flavio** | **U22235570** | `u22235570@utp.edu.pe` | **Líder Técnico & Arquitectura IA** | Arquitectura de Software, NLP, Deep Learning (BiLSTM v2 & Ensamble Híbrido 10f) |
| **Huaman Franco, Julio Cesar** | **U17214595** | `u17214595@utp.edu.pe` | **Ingeniería de Datos & Evaluación** | Curaduría 3A+3B+Ling, Corpus ES, Métricas y Calibración |
| **Zumaeta Cabello, Javier Enrique** | **U24238256** | `u24238256@utp.edu.pe` | **Integración MVP & Gobernanza** | Prototipo Streamlit, Gateway IMAP Pasivo, Trazabilidad y Seguridad |

---

## 2. Firewall de Autoría y Aislamiento de Propiedad Intelectual

> [!IMPORTANT]
> **Authorship Firewall Directive (Directiva de Confinamiento de Repositorio)**:
>
> 1. Este proyecto (`coursework/2026-2-final-term/ia/`) constituye el entregable grupal y colaborativo para la evaluación académica del curso de Inteligencia Artificial en la UTP.
> 2. Se encuentra **estrictamente aislado** del repositorio de investigación individual `systems/sentinel-gate/` (destinado al proceso de admisión de postgrado en VUT FIT Brno).
> 3. Queda terminantemente prohibido compartir historial de Git, ramas, commits cruzados o dependencias circulares entre ambos módulos.

---

## 3. Caso de Estudio: NovaFin Soluciones Financieras S.A.C

**NovaFin Soluciones Financieras S.A.C.** es una empresa fintech peruana con sede en Lima especializada en microcréditos productivos y operaciones de factoring digital para micro y pequeñas empresas (MYPEs), conformada por 45 colaboradores.

- **Vulnerabilidad Crítica Inicial**: En auditorías de seguridad y simulacros controlados de spear-phishing realizados en 2026, el personal de NovaFin presentó una **tasa de vulnerabilidad inicial del 18.5%**, comprometiendo potencialmente credenciales bancarias y plataformas de cesión de facturas electrónicas (CAVALI).
- **Misión del Sistema**: Implementar una solución de software inteligente de bajo costo operativo que actúe como filtro asistido en el cliente de correo, detectando ataques de suplantación antes de que el analista interactúe con el remitente malicioso.

---

## 4. Arquitectura de la Solución en Breve

```mermaid
flowchart LR
    subgraph Data["1. Datos Curados (Variante 3A+3B+Ling + Corpus ES)"]
        Zenodo["Zenodo (Champa et al., 2024)<br/>43,332 → 26,808 reales + 400 ES<br/>19,083 Train / 4,099 Val / 4,026 Test (100% real)<br/>+ eval_es_novafin.csv (60 ES)"]
    end

    subgraph Offline["2. Modelado y Calibración (CPU Local)"]
        Baseline["Baseline Clásico<br/>TF-IDF + LinearSVC (C=1.0)<br/>Calibración Isotónica cv=5"]
        Deep["Modelo Avanzado<br/>PyTorch BiLSTM v2 Optimizado<br/>(max_mean, len=256, T=0.455)"]
        Hybrid["Modelo Optimizado (Default)<br/>Ensamble Híbrido Anti-Sesgo 10f<br/>(ExtraTrees + char_wb 3-5 sobre val.csv)"]
        Baseline --> Hybrid
        Deep --> Hybrid
    end

    subgraph Triage["3. Guardrail y Triaje ADR-002"]
        Rule["Clasificador Binario (0/1) + Guardrail + BEC:<br/>Verde: P < 0.35 (BAJO)<br/>Amarillo: 0.35 ≤ P < 0.75 (MEDIO)<br/>Rojo: P ≥ 0.75 (ALTO)"]
    end

    subgraph MVP["4. Entrega Operativa"]
        UI["Prototipo Local Streamlit (app/main.py)<br/>Motor Puro + IMAP SSL BODY.PEEK[]<br/>Latencia CPU 3.94–35.41 ms (< 150 ms)"]
    end

    Data --> Offline
    Offline --> Triage
    Triage --> MVP
```

- **Corpus Curado (Variante 3A + 3B + Ling + ES)**: *Phishing Email Curated Datasets* ([Champa et al., 2024](https://doi.org/10.5281/zenodo.8339691), DOI: 10.5281/zenodo.8339691). A partir de `43,332` correos crudos (`Nazario.csv`, `Nigerian_Fraud.csv`, `SpamAssasin.csv`, `Enron.csv`, `Ling.csv` ham-only), la purga de `16,152` registros de spam comercial y `372` duplicados (`14` exactos + `358` normalizados) consolida **`26,808` correos reales limpios** (`21,965` ham / `4,843` phishing y fraude 419), complementados con `400` correos bilingües de entrenamiento (`data/novafin_es_train.csv`) inyectados exclusivamente en `train` (`320`) y `val` (`80`), logrando **`19,083` train / `4,099` val / `4,026` test** (`test.csv` 100% Zenodo real, `0` fuga) más **`data/eval_es_novafin.csv`** (`60` ES independientes).
- **Modelo Base (Baseline)**: TF-IDF (10,000 unigramas y bigramas) + `LinearSVC(C=1.0, class_weight='balanced')` calibrado isotónicamente (`cv=5`, [`models/svm_pipeline.joblib`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/models/svm_pipeline.joblib)), alcanzando `F1-Macro 99.71%`, `Recall 99.31%`, `FPR 0.06%` y `mean = 3.98 ms` (`p95 = 6.26 ms`) en CPU local.
- **Modelo Avanzado (Deep Learning)**: **`PyTorch BiLSTM v2 Optimizado`** ([`models/bilstm_classifier.pt`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/models/bilstm_classifier.pt)) entrenado en CPU local (`embed_dim=96`, `hidden_dim=96`, `max_seq_len=256`, `vocab_size=20,000`, pooling `max_mean`, `label_smoothing=0.03`, Temperature Scaling `T=0.4553`), alcanzando `F1-Macro 98.95%`, `ROC-AUC 0.9991` y `mean = 3.94 ms` (`p95 = 6.13 ms`). *(Nota ADR-003: `DistilBERT` no se ejecutó en local por operar en entorno CPU-only `CUDA=False`; no existe `models/distilbert_finetuned/` y permanece documentado como extensión opcional para GPU).*
- **Modelo Optimizado (Predeterminado en MVP)**: **Ensamble Híbrido Anti-Sesgo 10f (`HybridExtraTrees`)** ([`models/hybrid_ensemble.joblib`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/models/hybrid_ensemble.joblib)) entrenado por stacking sobre `data/val.csv` (`prob_svm + prob_char [TF-IDF char_wb 3-5 Platt] + prob_bilstm + 7 señales IoC limpias` incluyendo `has_bec_signal`, tras ablación 15f vs. 10f), logrando **`ROC-AUC 0.9999`**, **`F1-Macro 99.66%` (`99.71%` con umbral cost-sensitive 5:1 `0.42`)**, **`Recall 99.31%` (`99.45%` a `0.42`, `4` FN)** y `mean = 35.41 ms` (`p50 = 34.02 ms`, `p95 = 47.15 ms`).
- **Triaje Post-Inferencia de 3 Niveles (ADR-002) & Benchmark ES**: Los modelos resuelven clasificación binaria (`0` ham, `1` phishing/fraude) y una capa post-inferencia junto al guardrail contextual (`apply_contextual_guardrail`) mapea $P(\text{phishing})$ a **BAJO** ($< 0.35$), **MEDIO** ($[0.35, 0.75)$) y **ALTO** ($\ge 0.75$). En `data/eval_es_novafin.csv` ($N=60$), el Ensamble Híbrido 10f + guardrail alcanza **`96.67%` de exactitud, `100.00%` de recall (`0` FN BEC), `6.67%` de FPR ($\le 12.0\%$) y `0.9917` ROC-AUC**.
- **MVP Interactivo**: Aplicación web Streamlit ([`app/main.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/main.py)) + motor puro ([`app/triage_engine.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/triage_engine.py)) + gateway IMAP SSL pasivo `BODY.PEEK[]` ([`app/email_gateway.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/email_gateway.py)), verificado con **`75 passed`** en `pytest tests/ -v`.
- **Gestión de Costos PMI, Retorno Positivo y Cronograma (Secciones 9.7 y 9.8)**: El MVP académico tiene desembolso directo de **`S/ 0.00`** (`280` horas valorizadas en `S/ 14,700`). En piloto productivo austero para NovaFin (`45` colaboradores, `480,000` correos/año), el Ensamble Híbrido 10f cuesta **`S/ 13,500/año`** (`S/ 281` por `10,000` correos), ahorrando `S/ 12,000` a `S/ 26,000/año` frente a GPU en nube. Con Presupuesto Base de `S/ 34,650` en Año 1 (`S/ 36,383` máximo autorizado; `S/ 49,500` a 24m), el escenario esperado recupera la inversión en **`5.3 meses`** con **`ROI +72.21%` (Año 1)** y **`+141.09%` (`S/ 2.41` por sol a 24 meses)** (`+30.00%` en escenario conservador), bajo cronograma PMI de `16` semanas de desarrollo y `12` semanas de piloto. Ver [`docs/architecture/cost-management-pmi.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/architecture/cost-management-pmi.md).

---

## 5. Mapa de Navegación del Repositorio

| Directorio | Propósito Principal | Documentación / Vínculo |
| :--- | :--- | :--- |
| [`docs/`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/README.md) | Hub central de documentación técnica y académica del proyecto. | [docs/README.md](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/README.md) |
| [`docs/adr/`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/adr/README.md) | Registros de Decisiones Arquitectónicas (ADR-001 a ADR-003 + Adenda CPU-Only). | [docs/adr/README.md](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/adr/README.md) |
| [`docs/architecture/`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/architecture/README.md) | Planos de arquitectura: separación Offline vs. Online y diseño del MVP. | [docs/architecture/README.md](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/architecture/README.md) |
| [`docs/data/`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/data/README.md) | Data Card 3A+3B+Ling, esquemas reales (`eval_es_novafin.csv`, vector 10f) y pipelines. | [docs/data/README.md](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/data/README.md) |
| [`docs/models/`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/README.md) | Model Cards (Baseline, BiLSTM v2, Híbrido 10f, DistilBERT opcional GPU) y `experiment-log.md`. | [docs/models/README.md](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/README.md) |
| [`docs/guides/`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/guides/README.md) | Guías de instalación, entrenamiento en CPU, ejecución MVP y defensa oral. | [docs/guides/README.md](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/guides/README.md) |
| [`docs/reports/`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/reports/README.md) | Bitácora histórica de Avance 1 y enlace a reportes SSOT vigentes en `reports/`. | [docs/reports/README.md](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/reports/README.md) |
| [`data/`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/data/README.md) | Datasets CSV crudos (con `Ling.csv`), corpus limpio `26,808` + `400` ES, splits y `eval_es_novafin.csv`. | [data/README.md](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/data/README.md) |
| [`models/`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/models/README.md) | Artefactos reales en disco (`svm_pipeline.joblib`, `bilstm_*.pt`, `hybrid_ensemble.joblib`). | [models/README.md](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/models/README.md) |
| [`notebooks/`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/notebooks/README.md) | Notebook de exploración inicial (`01_EDA.ipynb`). | [notebooks/README.md](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/notebooks/README.md) |
| [`scripts/`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/README.md) | Scripts CLI de curaduría, corpus ES, entrenamiento, latencia CPU, evaluación, auditoría PDF, PPTX y guía PDF. | [scripts/README.md](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/README.md) |
| [`app/`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/README.md) | Aplicación Streamlit (`main.py`), motor puro (`triage_engine.py`) y gateway (`email_gateway.py`). | [app/README.md](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/README.md) |
| [`tests/`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/tests/test_mvp_and_models_smoke.py) | Suite `pytest` (`75 passed`: gateway, multilingüe, guardrails, calidad/ROI TDD, smoke/AppTest, `audit_pdf.py` y `test_presentation.py`). | [test_mvp_and_models_smoke.py](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/tests/test_mvp_and_models_smoke.py) |
| [`figures/`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/figures/README.md) | 8 figuras estadísticas vigentes a 300 DPI + `figures/mvp/` (capturas Streamlit + insignia UTP). | [figures/README.md](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/figures/README.md) |

---

## 6. Inicio Rápido (Quickstart)

### Paso 1: Configurar el Entorno Virtual

```powershell
cd C:\gon-sudo\nexus\coursework\2026-2-final-term\ia
python -m venv .venv
.\.venv\Scripts\Activate.ps1
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Paso 2: Preparar Corpus, Entrenar y Auditar Modelos en CPU

```powershell
.\.venv\Scripts\python.exe scripts\prepare_dataset.py
.\.venv\Scripts\python.exe scripts\build_eval_es.py
.\.venv\Scripts\python.exe scripts\train_baseline.py
.\.venv\Scripts\python.exe scripts\train_bilstm.py
.\.venv\Scripts\python.exe scripts\train_hybrid.py
.\.venv\Scripts\python.exe scripts\benchmark_latency.py
.\.venv\Scripts\python.exe scripts\evaluate_models.py
```

### Paso 3: Verificar Suite de Pruebas y Levantar el MVP

```powershell
.\.venv\Scripts\python.exe -m pytest tests\ -v
.\.venv\Scripts\python.exe -m streamlit run app\main.py
```

Acceder en el navegador a `http://localhost:8501`.

---

## 7. Criterios de Aceptación Cuantitativos vs. Resultados Auditados (`data/test.csv`, $N=4,026$ reales)

| Métrica | Umbral Ex-Ante | Baseline (SVM) | BiLSTM v2 Opt. | Ensamble Híbrido 10f (`0.50` / CS `0.42`) | Estado |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Recall (clase phishing)** | $\ge 88.0\%$ | `99.31%` | `97.81%` | **`99.31%` / `99.45%`** | ✅ Superado |
| **False Positive Rate (FPR)** | $\le 12.0\%$ | **`0.06%`** | `0.27%` | `0.09%` / `0.09%` | ✅ Superado |
| **F1-Score Macro** | $\ge 85.0\%$ | `99.71%` | `98.95%` | **`99.66%` / `99.71%`** | ✅ Superado |
| **ROC-AUC** | $\ge 0.9200$ | `0.9996` | `0.9991` | **`0.9999`** | ✅ Superado |
| **Latencia CPU (`mean` / `p95`)** | $\le 150.0\text{ ms}$ | `3.98 / 6.26 ms` | **`3.94 / 6.13 ms`** | `35.41 / 47.15 ms` | ✅ Superado |

*(Benchmark independiente en español [`data/eval_es_novafin.csv`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/data/eval_es_novafin.csv) con $N=60$ y guardrail contextual: el **Ensamble Híbrido 10f** alcanza **`96.67%` de exactitud, `100.00%` de recall (`0` FN BEC), `6.67%` de FPR ($\le 12.0\%$) y `0.9917` ROC-AUC**; SVM logra `95.00%` Acc / `93.33%` Rec / `3.33%` FPR y BiLSTM v2 `95.00%` Acc / `100.00%` Rec / `10.00%` FPR).*

---

## 8. Documentos Principales del Entregable Académico

- **Tabla Comparativa SSOT**: [`reports/comparison_table.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/comparison_table.md) y [`reports/model_comparison.json`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/model_comparison.json).
- **Análisis de Errores e Impacto**: [`reports/error_analysis.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/error_analysis.md).
- **Síntesis de Capítulos TF**: [`reports/tf_chapters_ssot.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/tf_chapters_ssot.md) (verificado vía [`scripts/audit_pdf.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/audit_pdf.py)).
- **Presentación Ejecutiva Final (15 láminas 16:9)**: `Presentacion_SentinelPhish_UTP.pptx` (generada vía [`scripts/build_presentation.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/build_presentation.py)).
- **Guía Integral de Estudio y Sustentación Oral (PDF A4, 16 páginas)**: [`Guia_Estudio_y_Sustentacion_SentinelPhish.pdf`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/Guia_Estudio_y_Sustentacion_SentinelPhish.pdf) (generada vía [`scripts/build_study_guide_pdf.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/build_study_guide_pdf.py) `--verify`).
- **Guion de Demostración en Vivo (7 casos Streamlit + pitch de 30 s)**: [`docs/guides/live-demo-playbook.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/guides/live-demo-playbook.md).
- **Matriz de Control de Calidad y Rúbrica**: [`project-rubric.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/project-rubric.md) (Checklist de cumplimiento para calificación 20/20).
