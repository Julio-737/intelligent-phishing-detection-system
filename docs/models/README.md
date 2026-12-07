# Módulo de Model Cards y Experimentación

> **Módulo**: Especificación de Modelos, Hiperparámetros, Ablación Anti-Sesgo y Registro Experimental  
> **Proyecto**: Sistema Inteligente de Detección de Phishing mediante NLP y Aprendizaje Profundo  
> **Asignatura**: 38350: Inteligencia Artificial — UTP SJL · Ciclo 2026-2  
> **Docente**: Prof. Jimmy Johan Ramos Ruelas  
> **Organización Caso de Estudio**: NovaFin Soluciones Financieras S.A.C.  
> **Equipo**: Flavio Oré (U22235570) · Julio Cesar Huaman Franco (U17214595) · Javier Enrique Zumaeta Cabello (U24238256)

---

## 1. Propósito del Módulo

El módulo de modelos documenta de manera auditable y cuantitativa las arquitecturas realmente entrenadas y evaluadas en disco sobre la curaduría **Variante 3A + 3B + Ling + ES**, sus esquemas de calibración y regularización, los registros experimentales en CPU local (`CUDA=False`), la ablación anti-sesgo de 15f vs. 10f y la evaluación de latencia y errores reales.

---

## 2. Índice de Documentos del Módulo

| Documento | Propósito Principal | Responsable | Vínculo |
| :--- | :--- | :---: | :--- |
| **`model-card-baseline.md`** | Ficha técnica del Baseline `TF-IDF + LinearSVC Calibrado` ($C=1.0$, Isotonic `cv=5`) en `models/svm_pipeline.joblib`. | Flavio Oré | [Ver Model Card Baseline](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/model-card-baseline.md) |
| **`model-card-bilstm.md`** | Ficha técnica de `PyTorch BiLSTM` (`models/bilstm_initial.pt` inicial vs. `models/bilstm_classifier.pt` v2 optimizado). | Flavio Oré | [Ver Model Card BiLSTM](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/model-card-bilstm.md) |
| **`model-card-hybrid.md`** | Ficha técnica del **Ensamble Híbrido Anti-Sesgo 10f** (`HybridExtraTrees`, `models/hybrid_ensemble.joblib`), ablación 15f vs. 10f y XAI. | Flavio Oré | [Ver Model Card Híbrido](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/model-card-hybrid.md) |
| **`model-card-distilbert.md`** | Especificación arquitectónica de `DistilBERT` como extensión futura opcional en GPU (no ejecutado en entorno local CPU; sin métricas simuladas). | Flavio Oré | [Ver Model Card DistilBERT](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/model-card-distilbert.md) |
| **`experiment-log.md`** | Bitácora experimental completa (`data/test.csv`, `data/val.csv`, `latency_benchmark.json`, `metrics_by_source.json`, `triage_bands_report.json` y `eval_es_novafin.csv`). | Julio Huaman | [Ver Experiment Log](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/models/experiment-log.md) |

---

## 3. Síntesis de Arquitecturas Certificadas en Disco

```mermaid
flowchart TD
    subgraph Baseline["1. Baseline Clásico (models/svm_pipeline.joblib)"]
        B_In["email_text"] --> B_TFIDF["TfidfVectorizer(10,000, 1-2 gramas, sublinear_tf=True)"]
        B_TFIDF --> B_SVC["LinearSVC(C=1.0, class_weight='balanced')"]
        B_SVC --> B_Calib["CalibratedClassifierCV(method='isotonic', cv=5)"]
        B_Calib --> B_Out["prob_svm"]
    end

    subgraph BiLSTM["2. Modelo Avanzado (models/bilstm_classifier.pt)"]
        L_In["email_text"] --> L_Tok["Regex Tokenizer + Vocab 20,000 (max_seq_len=256)"]
        L_Tok --> L_Net["Embedding(96) → BiLSTM(96×2) → Pooling max_mean → FC(64) → FC(2) / T"]
        L_Net --> L_Out["prob_bilstm (T=0.4553)"]
    end

    subgraph Hybrid["3. Modelo Optimizado Predeterminado (models/hybrid_ensemble.joblib)"]
        B_Out --> Stack["Vector 10f Anti-Sesgo:<br/>prob_svm + prob_char + prob_bilstm + 7 señales IoC limpias"]
        Char["TF-IDF char_wb(3-5) Platt"] --> Stack
        L_Out --> Stack
        IoCs["extract_clean_structural_vector()<br/>(url_count, ip, tld, typo, ext, urgency, bec)"] --> Stack
        Stack --> ET["HybridExtraTrees (5-fold CV en val.csv)"]
        ET --> H_Out["P(phishing) Híbrida"]
    end
```

---

## 4. Criterios de Aceptación Cuantitativos (`reports/model_comparison.json`, $N=4,026$)

| Métrica | Umbral Ex-Ante | Baseline (SVM) | BiLSTM v2 Opt. | Ensamble Híbrido 10f (`0.50` / CS `0.42`) | Estado |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Recall Phishing** | $\ge 88.0\%$ | `99.31%` | `97.81%` | **`99.31%` / `99.45%`** | ✅ Cumple |
| **False Positive Rate (FPR)** | $\le 12.0\%$ | **`0.06%`** | `0.27%` | `0.09%` / `0.09%` | ✅ Cumple |
| **F1-Score Macro** | $\ge 85.0\%$ | `99.71%` | `98.95%` | **`99.66%` / `99.71%`** | ✅ Cumple |
| **ROC-AUC** | $\ge 0.9200$ | `0.9996` | `0.9991` | **`0.9999`** | ✅ Cumple |
| **Latencia CPU (`mean` / `p95`)** | $\le 150.0\text{ ms}$ | `3.98 / 6.26 ms` | **`3.94 / 6.13 ms`** | `35.41 / 47.15 ms` | ✅ Cumple |
