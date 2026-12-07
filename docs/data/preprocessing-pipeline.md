# Pipelines de Preprocesamiento (Fieles al Código Real)

> Documentación exacta de los pipelines implementados en [`scripts/prepare_dataset.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/prepare_dataset.py), [`scripts/train_baseline.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/train_baseline.py), [`scripts/train_bilstm.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/train_bilstm.py), [`scripts/train_hybrid.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/train_hybrid.py) y [`app/triage_engine.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/app/triage_engine.py).

---

## 1. Curaduría y Limpieza Pre-Split (`scripts/prepare_dataset.py`)

El script de preparación del corpus **no** utiliza `BeautifulSoup`, `NLTK` ni lematización; ejecuta una cascada determinista de curaduría y deduplicación pre-split:

```text
Fuentes crudas Zenodo (43,332 filas: Nazario 1,565 + Nigerian_Fraud 3,332 + SpamAssasin 5,809 + Enron 29,767 + Ling 2,859)
    ↓
[1] Filtro Variante 3A + 3B + Ling:
    - Descarta label == 1 en Enron (13,976), SpamAssasin (1,718) y Ling (458) -> 16,152 descartados
    - Conserva ham (label=0) + Nazario y Nigerian_Fraud (label=1) -> 27,180 filas
    ↓
[2] Consolidación de texto:
    - Si existen `subject` y columna de cuerpo (`body`/`text`): `subject + " \n\n " + body`
    ↓
[3] Cascada de limpieza y deduplicación:
    - .strip() y descarte de textos vacíos/nulos (0 descartados)
    - Descarte de textos con longitud < 10 caracteres (0 descartados)
    - Deduplicación exacta por `email_text` (14 descartados)
    - Deduplicación normalizada por `re.sub(r'\s+', ' ', text.lower().strip())` (358 descartados)
    -> 26,808 correos reales limpios (21,965 ham / 4,843 phishing-fraude)
    ↓
[4] Split estratificado por (source, label) con random_state=42 + corpus ES (400 en train/val):
    - train.csv: 19,083 (incl. 320 ES) | val.csv: 4,099 (incl. 80 ES) | test.csv: 4,026 (100% Zenodo real)
    - Verificación obligatoria: 0 solapamientos normalizados entre splits ni eval_es_novafin.csv.
```

---

## 2. Pipeline A — Baseline Clásico (`scripts/train_baseline.py`)

El baseline aplica vectorización directamente con `scikit-learn` (`TfidfVectorizer`), sin pasos previos de `BeautifulSoup`, `NLTK` ni lematización:

```text
`email_text` de train.csv (19,083)
    ↓
TfidfVectorizer(
    ngram_range=(1, 2),
    max_features=10000,
    sublinear_tf=True,
    strip_accents="unicode",
    stop_words="english"
)  [fit exclusivamente sobre train.csv]
    ↓
CalibratedClassifierCV(
    estimator=LinearSVC(C=best_c, class_weight="balanced", max_iter=3000, random_state=42, dual="auto"),
    cv=5,
    method="isotonic"
)  [C seleccionado en val.csv entre {0.25, 0.5, 1.0, 2.0} -> C = 1.0]
    ↓
Salida: P(phishing) calibrada en [0, 1] -> models/svm_pipeline.joblib
```

---

## 3. Pipeline B — Deep Learning Secuencial (`scripts/train_bilstm.py`)

Tokenización léxica ligera mediante regex y vocabulario propio ajustado exclusivamente sobre `train.csv`:

```text
`email_text` de train.csv (19,083)
    ↓
[B1] Tokenización regex: re.compile(r"\b\w+\b").findall(raw_text.lower())[:max_seq_len]
    ↓
[B2] Construcción de vocabulario solo con train.csv:
     - Tokens especiales: {"<pad>": 0, "<unk>": 1}
     - Modelo Inicial: vocab_size=12,000, max_seq_len=100, embed=64, hidden=64, pooling=max
     - Modelo Optimizado v2: vocab_size=20,000, max_seq_len=256, embed=96, hidden=96, pooling=max_mean, label_smoothing=0.03
    ↓
[B3] Codificación y padding/truncado -> Tensor LongTensor [batch_size, max_seq_len]
    ↓
BiLSTMTextClassifier -> FC(64)+ReLU -> FC(2) / Temperature(0.4553)
    ↓
Softmax(dim=1)[:, 1] -> P(phishing) -> models/bilstm_classifier.pt
```

---

## 4. Pipeline C — Subpalabras `char_wb` & Señales Estructurales Limpias (`app/triage_engine.py` + `scripts/train_hybrid.py`)

El extractor determinista `extract_clean_structural_vector()` opera sobre el texto sin perder URLs, extensiones ni señales BEC:

1. **7 Señales IoC Limpias + `prob_char`**: `url_count`, `has_ip_url`, `has_suspicious_tld`, `has_typosquatting`, `has_dangerous_ext`, `urgency_hit_count` (léxico multilingüe ES/EN/PT/FR/DE limpio) y **`has_bec_signal`**, junto con `prob_char` (`TfidfVectorizer char_wb 3-5` + `LogisticRegression` calibrado Platt).
2. **Ablación Anti-Sesgo en `train_hybrid.py`**: Se demostró en `val.csv` que las 5 señales de formato (`char_len_log`, `word_count_log`, `uppercase_ratio`, `exclamation_count`, `html_tag_count`) capturan sesgo de fuente (`Enron` y `Ling` vienen pre-lowercased con `uppercase_ratio=0.0000`), por lo que quedan excluidas del vector final de **10 features** (`prob_svm`, `prob_char`, `prob_bilstm` + 7 señales limpias) que alimenta a `HybridExtraTrees`.

---

## 5. Preprocesamiento en Tiempo Real en el MVP (`app/triage_engine.py` + `app/email_gateway.py`)

Antes de invocar cualquiera de los 3 motores en `app/main.py`, `prepare_email_for_inference()` ejecuta:

1. **Validación fail-fast de longitudes**: `subject <= 500` caracteres, `body <= 50,000` caracteres.
2. **Saneamiento HTML**: Si detecta marcado HTML (`<[a-zA-Z][^>]*>`), aplica `strip_html_tags()` (basado en expresiones regulares y `html.unescape`, preservando las URLs de etiquetas `<a href="...">` y removiendo `<script>` / `<style>`).
3. **Validación mínima combinada**: Verifica que `f"{clean_subject} {clean_body}".strip()` tenga al menos `10` caracteres antes de ejecutar inferencia, aplicar `apply_contextual_guardrail()` y mapear la salida binaria (`0` ham / `1` phishing-fraude) a la política post-inferencia de 3 bandas de [ADR-002](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/adr/ADR-002-triaje-multiclase.md) (`BAJO < 0.35`, `MEDIO [0.35, 0.75)`, `ALTO >= 0.75`).

> [!NOTE]
> **Alcance Real de Pipelines Ejecutados (ADR-003 & Benchmark ES)**: Todo el entrenamiento y evaluación certificados operan 100% en CPU local (`CUDA=False`) mediante `build_spanish_train_corpus.py`, `prepare_dataset.py`, `train_baseline.py`, `train_bilstm.py` y `train_hybrid.py` (no existe pipeline activo de Colab/DistilBERT en ejecución local). En `data/eval_es_novafin.csv` (`N=60`), el Ensamble Híbrido 10f junto al guardrail contextual y `has_bec_signal` alcanza **`96.67%`** de exactitud (`100.00%` Recall con `0` FN BEC, `6.67%` FPR $\le 12.0\%$ y `0.9917` ROC-AUC).
