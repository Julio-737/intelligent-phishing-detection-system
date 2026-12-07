# Directorio de Aplicación Interactiva MVP (`app/`)

> **Módulo**: Interfaz de Usuario Interactiva, Motor de Triaje Puro y Gateway IMAP Pasivo  
> **Proyecto**: Sistema Inteligente de Detección de Phishing mediante NLP y Aprendizaje Profundo  
> **Asignatura**: 38350: Inteligencia Artificial — UTP SJL · Ciclo 2026-2  
> **Docente**: Prof. Jimmy Johan Ramos Ruelas  
> **Organización Caso de Estudio**: NovaFin Soluciones Financieras S.A.C.  
> **Equipo**: Flavio Oré (U22235570) · Julio Cesar Huaman Franco (U17214595) · Javier Enrique Zumaeta Cabello (U24238256)

---

## 1. Propósito del Directorio

Este directorio contiene la implementación del prototipo funcional local (requisito C5 de la rúbrica UTP), desacoplado en tres módulos especializados para ejecutar inferencia local en CPU sin dependencias de APIs externas de pago.

---

## 2. Archivos del Módulo

| Archivo | Rol en el Sistema | Responsabilidades Clave |
| :--- | :--- | :--- |
| **[`triage_engine.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/triage_engine.py)** | Motor puro de triaje (sin Streamlit) | Validación (`subject<=500`, `body<=50,000`, `combined>=10`), saneamiento HTML preservando `<a href>`, extracción de 7 IoCs limpios (incl. `has_bec_signal`), inferencia unificada (`hybrid`, `svm`, `bilstm`), guardrail contextual y triaje ADR-002. |
| **[`email_gateway.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/email_gateway.py)** | Cliente IMAP SSL pasivo | Conexión TLS (`IMAP4_SSL`, puerto 993), lectura no destructiva con `BODY.PEEK[]` (`mark_read=False`), decodificación MIME RFC 822/2047 y `strip_html_tags()`. **No** realiza bloqueo SMTP pre-entrega a nivel MTA. |
| **[`main.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/main.py)** | Aplicación web Streamlit 1.28+ | Selector de los 3 motores (**Ensamble Híbrido 10f predeterminado**), telemetría dinámica desde `reports/*.json`, Simulador de Correo, Bandeja en Vivo IMAP SSL y Design System Executive Slate. |

---

## 3. Motores Disponibles en `app/main.py`

1. **Ensamble Híbrido 10f (`hybrid` — Predeterminado)**: `models/hybrid_ensemble.joblib` (`HybridExtraTrees` combinando `prob_svm` + `prob_char` [`char_wb 3-5 Platt`] + `prob_bilstm` + 7 IoCs limpios; `ROC-AUC=0.9999`, `F1-Macro=99.66%` a `0.50` / `99.71%` CS `0.42`, `mean=35.41 ms`, `p50=34.02 ms`, `p95=47.15 ms`).
2. **Baseline (`svm`)**: `models/svm_pipeline.joblib` (`TF-IDF + LinearSVC(C=1.0)` con calibración isotónica `cv=5`; `F1-Macro=99.71%`, `Recall=99.31%`, `mean=3.98 ms`, `p50=3.54 ms`, `p95=6.26 ms`).
3. **BiLSTM v2 Optimizado (`bilstm`)**: `models/bilstm_classifier.pt` (`PyTorch BiLSTMTextClassifier` `max_mean` + `T=0.4553`; `F1-Macro=98.95%`, `mean=3.94 ms`, `p50=3.77 ms`, `p95=6.13 ms`).

---

## 4. Ejecución Local y Pruebas (`75 passed`)

```powershell
# Ejecutar suite automatizada completa (gateway, multilingüe 5 idiomas, guardrails y smoke/AppTest)
.\.venv\Scripts\python.exe -m pytest tests\ -v

# Levantar la aplicación web Streamlit en http://localhost:8501
.\.venv\Scripts\python.exe -m streamlit run app\main.py
```

---

## 5. Casos de Prueba Predefinidos en el Simulador

1. **Caso 1 — Factura de microcrédito legítima**: contexto CAVALI + texto mixto $\rightarrow$ ● **BAJO** ($P < 0.35$).
2. **Caso 2 — Notificación sospechosa con enlace externo**: dominio `portal-servicios-novafin.net` $\rightarrow$ ● **MEDIO** ($0.35 \le P < 0.75$).
3. **Caso 3 — Spear phishing crítico**: suplantación urgente + `token_patch.exe` $\rightarrow$ ● **ALTO** ($P \ge 0.75$).

---

## 6. Referencias Cruzadas

- Arquitectura general (2 planos): [System Overview](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/architecture/system-overview.md).
- Diseño detallado del MVP: [MVP Design](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/architecture/mvp-design.md).
- Guía de ejecución: [Guía para Correr el MVP](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/guides/running-mvp.md).
