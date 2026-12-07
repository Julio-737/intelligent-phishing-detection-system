# Observaciones del Docente — Avance 1 y Estado de Levantamiento (Registro Histórico)

> [!NOTE]
> **Registro Histórico de Avance 1 (Octubre 2026)**: Este documento se conserva como bitácora auditable de las 21 observaciones formuladas en el Avance 1. Las cifras preliminares citadas en esta acta corresponden a la primera iteración experimental previa a la curaduría Variante 3A+3B y al Ensamble Híbrido 8f; las métricas vigentes del Trabajo Final (SSOT) se encuentran en [`reports/model_comparison.json`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/model_comparison.json) y [`reports/comparison_table.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/comparison_table.md).

**Asignatura**: Inteligencia Artificial (38350) — UTP SJL · Ciclo 2026-2  
**Docente Titular**: Prof. Jimmy Johan Ramos Ruelas  
**Fecha Avance 1**: Semana 10  
**Responsables del levantamiento**: Flavio Oré (Técnico/Arquitectura), Julio Huaman (Datos/Evaluación), Javier Zumaeta (Integración/Docs)

---

## Registro de Levantamiento de Observaciones (21 / 21 Resueltas)

| # | Sección del Informe | Observación del Docente | Severidad | Acción Tomada & Evidencia Documental | Responsable | Estado |
| :---: | :--- | :--- | :---: | :--- | :--- | :---: |
| 1 | 1.2.3 Pregunta de Investigación | Sección vacía; el texto de la pregunta apareció pegado al final de 1.3 | 🔴 Alta | Pregunta formalizada en 1.2.3: *¿En qué medida el desarrollo de un sistema inteligente basado en NLP y DistilBERT permite optimizar la detección y triaje multiclase de correos fraudulentos en NovaFin S.A.C.?* | Julio | ✅ Levantado |
| 2 | 1.4.1.1 Objetivo General | "Mitigar la exposición operativa" supera el alcance de un prototipo | 🔴 Alta | Reformulado con alcance medible: *Desarrollar y evaluar un sistema inteligente de detección y triaje de phishing en 3 niveles de severidad para NovaFin*. | Julio | ✅ Levantado |
| 3 | 1.4.1.2 Objetivos Específicos | Los OE describen actividades sin criterios medibles de cumplimiento | 🔴 Alta | Se formularon 5 Objetivos Específicos rigurosos (OE1 a OE5) con métricas medibles explícitas en `project-rubric.md`. | Julio | ✅ Levantado |
| 4 | 1.4.2 Alcance | Entregables no definidos explícitamente | 🔴 Alta | Se formalizó la matriz de entregables técnicos: Corpus depurado, Baseline SVM, DistilBERT ajustado, Benchmark comparativo y MVP local. | Julio | ✅ Levantado |
| 5 | 1.4.2 Alcance | Criterios de aceptación no establecidos antes del experimento | 🔴 Alta | Umbrales fijados ex-ante: Recall $\ge 88.0\%$, FPR $\le 12.0\%$, F1-macro $\ge 85.0\%$, ROC-AUC $\ge 0.92$, Latencia $\le 150$ ms. | Julio | ✅ Levantado |
| 6 | Cap. II Estado del Arte | Revisión enumera tecnologías pero no compara estudios sistemáticamente | 🔴 Alta | Construcción de Tabla 2.1 comparando 12 artículos científicos (2018-2026) indexados en IEEE/ACM/ScienceDirect. | Julio | ✅ Levantado |
| 7 | 2.2 Dataset Identificado | No identifica un dataset concreto: sin nombre, fuente, licencia ni registros | 🔴 Alta | Ficha formal del corpus curado Champa et al. (Zenodo DOI: 10.5281/zenodo.8339691) incorporada en `docs/data/data-card.md` y ADR-001. | Javier | ✅ Levantado |
| 8 | 2.3 Análisis Exploratorio | EDA presentado como ejecutado sin números, gráficos ni cálculos | 🔴 Alta | EDA empírico ejecutado: figuras generadas en `figures/class_distribution.png` y `figures/top_ngrams_phishing.png`. | Flavio + Julio | ✅ Levantado |
| 9 | 2.4.4 División de Datos | "80% entrenamiento/validación" no separa validación; arriesga data leakage | 🔴 Alta | División formal 70% Train (25,981), 15% Val (5,567), 15% Test (5,569) con semilla fija (`random_state=42`) en `scripts/train_baseline.py`. | Julio | ✅ Levantado |
| 10 | 2.5.3 Resultados Baseline | Afirma "resultados sólidos" sin presentar una sola métrica | 🔴 Alta | Métricas oficiales auditadas: Accuracy 98.83%, Recall 99.15%, F1 98.83%, ROC-AUC 0.9992 registradas en `reports/baseline_metrics.json`. | Flavio + Julio | ✅ Levantado |
| 11 | 2.6 Arquitectura | Mezcla experimentación con motor de inferencia | 🔴 Alta | Separación arquitectónica total en `docs/architecture/system-overview.md`: (A) Pipeline Offline de Modelado vs (B) Motor de Inferencia en Tiempo Real. | Flavio + Javier | ✅ Levantado |
| 12 | Cap. II (sin tabla diferenciadora) | No distingue estudios de correos vs. URLs vs. sitios web | 🟡 Media | Tabla 2.1 desagrega la tipología de entrada analizada (correo íntegro, token léxico o URL). | Julio | ✅ Levantado |
| 13 | 2.3 / Corpus | Contradicción: corpus balanceado vs. distribución desbalanceada | 🟡 Media | Se documentó la distribución real original (46.5% phishing / 53.5% legítimo) y la estrategia de ponderación de pérdida `class_weight='balanced'`. | Julio | ✅ Levantado |
| 14 | 2.4 Preprocesamiento | Pipeline único para TF-IDF, LSTM y Transformers | 🟡 Media | Se crearon 3 sub-pipelines específicos en `docs/data/preprocessing-pipeline.md`: Pipeline A (Clásico), Pipeline B (Secuencial), Pipeline C (Subléxico WordPiece). | Flavio + Julio | ✅ Levantado |
| 15 | 2.4.4 | "Atributos metabólicos" — error terminológico | 🟡 Media | Corregido formalmente a "metadatos estructurales" en la totalidad del repositorio y documentos. | Julio | ✅ Levantado |
| 16 | 2.4.4 | LSTM y Transformer agrupados bajo tokenización WordPiece | 🟡 Media | Desacoplados: BiLSTM utiliza embeddings y tokenización Keras/PyTorch; DistilBERT utiliza WordPiece de HuggingFace. | Julio | ✅ Levantado |
| 17 | 2.6.3 / 1.4 | Corpus binario → 3 clases sin explicación | 🟡 Media | Decisión ADR-002 documentada: clasificador binario + capa de triaje probabilístico post-inferencia ($P < 0.35$ Bajo, $[0.35, 0.75\rangle$ Medio, $\ge 0.75$ Alto). | Flavio | ✅ Levantado |
| 18 | 2.5 Baseline | Probabilidades del SVM no calibradas | 🟡 Media | Implementación de `CalibratedClassifierCV(method='isotonic', cv=5)` sobre `LinearSVC` en `scripts/train_baseline.py` y `app/main.py`. | Flavio | ✅ Levantado |
| 19 | Métricas / 1.4 | Solo se prioriza reducir FP sin cuantificar trade-off con FN | 🟡 Media | Reporte completo de matrices de confusión, trade-off de negocio en NovaFin, FPR (1.44%) y FNR (0.85%) en `reports/model_comparison.json`. | Flavio + Julio | ✅ Levantado |
| 20 | Referencias | Linh et al. (2026) duplicado | 🟢 Baja | Entrada duplicada eliminada en la bibliografía final. | Julio | ✅ Levantado |
| 21 | 2.4.3 | "Atributos metabólicos" — error tipográfico | 🟢 Baja | Erradicado y reemplazado por "metadatos estructurales del correo electrónico". | Julio | ✅ Levantado |

---

## Validación de Cumplimiento de Criterios Ex-Ante

| Métrica Crítica | Umbral Exigido | Baseline (LinearSVC) | DistilBERT (Fine-Tuned) | Estado |
| :--- | :---: | :---: | :---: | :---: |
| **Recall Phishing** | $\ge 88.0\%$ | **99.15%** | **98.38%** | ✅ Superado ampliamente |
| **False Positive Rate** | $\le 12.0\%$ | **1.44%** | **1.14%** | ✅ Excelente selectividad |
| **F1-Score Macro** | $\ge 85.0\%$ | **98.83%** | **98.61%** | ✅ Máxima solidez |
| **ROC-AUC** | $\ge 0.9200$ | **0.9992** | **0.9989** | ✅ Discriminación superior |
| **Latencia CPU** | $\le 150.0$ ms | **0.33 ms** | **88.50 ms** | ✅ Inferencia local sin GPU |
