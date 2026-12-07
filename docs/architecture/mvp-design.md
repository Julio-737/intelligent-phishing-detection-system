# Diseño del Prototipo Funcional (MVP) — SentinelPhish (NovaFin S.A.C.)

---

## 1. Stack Tecnológico Real

| Componente | Tecnología | Uso en el MVP |
| :--- | :--- | :--- |
| **Frontend / UI** | Streamlit 1.28+ | Dashboard ejecutivo con tokens Swiss / Slate (`.streamlit/config.toml`) |
| **Motor Puro (Sin UI)** | Python (`app/triage_engine.py`) | Validación de entradas, saneamiento HTML, extracción de 7 IoCs limpios (incl. `has_bec_signal`), inferencia de 3 motores, guardrail y triaje ADR-002 |
| **Gateway de Correo** | `imaplib.IMAP4_SSL` + `email` (`app/email_gateway.py`) | Lectura pasiva IMAP SSL (puerto 993, `BODY.PEEK[]`), decodificación MIME RFC 822/2047 |
| **Motor Predeterminado** | `models/hybrid_ensemble.joblib` | **Ensamble Híbrido Anti-Sesgo 10f (`HybridExtraTrees`)** (`mean=35.41 ms`, `p50=34.02 ms`, `p95=47.15 ms`) |
| **Motores Alternativos** | `models/svm_pipeline.joblib` + `models/bilstm_classifier.pt` | `LinearSVC` Calibrado (`mean=3.98 ms`, `p95=6.26 ms`) y `PyTorch BiLSTM v2 Optimizado` (`mean=3.94 ms`, `p95=6.13 ms`) |
| **Suite de Pruebas** | `pytest` (`tests/`) | **`75 passed`** cubriendo gateway IMAP, 5 idiomas, guardrails, calidad/ROI TDD, smoke de 3 motores, `AppTest`, `audit_pdf.py` y `test_presentation.py` |

---

## 2. Estructura Modular del MVP

```text
coursework/2026-2-final-term/ia/
├── .streamlit/
│   └── config.toml                          <- Tokens de tema Executive Slate (#0f172a)
├── app/
│   ├── triage_engine.py                     <- Motor puro desacoplado (7 IoCs + BEC, guardrail, validación, inferencia, ADR-002)
│   ├── email_gateway.py                     <- Cliente IMAP4_SSL pasivo (BODY.PEEK[]), parser RFC 822, strip_html_tags
│   └── main.py                              <- Interfaz Streamlit (selector de 3 motores, simulador, bandeja en vivo)
├── tests/
│   ├── test_audit_pdf.py                    <- Auditoría Cap. IX/X sobre PDF ignorando ÍNDICE inicial (6 tests)
│   ├── test_email_gateway_and_multilingual.py <- Gateway IMAP, RFC 822, dominios seguros y 5 idiomas × 3 motores (33 tests)
│   ├── test_guardrails_rdd.py               <- Guardrails OOV/trusted/IP/exe + BEC + 3 presets × 3 motores (18 tests)
│   ├── test_ml_quality_and_roi.py           <- Puerta TDD Ruta B: cero fuga, 100% test real, metas ex-ante y PMI austero (6 tests)
│   ├── test_mvp_and_models_smoke.py         <- Inferencia conjunta, BODY.PEEK[] vs RFC822, validación, telemetría y AppTest (6 tests)
│   └── test_presentation.py                 <- Validación geométrica, aspect ratio, 0 solapes y SSOT del PPTX (6 tests)
└── models/
    ├── svm_pipeline.joblib                  <- Baseline TF-IDF + LinearSVC Calibrado
    ├── bilstm_classifier.pt                 <- PyTorch BiLSTM v2 Optimizado
    └── hybrid_ensemble.joblib               <- Ensamble Híbrido Anti-Sesgo 10f (predeterminado)
```

---

## 3. Componentes Clave

### `app/triage_engine.py`
1. **`prepare_email_for_inference(subject, body)`**: valida `subject <= 500`, `body <= 50,000`, sanea HTML (`strip_html_tags` preservando `<a href>`) y exige `combined >= 10` caracteres.
2. **`extract_heuristics()` & `extract_clean_structural_vector()`**: detecta URLs, IPv4 directa, TLDs riesgosos (`.xyz`, `.top`, `.click`, `.tk`, etc.), extensiones peligrosas (`.exe`, `.scr`, `.zip`, `.docm`, etc.), typosquatting contra 19 dominios institucionales (`cavali.com.pe`, `sunat.gob.pe`, `novafin.com.pe`, etc.), léxico de urgencia en 5 idiomas (ES, EN, PT, FR, DE) y señal BEC sutil **`has_bec_signal`**.
3. **`predict_engine_probability(text, engine_key, model_bundle)`**: ejecuta `'hybrid'` (predeterminado), `'svm'` o `'bilstm'`.
4. **`apply_contextual_guardrail()`**:
   - `has_zero_iocs` (sin señales BEC) o `has_trusted_workflow` $\rightarrow$ si $P \ge 0.35$, modula a $\min(P, 0.05)$ (`BAJO`).
   - `has_high_risk_iocs` (extensión peligrosa, IP directa, URL maliciosa + $\ge 2$ urgencias, o $\ge 3$ urgencias sin dominio confiable) $\rightarrow$ $\max(P, 0.85)$ (`ALTO`).
   - `has_malicious_url` aislada $\rightarrow$ piso en banda `MEDIO` (`threshold_low + 0.07`); **`has_bec_signal`** $\rightarrow$ piso mínimo `>= 0.45` en banda `MEDIO`.
5. **`classify_triage_risk()`**: mapea a `BAJO` ($P < 0.35$), `MEDIO` ($0.35 \le P < 0.75$) y `ALTO` ($P \ge 0.75$).

### `app/main.py`
- **Sidebar**: selector de motor (`Ensamble Híbrido 10f (Predeterminado)`, `Baseline (LinearSVC Calibrado)`, `BiLSTM v2 Optimizado (PyTorch)`), tarjeta de telemetría dinámica leída desde `reports/model_comparison.json` y `reports/latency_benchmark.json`, sliders ADR-002 y 3 casos predefinidos NovaFin.
- **Vista 1 — Simulador de Correo**: ingreso manual de asunto/cuerpo con validación y análisis completo.
- **Vista 2 — Bandeja en Vivo (IMAP SSL)**: conexión TLS en memoria (Zero-Secret Isolation, nunca lee `.env` ni escribe en disco) con lectura pasiva `BODY.PEEK[]` (`mark_read=False`). No actúa como bloqueo SMTP pre-entrega en MTA.

---

## 4. Verificación Empírica (RDD Gate)

```powershell
.\.venv\Scripts\python.exe -m py_compile app\main.py app\triage_engine.py app\email_gateway.py
.\.venv\Scripts\python.exe -m pytest tests\ -v
```
Resultado verificado: **`75 passed`** (`63` ML/guardrails/gateway/MVP + `6` `audit_pdf.py` + `6` `test_presentation.py`).
