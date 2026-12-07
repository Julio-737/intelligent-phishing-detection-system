# Módulo de Gestión y Especificación de Datos

> **Módulo**: Gobernanza, Linaje y Pipelines de Transformación de Datos  
> **Proyecto**: Sistema Inteligente de Detección de Phishing mediante NLP y Aprendizaje Profundo  
> **Asignatura**: 38350: Inteligencia Artificial — UTP SJL · Ciclo 2026-2  
> **Docente**: Prof. Jimmy Johan Ramos Ruelas  
> **Organización Caso de Estudio**: NovaFin Soluciones Financieras S.A.C.  
> **Equipo**: Flavio Oré (U22235570) · Julio Cesar Huaman Franco (U17214595) · Javier Enrique Zumaeta Cabello (U24238256)

---

## 1. Propósito del Módulo

El módulo de datos centraliza la gobernanza, especificación técnica, linaje de procedencia y pipelines de transformación aplicados al corpus de correos electrónicos bajo la curaduría **Variante 3A + 3B + Ling** (`43,332` crudos -> `26,808` reales limpios) más el corpus de entrenamiento bilingüe (`novafin_es_train.csv`, `400` correos) y el benchmark de evaluación en español **NovaFin ES** (`60` correos). Garantiza trazabilidad completa desde las fuentes crudas hasta los splits limpios (`19,083 / 4,099 / 4,026`, `0` fuga y `test.csv` 100% Zenodo real).

---

## 2. Índice de Documentos del Módulo

| Documento | Enfoque Principal | Responsable | Vínculo |
| :--- | :--- | :---: | :--- |
| **`data-card.md`** | Ficha técnica del corpus Zenodo 3A+3B+Ling (`26,808` reales + `400` ES), cascada de limpieza (`reports/dataset_audit.json`) y benchmark `eval_es_novafin.csv` (`60` correos). | Julio Huaman | [Ver Data Card](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/data/data-card.md) |
| **`schema.md`** | Esquemas de `phishing_dataset_clean.csv`, `novafin_es_train.csv`, splits, `eval_es_novafin.csv`, tensores BiLSTM v2 (`max_seq_len=256`), vector de 10 meta-features y contratos online. | Julio Huaman | [Ver Schema](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/data/schema.md) |
| **`preprocessing-pipeline.md`** | Detalle fiel al código de curaduría (`prepare_dataset.py`), corpus ES (`build_spanish_train_corpus.py`), Pipeline A (TF-IDF), Pipeline B (BiLSTM regex), Pipeline C (`char_wb` + 7 IoCs limpios) y saneamiento HTML online. | Flavio Oré / Julio Huaman | [Ver Pipeline](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/data/preprocessing-pipeline.md) |

---

## 3. Flujo de Curaduría 3A+3B+Ling y Sub-Pipelines Reales

```mermaid
flowchart TD
    Raw["Zenodo Crudo (43,332)<br/>Nazario + Nigerian + SA + Enron + Ling (ham)"] --> Filter3A["Filtro Variante 3A+3B<br/>Purga 16,152 spam comercial → 27,180"]
    Filter3A --> Clean["Deduplicación Pre-Split<br/>-14 exactos, -358 norm → 26,808 reales + 400 ES"]
    Clean --> Split["Split Estratificado 70/15/15 (seed=42)<br/>Train 19,083 | Val 4,099 | Test 4,026 (100% real, 0 fuga)"]

    Split --> PipeA["Pipeline A: TfidfVectorizer(10k, 1-2 gramas)<br/>+ LinearSVC(C=1.0) Calibrado"]
    Split --> PipeB["Pipeline B: Regex Tokenizer (vocab=20k, len=256)<br/>+ PyTorch BiLSTM v2 (max_mean, T=0.455)"]
    Split --> PipeC["Pipeline C: char_wb 3-5 Platt + 7 Señales IoC<br/>+ prob_svm + prob_bilstm → HybridExtraTrees (10f)"]
```

---

## 4. Reglas Mandatorias de Integridad de Datos (Verificadas)

1. **Partición Previa a Vectorización y Vocabulario**: La división estratificada por `(source, label)` con `random_state=42` se ejecuta en `scripts/prepare_dataset.py` antes de cualquier ajuste de TF-IDF o vocabulario BiLSTM.
2. **Cero Solapamiento Normalizado**: `reports/dataset_audit.json` certifica `train_val = 0`, `train_test = 0`, `val_test = 0`, `enron_spamassassin_ling_label_1_count = 0` y `test.csv` 100% fuentes Zenodo reales.
3. **Aislamiento de `data/test.csv` y `data/eval_es_novafin.csv`**: Ninguno de los dos conjuntos se utiliza para búsqueda de hiperparámetros (`C` en SVM, `Temperature Scaling` en BiLSTM o stacking en Híbrido 10f), que operan exclusivamente sobre `train.csv` y `val.csv`.

---

## 5. Referencias Cruzadas

- Decisión de curaduría y fuentes: [ADR-001](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/adr/ADR-001-dataset-selection.md).
- Almacenamiento local de CSV: [data/README.md](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/data/README.md).
- Auditoría JSON exacta: [dataset_audit.json](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/dataset_audit.json).
