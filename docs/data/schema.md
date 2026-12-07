# Esquema de Datos del Proyecto

> Esquemas reales implementados en [`scripts/prepare_dataset.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/prepare_dataset.py), [`scripts/build_eval_es.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/build_eval_es.py), [`scripts/train_bilstm.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/train_bilstm.py), [`scripts/train_hybrid.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/train_hybrid.py) y [`app/triage_engine.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/triage_engine.py).

---

## 1. Corpus Consolidado y Splits (`phishing_dataset_clean.csv`, `train.csv`, `val.csv`, `test.csv`)

Resultado de aplicar Variante 3A+3B+Ling, concatenar `subject + " \n\n " + body` cuando ambas columnas existen, limpiar textos vacíos/cortos (`<10` chars), deduplicar exacta y normalizadamente e inyectar `novafin_es_train.csv` (`400` ES) únicamente en `train` y `val`:

| Columna | Tipo | Descripción | Valores / Dominio |
| :--- | :--- | :--- | :--- |
| `email_text` | `string` | Texto completo del correo (`subject + "\n\n" + body` o cuerpo único) | Texto libre (`len >= 10`) |
| `label` | `int` | Clase objetivo binaria | `0` = Legítimo (Ham), `1` = Phishing / Fraude |
| `source` | `string` | Sub-dataset de origen | `"enron"`, `"spamassassin"`, `"ling"`, `"nazario"`, `"nigerian_fraud"`, `"novafin_es_train"` (solo `train`/`val`) |

Volúmenes exactos: `phishing_dataset_clean.csv` (`26,808` Zenodo reales), `novafin_es_train.csv` (`400`), `train.csv` (`19,083`), `val.csv` (`4,099`), `test.csv` (`4,026`, 100% Zenodo real).

---

## 2. Benchmark Independiente en Español (`data/eval_es_novafin.csv`)

| Columna | Tipo | Descripción | Valores / Dominio |
| :--- | :--- | :--- | :--- |
| `id` | `string` | Identificador único anonimizado | `"NVF-ES-001"` .. `"NVF-ES-060"` |
| `email_text` | `string` | Asunto y cuerpo en español corporativo NovaFin | Texto libre |
| `label` | `int` | Clase objetivo binaria | `0` (30 filas), `1` (30 filas) |
| `source` | `string` | Identificador del benchmark | `"novafin_es_eval"` |
| `scenario` | `string` | Escenario operativo evaluado | Ej. `cavali_liquidacion_legitima`, `mype_cliente_informal_sin_ioc`, `borde_spear_phishing_sutil_bec` |

---

## 3. Tensores para PyTorch BiLSTM (`scripts/train_bilstm.py`)

No se persisten en CSV; se construyen en memoria mediante `encode_texts()` y `TensorDataset`:

| Campo del Batch | Tipo | Shape (Inicial / Optimizado v2) | Descripción |
| :--- | :--- | :--- | :--- |
| `token_ids` | `LongTensor` | `[batch_size, 100]` / **`[batch_size, 256]`** | IDs enteros de tokens regex `\b\w+\b` (`<pad>=0`, `<unk>=1`) |
| `labels` | `LongTensor` | `[batch_size]` | Etiquetas binarias `0` o `1` |

---

## 4. Vector de Meta-Features del Ensamble Híbrido Anti-Sesgo (10 Features)

Definido en `CLEAN_META_FEATURE_NAMES` (`scripts/train_hybrid.py`) y `CLEAN_STRUCTURAL_FEATURE_NAMES` (`app/triage_engine.py`):

| Índice | Feature | Tipo | Origen | Descripción |
| :---: | :--- | :--- | :--- | :--- |
| 0 | `prob_svm` | `float [0, 1]` | `models/svm_pipeline.joblib` | Probabilidad calibrada (isotonic, cv=5) del Baseline |
| 1 | `prob_char` | `float [0, 1]` | `char_pipeline` embebido | Probabilidad calibrada Platt (`TF-IDF char_wb 3-5` + Logistic) |
| 2 | `prob_bilstm` | `float [0, 1]` | `models/bilstm_classifier.pt` | Probabilidad calibrada (`T=0.4553`) del BiLSTM v2 Optimizado |
| 3 | `url_count` | `float >= 0` | `extract_clean_structural_vector()` | Número total de URLs extraídas |
| 4 | `has_ip_url` | `float {0, 1}` | `extract_clean_structural_vector()` | `1.0` si existe alguna URL con IPv4 directa |
| 5 | `has_suspicious_tld` | `float {0, 1}` | `extract_clean_structural_vector()` | `1.0` si alguna URL usa TLD de riesgo (`.xyz`, `.top`, `.click`, `.tk`, etc.) |
| 6 | `has_typosquatting` | `float {0, 1}` | `extract_clean_structural_vector()` | `1.0` si un dominio no confiable contiene palabras clave (`novafin`, `cavali`, `banco`, etc.) |
| 7 | `has_dangerous_ext` | `float {0, 1}` | `extract_clean_structural_vector()` | `1.0` si detecta extensión peligrosa (`.exe`, `.scr`, `.bat`, `.zip`, `.docm`, `.xlsm`, etc.) |
| 8 | `urgency_hit_count` | `float >= 0` | `extract_clean_structural_vector()` | Cantidad de términos únicos detectados del léxico multilingüe (ES/EN/PT/FR/DE) |
| 9 | `has_bec_signal` | `float {0, 1}` | `extract_clean_structural_vector()` | `1.0` si detecta señales BEC sutiles (ej. cambio de CCI, transferencia confidencial) |

*(Las 5 features de formato `char_len_log`, `word_count_log`, `uppercase_ratio`, `exclamation_count` y `html_tag_count` se extraen únicamente en el estudio de ablación de `train_hybrid.py` y quedan excluidas del artefacto final `models/hybrid_ensemble.joblib` para prevenir sesgo hacia `Enron + Ling`.)*

---

## 5. Contrato de Entrada / Salida en el Motor Online (`app/triage_engine.py`)

- **Validación de entrada (`prepare_email_for_inference`)**:
  - `subject`: `<= 500` caracteres (`MAX_SUBJECT_CHARS`)
  - `body`: `<= 50,000` caracteres (`MAX_BODY_CHARS`)
  - `combined_text` tras saneamiento HTML (`strip_html_tags`): `>= 10` caracteres (`MIN_COMBINED_CHARS`)
- **Salida de triaje (`classify_triage_risk`)**:
  - `level`: `"BAJO"` ($P < 0.35$) | `"MEDIO"` ($0.35 \le P < 0.75$) | `"ALTO"` ($P \ge 0.75$)
  - `action` y `operational_status`: recomendación operativa para analistas de NovaFin.
