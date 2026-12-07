# Módulo de Arquitectura del Sistema

> **Módulo**: Especificación de Arquitectura de Software, Desacoplamiento de Planos y Diseño MVP  
> **Proyecto**: Sistema Inteligente de Detección de Phishing mediante NLP y Aprendizaje Profundo  
> **Asignatura**: 38350: Inteligencia Artificial — UTP SJL · Ciclo 2026-2  
> **Docente**: Prof. Jimmy Johan Ramos Ruelas  
> **Organización Caso de Estudio**: NovaFin Soluciones Financieras S.A.C.  
> **Equipo**: Flavio Oré (U22235570) · Julio Cesar Huaman Franco (U17214595) · Javier Enrique Zumaeta Cabello (U24238256)

---

## 1. Propósito y Alcance del Módulo

Este módulo formaliza el diseño estructural del sistema **SentinelPhish** en dos planos estrictamente separados (**Offline vs. Online**), los contratos del motor puro [`app/triage_engine.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/triage_engine.py), la integración en [`app/main.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/main.py), la lectura IMAP SSL pasiva (`BODY.PEEK[]`) en [`app/email_gateway.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/email_gateway.py) y la suite de `75` pruebas automatizadas (`pytest tests/ -v`).

---

## 2. Separación en 2 Planos: Experimentación Offline vs. Inferencia Online

```mermaid
flowchart LR
    subgraph Offline["Plano A: Experimentación Offline (scripts/)"]
        direction TB
        Raw["Zenodo 3A+3B+Ling (26,808) + 400 ES<br/>Train 19,083 | Val 4,099 | Test 4,026"] --> SVM["train_baseline.py<br/>models/svm_pipeline.joblib"]
        Raw --> BiLSTM["train_bilstm.py<br/>models/bilstm_classifier.pt"]
        SVM & BiLSTM --> Hybrid["train_hybrid.py (en val.csv)<br/>models/hybrid_ensemble.joblib"]
        SVM & BiLSTM & Hybrid --> Eval["benchmark_latency.py + evaluate_models.py<br/>reports/*.json + figures/*.png"]
    end

    subgraph Online["Plano B: Motor de Inferencia Online (app/)"]
        direction TB
        In["Entrada Manual o IMAP SSL Pasivo<br/>(BODY.PEEK[], no bloqueo SMTP)"] --> Val["prepare_email_for_inference()<br/>subject<=500, body<=50k, combined>=10 + HTML strip"]
        Val --> Infer["predict_engine_probability()<br/>Híbrido 10f (default) | SVM | BiLSTM v2"]
        Infer --> Guard["apply_contextual_guardrail()<br/>+ extract_heuristics() + BEC"]
        Guard --> Triage["classify_triage_risk() ADR-002<br/>● BAJO | ● MEDIO | ● ALTO"]
        Triage --> UI["Streamlit UI (app/main.py)"]
    end

    Offline --> Online
```

### 2.1. Plano A: Experimentación Offline (`scripts/`)
- **Responsabilidad**: Descarga Zenodo (incl. `Ling.csv`), corpus bilingüe (`novafin_es_train.csv`), curaduría 3A+3B, splits estratificados, entrenamiento en CPU local (`Baseline SVM`, `BiLSTM v2 Optimizado`, `Ensamble Híbrido 10f`), benchmark uniforme de latencia y evaluación en `test.csv` y `eval_es_novafin.csv`.
- **Artefactos**: `models/svm_pipeline.joblib`, `models/bilstm_classifier.pt`, `models/hybrid_ensemble.joblib` y reportes SSOT en `reports/`.

### 2.2. Plano B: Motor de Inferencia Online (`app/`)
- **Responsabilidad**: Validación fail-fast, saneamiento HTML preservando `<a href>`, inferencia local CPU ($<150\text{ ms}$), modulación contextual anti-OOV + regla BEC, triaje en 3 bandas y lectura IMAP SSL pasiva (`BODY.PEEK[]`).
- **Alcance de red**: El módulo `app/email_gateway.py` realiza **inspección pasiva de bandeja IMAP SSL (puerto 993)** sin alterar el estado `\Seen`; **no** intercepta ni bloquea tráfico SMTP pre-entrega a nivel de MTA.

---

## 3. Índice de Documentos del Módulo

| Documento | Propósito Principal | Responsable | Vínculo |
| :--- | :--- | :---: | :--- |
| **`system-overview.md`** | Especificación de los 2 planos, `app/triage_engine.py`, contratos de validación y alcance IMAP pasivo vs. SMTP. | Flavio Oré | [Ver System Overview](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/architecture/system-overview.md) |
| **`mvp-design.md`** | Diseño detallado de `app/main.py`, los 3 motores seleccionables, design system Swiss Slate y `pytest` (`75 passed`). | Javier Zumaeta | [Ver MVP Design](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/architecture/mvp-design.md) |
| **`cost-management-pmi.md`** | Gestión de Costos PMI/PMBOK (Sección 9.7): separación MVP real (`S/ 0.00`) vs. piloto austero 12/24m (CAPEX/OPEX, ROI y control EVM). | Flavio Oré | [Ver Gestión de Costos PMI](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/architecture/cost-management-pmi.md) |
