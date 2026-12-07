# Guía para Ejecutar el Prototipo MVP y Suite RDD

---

## Prerrequisitos

- Entorno virtual `.venv` configurado (`requirements.txt` instalado).
- Artefactos entrenados en `models/`:
  - `models/hybrid_ensemble.joblib` (**motor predeterminado**)
  - `models/svm_pipeline.joblib`
  - `models/bilstm_classifier.pt`

---

## Paso 1: Verificar Pruebas Automatizadas (`pytest`)

```powershell
cd C:\gon-sudo\nexus\coursework\2026-2-final-term\ia
.\.venv\Scripts\python.exe -m pytest tests\ -v
```

Debe reportar **`75 passed`** sin errores ni omisiones (`test_audit_pdf.py`, `test_email_gateway_and_multilingual.py`, `test_guardrails_rdd.py`, `test_ml_quality_and_roi.py`, `test_mvp_and_models_smoke.py`, `test_presentation.py`).

---

## Paso 2: Lanzar la Aplicación Streamlit

```powershell
.\.venv\Scripts\python.exe -m streamlit run app\main.py
```

El navegador abrirá `http://localhost:8501`.

---

## Paso 3: Uso de Motores y Vistas en el MVP

- **Selector de Motor (Sidebar)**:
  1. **Ensamble Híbrido 10f (Predeterminado)**: combina `prob_svm` + `prob_char` (`char_wb 3-5`) + `prob_bilstm` + 7 IoCs limpios incl. `has_bec_signal` (`35.41 ms` CPU mean, `p50=34.02 ms`, `p95=47.15 ms`).
  2. **Baseline (LinearSVC Calibrado)**: filtro rápido (`3.98 ms` CPU mean, `p50=3.54 ms`, `p95=6.26 ms`).
  3. **BiLSTM v2 Optimizado (PyTorch)**: modelo secuencial (`3.94 ms` CPU mean, `p50=3.77 ms`, `p95=6.13 ms`).
- **Vista 1 — Simulador de Correo**: permite probar manualmente (`subject <= 500`, `body <= 50,000`, `combined >= 10` tras saneamiento HTML) o cargar los 3 casos predefinidos NovaFin:
  - **Caso 1 (Factura Legítima)**: ● **BAJO** ($P < 0.35$).
  - **Caso 2 (Notificación Sospechosa)**: ● **MEDIO** ($0.35 \le P < 0.75$).
  - **Caso 3 (Spear Phishing Crítico)**: ● **ALTO** ($P \ge 0.75$).
- **Vista 2 — Bandeja en Vivo (IMAP SSL)**: conexión TLS puerto 993 en memoria con lectura pasiva **`BODY.PEEK[]`** cuando `mark_read=False` (no marca `\Seen` ni realiza bloqueo SMTP pre-entrega).

---

## Solución de Problemas Comunes

| Síntoma / Error | Causa Probable | Solución |
| :--- | :--- | :--- |
| Advertencia de artefacto faltante en sidebar | Falta alguno de los modelos en `models/` | Ejecutar `train_baseline.py`, `train_bilstm.py` y `train_hybrid.py` |
| Error de validación de entrada en Simulador | `subject > 500`, `body > 50,000` o texto combinado `< 10` chars | Ajustar la longitud del correo de prueba |
| Puerto `8501` ocupado | Otra instancia activa de Streamlit | `.\.venv\Scripts\python.exe -m streamlit run app\main.py --server.port 8502` |
