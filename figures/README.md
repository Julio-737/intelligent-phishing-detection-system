# Directorio de Figuras y Artefactos Visuales (`figures/`)

> **Módulo**: Repositorio de Gráficos Estadísticos y Evidencias Visuales (300 DPI)  
> **Proyecto**: Sistema Inteligente de Detección de Phishing mediante NLP y Aprendizaje Profundo  
> **Asignatura**: 38350: Inteligencia Artificial — UTP SJL · Ciclo 2026-2  
> **Docente**: Prof. Jimmy Johan Ramos Ruelas  
> **Organización Caso de Estudio**: NovaFin Soluciones Financieras S.A.C.  
> **Equipo**: Flavio Oré (U22235570) · Julio Cesar Huaman Franco (U17214595) · Javier Enrique Zumaeta Cabello (U24238256)

---

## 1. Propósito del Directorio

Este directorio almacena las visualizaciones generadas dinámicamente a 300 DPI por [`scripts/generate_eda_figures.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/generate_eda_figures.py), [`scripts/train_baseline.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/train_baseline.py) y [`scripts/evaluate_models.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/evaluate_models.py) a partir de los datos reales de la curaduría **Variante 3A + 3B + Ling** (+ corpus ES en `train`/`val`) y las predicciones en `data/test.csv` ($N = 4,026$).

---

## 2. Catálogo Oficial de las 8 Figuras Vigentes (Regeneradas post-Ruta B el `2026-12-05`)

| # | Archivo Vigente | Script Generador | Descripción Exacta del Gráfico |
| :---: | :--- | :--- | :--- |
| **1** | **`class_distribution.png`** | `scripts/generate_eda_figures.py` | Distribución global (`26,808` reales: `21,965` ham / `4,843` phishing-fraude + `400` ES en `train`/`val`), splits (`19,083 / 4,099 / 4,026`) y desglose por fuentes (`enron`, `spamassassin`, `ling`, `nazario`, `nigerian_fraud`, `novafin_es_train`). |
| **2** | **`top_ngrams_phishing.png`** | `scripts/generate_eda_figures.py` | Top 15 unigramas y Top 15 bigramas calculados dinámicamente con `TfidfVectorizer` sobre correos `label==1` de `data/train.csv`. |
| **3** | **`confusion_matrix_svm.png`** | `scripts/train_baseline.py` | Matriz de confusión en `data/test.csv` ($N=4,026$) del Baseline (`LinearSVC` Calibrado, $C=1.0$: `TN=3,295`, `FP=2`, `FN=5`, `TP=724`). |
| **4** | **`roc_curve_svm.png`** | `scripts/train_baseline.py` | Curva ROC en `data/test.csv` del Baseline (`ROC-AUC = 0.999558`). |
| **5** | **`confusion_matrix_bilstm.png`** | `scripts/evaluate_models.py` | Matriz de confusión en `data/test.csv` del Modelo Avanzado (`PyTorch BiLSTM v2 Optimizado`: `TN=3,288`, `FP=9`, `FN=16`, `TP=713`). |
| **6** | **`confusion_matrix_hybrid.png`** | `scripts/evaluate_models.py` | Matriz de confusión en `data/test.csv` del Modelo Optimizado (`Ensamble Híbrido Anti-Sesgo 10f`: `TN=3,294`, `FP=3`, `FN=5`, `TP=724` a `0.50`; `3,294/3/4/725` a `0.42`). |
| **7** | **`roc_curve_comparison.png`** | `scripts/evaluate_models.py` | Curvas ROC comparativas superpuestas en `data/test.csv`: Baseline SVM (`0.9996`), BiLSTM v2 (`0.9991`) y Híbrido 10f (`0.9999`). |
| **8** | **`comparison_metrics.png`** | `scripts/evaluate_models.py` | Gráfico comparativo de métricas (`Accuracy`, `Precision`, `Recall`, `F1-Macro`) y latencia CPU (`p50` y `mean`, `N=200×3=600`, `batch_size=1`, `network_io_ms=0.0`) frente al umbral SLA (`150.0 ms`). |

---

## 3. Activos Visuales del MVP e Identidad (`figures/mvp/`)

| Archivo PNG (`figures/mvp/`) | Uso en Entregables | Descripción Verificada |
| :--- | :--- | :--- |
| **`utp_badge.png`** | Portada `Presentacion_SentinelPhish_UTP.pptx` (Lámina 1) | Insignia UTP limpia (`896×299`, RGBA PNG). |
| **`caso1_bajo.png`** | Lámina 12 (`build_presentation.py`) | Captura Streamlit Caso 1 (Factura CAVALI legítima en Riesgo **BAJO** `5.00%`, Guardrail activo). |
| **`caso3_alto.png`** | Lámina 12 (`build_presentation.py`) | Captura Streamlit Caso 3 (`token_patch.exe` en Riesgo **ALTO** `96.69%`, `93.24 ms`). |
| **`imap_medio.png`** | Lámina 13 (`build_presentation.py`) | Captura Streamlit Bandeja IMAP SSL (`BODY.PEEK[]`, Riesgo **MEDIO** `59.18%`, panel XAI e IoCs). |

---

## 4. Archivo de Figuras Heredadas Obsoletas (`docs/archive-oct2026/`)

> [!NOTE]
> **Limpieza de Directorio Completada**:
>
> Las 3 figuras preliminares de octubre de 2026 fueron movidas a `docs/archive-oct2026/` para que la raíz `figures/` contenga exclusivamente las **8 figuras vigentes regeneradas** y `figures/mvp/` sin ruido visual:
> - `docs/archive-oct2026/model_comparison_barchart.png` *(reemplazada por `comparison_metrics.png`)*
> - `docs/archive-oct2026/confusion_matrix_distilbert.png` *(iteración preliminar; DistilBERT no forma parte de los modelos entrenados en CPU 3A+3B)*
> - `docs/archive-oct2026/roc_curves.png` *(reemplazada por `roc_curve_comparison.png`)*

---

## 5. Comandos de Regeneración Automática

```powershell
.\.venv\Scripts\python.exe scripts\generate_eda_figures.py
.\.venv\Scripts\python.exe scripts\train_baseline.py
.\.venv\Scripts\python.exe scripts\evaluate_models.py
```
