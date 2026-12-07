# Arquitectura General del Sistema (2 Planos: Offline vs. Online)

> Arquitectura verificada sobre [`scripts/`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/README.md), [`app/triage_engine.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/triage_engine.py), [`app/email_gateway.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/email_gateway.py) y [`app/main.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/main.py).

---

## 1. Separación Fundamental: Plano Offline vs. Plano Online

Para resolver la observación del Avance 1 sobre mezcla de experimentación e inferencia, el sistema opera en dos planos estrictamente desacoplados:

### Plano A: Experimentación Offline (`scripts/`)
1. `download_data.py` + `build_spanish_train_corpus.py` + `prepare_dataset.py` $\rightarrow$ Curaduría 3A+3B+Ling (`43,332` $\rightarrow$ `26,808` reales) + `400` ES en `train`/`val` y splits (`19,083 / 4,099 / 4,026`).
2. `build_eval_es.py` $\rightarrow$ Benchmark independiente en español NovaFin (`60` correos).
3. `train_baseline.py` $\rightarrow$ `models/svm_pipeline.joblib` (búsqueda de $C$ en `val.csv`, seleccionado $C=1.0$).
4. `train_bilstm.py` $\rightarrow$ `models/bilstm_initial.pt` + `models/bilstm_classifier.pt` (PyTorch BiLSTM v2 Optimizado, `max_mean`, `T=0.4553`).
5. `train_hybrid.py` $\rightarrow$ `models/hybrid_ensemble.joblib` (`HybridExtraTrees` 10f + `char_wb 3-5 Platt` entrenado sobre `val.csv` tras ablación 15f vs. 10f).
6. `benchmark_latency.py` + `evaluate_models.py` $\rightarrow$ Reportes SSOT en `reports/*.json` y 8 figuras vigentes en `figures/*.png`.

### Plano B: Motor de Inferencia Online (`app/`)
1. **`app/email_gateway.py`**: Lectura IMAP SSL pasiva (puerto 993) usando `BODY.PEEK[]` cuando `mark_read=False`, decodificación MIME RFC 822/2047 y extracción de texto/adjuntos. *(Nota de alcance: es inspección pasiva de bandeja, **no** bloqueo SMTP pre-entrega en servidor MTA).*
2. **`app/triage_engine.py`**: Motor puro sin dependencia de Streamlit que ejecuta validación de entrada, saneamiento HTML, extracción de 7 señales IoC limpias (incl. `has_bec_signal`), inferencia de los 3 motores, guardrail contextual y clasificación ADR-002.
3. **`app/main.py`**: Interfaz Streamlit 1.28+ con carga en caché (`@st.cache_resource`), selector de 3 motores (**Ensamble Híbrido 10f predeterminado**, Baseline SVM, BiLSTM v2 Optimizado) y lectura de telemetría real desde `reports/*.json`.

---

## 2. Diagrama de Flujo End-to-End

```mermaid
flowchart TD
    subgraph TRAIN["Plano A: Entrenamiento y Evaluación Offline (CPU Local)"]
        D1["Zenodo 3A+3B+Ling (26,808) + 400 ES<br/>Train 19,083 | Val 4,099 | Test 4,026"] --> M1["train_baseline.py<br/>models/svm_pipeline.joblib"]
        D1 --> M2["train_bilstm.py<br/>models/bilstm_classifier.pt"]
        M1 & M2 --> M3["train_hybrid.py (val.csv)<br/>models/hybrid_ensemble.joblib (10f)"]
        M1 & M2 & M3 --> EV["evaluate_models.py + benchmark_latency.py<br/>reports/model_comparison.json"]
    end

    subgraph MVP["Plano B: Motor de Inferencia Online (app/triage_engine.py + app/main.py)"]
        U["Entrada Manual o IMAP SSL Pasivo<br/>(BODY.PEEK[])"] --> V["prepare_email_for_inference()<br/>subject<=500 | body<=50,000 | combined>=10"]
        V --> H["strip_html_tags() preservando <a href>"]
        H --> INF["predict_engine_probability()<br/>Híbrido 10f (default) / SVM / BiLSTM v2"]
        M1 & M2 & M3 -.-> INF
        INF --> GR["apply_contextual_guardrail()<br/>Zero-IoCs/Trusted <=0.05 | BEC >=0.45 | High-Risk >=0.85"]
        GR --> TR["classify_triage_risk() ADR-002<br/>BAJO (<0.35) | MEDIO | ALTO (>=0.75)"]
    end
```

---

## 3. Contratos de Validación e Interfaz (`app/triage_engine.py`)

### Entrada (`prepare_email_for_inference`)

| Parámetro | Constante | Regla de Validación | Comportamiento ante Incumplimiento |
| :--- | :--- | :--- | :--- |
| `subject` | `MAX_SUBJECT_CHARS` | $\le 500$ caracteres | Retorna `(False, "", mensaje_error, False)` sin invocar modelos |
| `body` | `MAX_BODY_CHARS` | $\le 50,000$ caracteres | Retorna `(False, "", mensaje_error, False)` sin invocar modelos |
| `combined_text` | `MIN_COMBINED_CHARS` | $\ge 10$ caracteres tras saneamiento HTML | Retorna `(False, "", mensaje_error, had_html)` sin invocar modelos |

### Saneamiento HTML (`_sanitize_html_if_present` + `strip_html_tags`)
- Detecta etiquetas HTML (`<[a-zA-Z][^>]*>`), remueve bloques `<style>` y `<script>`, convierte `<a href="...">texto</a>` preservando la URL destino, decodifica entidades HTML (`html.unescape`) y compacta líneas antes de tokenizar o extraer heurísticas.

### Motores Soportados (`predict_engine_probability`)
- `'hybrid'` (**predeterminado**): ejecuta `svm_pipeline` + `char_pipeline` + `bilstm_model` + `extract_clean_structural_vector()` $\rightarrow$ `hybrid_artifact["model"].predict_proba(meta_row)` (`10` features).
- `'svm'`: `svm_pipeline.predict_proba([text])[0, 1]`.
- `'bilstm'`: `predict_bilstm_probabilities(...)`.

---

## 4. Manejo de Edge Cases Verificado

| Caso Borde | Comportamiento Real en Código |
| :--- | :--- |
| Cuerpo vacío, espacios o solo `<script>`/`<p></p>` | Tras `strip_html_tags()`, `len(combined_text) < 10` $\rightarrow$ error de validación fail-fast sin llamar al modelo |
| Asunto $>500$ o cuerpo $>50,000$ caracteres | Rechazo inmediato con mensaje de límite excedido |
| Correos en español legítimo sin IoCs (OOV) | `apply_contextual_guardrail()` modula a $P \le 0.05$ (`BAJO`) cuando `has_zero_iocs` o `has_trusted_workflow` |
| Artefactos faltantes en `models/` | UI muestra advertencia por motor y `st.stop()` si ningún motor está disponible |
| IMAP SSL con `mark_read=False` | Usa `readonly=True` y comando `(BODY.PEEK[])` para no alterar flag `\Seen` en el servidor |
