"""Script de consolidación, limpieza y partición estratificada del corpus de phishing.

Implementa la curaduría Variante 3A + 3B:
  - Variante 3A (Purga de spam comercial): descarta label == 1 de Enron.csv y SpamAssasin.csv,
    conservando únicamente sus registros ham (label == 0).
  - Variante 3B (Ampliación pura de phishing/fraude): incorpora Nazario.csv (label == 1)
    y Nigerian_Fraud.csv (label == 1) junto con todo el ham limpio, documentando el desbalance
    para entrenamiento con class_weight='balanced'.
  - Limpieza y deduplicación normalizada pre-split:
      1. Eliminación de textos nulos o vacíos.
      2. Eliminación de textos con longitud < 10 caracteres.
      3. Deduplicación por texto exacto.
      4. Deduplicación por texto normalizado antes del split.
  - Partición estratificada 70% Train / 15% Val / 15% Test por (source, label), seed=42.
  - Exportación de auditoría completa en reports/dataset_audit.json.
"""

import json
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")

RANDOM_STATE = 42
MIN_TEXT_LENGTH = 10
TRAIN_RATIO = 0.70
VAL_RATIO = 0.15
TEST_RATIO = 0.15

FILE_CONFIGS: List[Dict[str, Any]] = [
    {
        "filename": "Nazario.csv",
        "source": "nazario",
        "expected_label": 1,
        "keep_only_label": 1,
    },
    {
        "filename": "Nigerian_Fraud.csv",
        "source": "nigerian_fraud",
        "expected_label": 1,
        "keep_only_label": 1,
    },
    {
        "filename": "SpamAssasin.csv",
        "source": "spamassassin",
        "expected_label": None,
        "keep_only_label": 0,
    },
    {
        "filename": "Enron.csv",
        "source": "enron",
        "expected_label": None,
        "keep_only_label": 0,
    },
    {
        "filename": "Ling.csv",
        "source": "ling",
        "expected_label": None,
        "keep_only_label": 0,
    },
]

ES_TRAIN_FILENAME = "novafin_es_train.csv"
EVAL_ES_FILENAME = "eval_es_novafin.csv"
ES_TRAIN_RATIO = 0.80

LABEL_STRING_MAP: Dict[str, int] = {
    "0": 0,
    "1": 1,
    "ham": 0,
    "spam": 1,
    "legit": 0,
    "legitimate": 0,
    "safe": 0,
    "normal": 0,
    "phish": 1,
    "phishing": 1,
    "malicious": 1,
    "fraud": 1,
}


def normalize_text(text: str) -> str:
    """Normaliza espacios y capitalización para deduplicación y detección de fuga."""
    return re.sub(r"\s+", " ", str(text).lower().strip())


def find_text_column(frame: pd.DataFrame) -> str:
    """Detecta la columna más adecuada para el cuerpo del correo."""
    if frame.empty:
        raise ValueError("El DataFrame está vacío; no se puede detectar columna de texto.")

    candidate_cols = [
        "body", "text", "email_text", "content", "mail",
        "message", "Body", "Text", "CONTENT",
    ]
    for column_name in candidate_cols:
        if column_name in frame.columns:
            return column_name

    string_cols = [col for col in frame.columns if frame[col].dtype == object]
    if not string_cols:
        raise ValueError(f"No se pudo identificar columna de texto entre {frame.columns.tolist()}")

    return max(string_cols, key=lambda col: frame[col].dropna().astype(str).str.len().mean())


def find_label_column(frame: pd.DataFrame) -> Optional[str]:
    """Detecta la columna de etiqueta si existe en el CSV."""
    candidate_cols = [
        "label", "Label", "class", "Class", "target",
        "Target", "is_phishing", "Category", "category",
    ]
    for column_name in candidate_cols:
        if column_name in frame.columns:
            return column_name
    return None


def normalize_labels(series: pd.Series) -> pd.Series:
    """Convierte etiquetas numéricas o textuales a enteros binarios {0, 1}."""
    if pd.api.types.is_numeric_dtype(series):
        return series.astype(int)

    mapped = series.astype(str).str.strip().str.lower().map(LABEL_STRING_MAP)
    if mapped.isna().any():
        unknown_values = series[mapped.isna()].unique().tolist()
        raise ValueError(f"Etiquetas desconocidas encontradas: {unknown_values}")
    return mapped.astype(int)


def _read_csv_with_fallback(filepath: str) -> pd.DataFrame:
    """Lee un CSV en UTF-8 con respaldo en latin-1."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"El archivo requerido no existe: {filepath}")

    try:
        return pd.read_csv(filepath, low_memory=False, on_bad_lines="skip")
    except UnicodeDecodeError:
        return pd.read_csv(filepath, encoding="latin-1", low_memory=False, on_bad_lines="skip")


def _build_combined_email_text(frame: pd.DataFrame, text_col: str) -> pd.Series:
    """Combina subject y cuerpo cuando ambos existen como columnas separadas."""
    subject_candidates = ["subject", "Subject", "SUBJECT"]
    subject_col = next(
        (col for col in subject_candidates if col in frame.columns and col != text_col),
        None,
    )
    if not subject_col:
        return frame[text_col].fillna("").astype(str)

    subject_part = frame[subject_col].fillna("").astype(str)
    body_part = frame[text_col].fillna("").astype(str)
    return subject_part + " \n\n " + body_part


def _resolve_labels(
    frame: pd.DataFrame,
    source_name: str,
    expected_label: Optional[int],
) -> pd.Series:
    """Extrae y valida la columna de etiquetas de la fuente."""
    label_col = find_label_column(frame)
    if label_col is None:
        if expected_label is None:
            raise ValueError(f"{source_name} no contiene columna de etiquetas y no tiene expected_label.")
        return pd.Series([expected_label] * len(frame), index=frame.index, dtype=int)

    labels = normalize_labels(frame[label_col])
    if expected_label is not None and not (labels == expected_label).all():
        unexpected = labels[labels != expected_label].value_counts().to_dict()
        raise ValueError(f"{source_name} contiene etiquetas inesperadas: {unexpected}")
    return labels


def load_and_filter_source(config: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Carga una fuente cruda, registra su conteo y aplica filtro de Variante 3A/3B."""
    filename = config["filename"]
    source_name = config["source"]
    keep_only_label = config["keep_only_label"]
    filepath = os.path.join(DATA_DIR, filename)

    raw_frame = _read_csv_with_fallback(filepath)
    text_col = find_text_column(raw_frame)
    combined_text = _build_combined_email_text(raw_frame, text_col)
    labels = _resolve_labels(raw_frame, source_name, config["expected_label"])

    standardized = pd.DataFrame({
        "email_text": combined_text,
        "label": labels,
        "source": source_name,
    })

    raw_counts = {str(key): int(val) for key, val in standardized["label"].value_counts().sort_index().items()}
    raw_audit = {
        "filename": filename,
        "source": source_name,
        "columns": raw_frame.columns.tolist(),
        "raw_rows": int(len(standardized)),
        "raw_label_counts": raw_counts,
    }

    filtered = standardized[standardized["label"] == keep_only_label].copy()
    discarded_count = int(len(standardized) - len(filtered))
    raw_audit["kept_rows_post_filter"] = int(len(filtered))
    raw_audit["discarded_by_label_filter"] = discarded_count

    print(
        f"[{source_name}] Crudo: {len(standardized):,} | "
        f"Labels: {raw_counts} | Descartados filtro: {discarded_count:,} | "
        f"Conservados: {len(filtered):,}"
    )
    return filtered, raw_audit


def clean_and_deduplicate(combined_df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Limpia vacíos, textos cortos y deduplica exacta y normalizadamente pre-split."""
    if combined_df.empty:
        raise ValueError("El DataFrame combinado está vacío antes de la limpieza.")

    working = combined_df.copy()
    working["email_text"] = working["email_text"].astype(str).str.strip()

    after_empty = working[working["email_text"] != ""].copy()
    empty_dropped = int(len(working) - len(after_empty))

    after_short = after_empty[after_empty["email_text"].str.len() >= MIN_TEXT_LENGTH].copy()
    short_dropped = int(len(after_empty) - len(after_short))

    after_exact = after_short.drop_duplicates(subset=["email_text"], keep="first").copy()
    exact_dups_dropped = int(len(after_short) - len(after_exact))

    after_exact["normalized_text"] = after_exact["email_text"].map(normalize_text)
    after_norm = after_exact.drop_duplicates(subset=["normalized_text"], keep="first").copy()
    norm_dups_dropped = int(len(after_exact) - len(after_norm))

    clean_df = after_norm[["email_text", "label", "source"]].reset_index(drop=True)
    cascade = {
        "post_3a_rows": int(len(working)),
        "empty_or_null_dropped": empty_dropped,
        "short_under_10_chars_dropped": short_dropped,
        "exact_duplicates_dropped": exact_dups_dropped,
        "normalized_duplicates_dropped": norm_dups_dropped,
        "final_clean_rows": int(len(clean_df)),
    }
    return clean_df, cascade


def stratified_split_by_source_label(
    clean_df: pd.DataFrame,
    train_ratio: float = TRAIN_RATIO,
    val_ratio: float = VAL_RATIO,
    seed: int = RANDOM_STATE,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Divide el corpus en 70/15/15 estratificando exactamente por (source, label)."""
    if clean_df.empty:
        raise ValueError("No se puede particionar un DataFrame vacío.")
    if train_ratio + val_ratio >= 1.0:
        raise ValueError("train_ratio + val_ratio debe ser menor a 1.0.")

    rng = np.random.RandomState(seed)
    train_indices: List[int] = []
    val_indices: List[int] = []
    test_indices: List[int] = []

    for _, group in clean_df.groupby(["source", "label"], sort=True):
        indices = group.index.to_numpy().copy()
        rng.shuffle(indices)

        total_group = len(indices)
        n_train = int(total_group * train_ratio)
        n_val = int(total_group * val_ratio)

        train_indices.extend(indices[:n_train].tolist())
        val_indices.extend(indices[n_train:n_train + n_val].tolist())
        test_indices.extend(indices[n_train + n_val:].tolist())

    train_df = clean_df.loc[train_indices].sample(frac=1.0, random_state=seed).reset_index(drop=True)
    val_df = clean_df.loc[val_indices].sample(frac=1.0, random_state=seed).reset_index(drop=True)
    test_df = clean_df.loc[test_indices].sample(frac=1.0, random_state=seed).reset_index(drop=True)
    return train_df, val_df, test_df


def summarize_split(frame: pd.DataFrame) -> Dict[str, Any]:
    """Calcula estadísticas de etiquetas y cruce (source, label) para un split."""
    total = int(len(frame))
    counts = frame["label"].value_counts().to_dict()
    ham_count = int(counts.get(0, 0))
    phish_count = int(counts.get(1, 0))
    positive_ratio = round((phish_count / total), 6) if total > 0 else 0.0

    by_source_label: Dict[str, Dict[str, int]] = {}
    grouped = frame.groupby(["source", "label"]).size()
    for (source_name, label_val), row_count in grouped.items():
        if source_name not in by_source_label:
            by_source_label[source_name] = {}
        by_source_label[source_name][str(int(label_val))] = int(row_count)

    return {
        "total": total,
        "label_counts": {"0": ham_count, "1": phish_count},
        "positive_ratio": positive_ratio,
        "by_source_label": by_source_label,
    }


def split_spanish_train_corpus(
    es_train_path: str,
    eval_es_path: str,
    zenodo_norms: set[str],
    seed: int = RANDOM_STATE,
) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """Carga novafin_es_train.csv, verifica cero fuga y lo divide 80% Train / 20% Val."""
    es_df = _read_csv_with_fallback(es_train_path)[["email_text", "label", "source", "scenario"]].copy()
    eval_df = _read_csv_with_fallback(eval_es_path)
    eval_norms = set(eval_df["email_text"].astype(str).map(normalize_text))

    es_norms = set(es_df["email_text"].astype(str).map(normalize_text))
    if es_norms & eval_norms:
        raise AssertionError("Fuga detectada entre novafin_es_train.csv y eval_es_novafin.csv.")

    es_df["_norm"] = es_df["email_text"].astype(str).map(normalize_text)
    es_df = es_df[~es_df["_norm"].isin(zenodo_norms)].drop(columns=["_norm"]).reset_index(drop=True)

    rng = np.random.RandomState(seed)
    tr_idx: List[int] = []
    va_idx: List[int] = []
    for _, grp in es_df.groupby(["scenario", "label"], sort=True):
        idx_arr = grp.index.to_numpy().copy()
        rng.shuffle(idx_arr)
        n_tr = int(round(len(idx_arr) * ES_TRAIN_RATIO))
        tr_idx.extend(idx_arr[:n_tr].tolist())
        va_idx.extend(idx_arr[n_tr:].tolist())

    es_train = es_df.loc[tr_idx, ["email_text", "label", "source"]].reset_index(drop=True)
    es_val = es_df.loc[va_idx, ["email_text", "label", "source"]].reset_index(drop=True)
    es_audit = {
        "total_rows": int(len(es_df)),
        "train_injected": int(len(es_train)),
        "val_injected": int(len(es_val)),
        "test_injected": 0,
        "train_label_counts": {str(k): int(v) for k, v in es_train["label"].value_counts().sort_index().items()},
        "val_label_counts": {str(k): int(v) for k, v in es_val["label"].value_counts().sort_index().items()},
    }
    return es_train, es_val, es_audit


def verify_split_integrity(
    train_df: pd.DataFrame,
    val_df: pd.DataFrame,
    test_df: pd.DataFrame,
    eval_es_df: Optional[pd.DataFrame] = None,
) -> Dict[str, Any]:
    """Verifica 0 solapamiento normalizado, 0 spam 3A y 0 sintéticos en test.csv."""
    train_norm = set(train_df["email_text"].map(normalize_text))
    val_norm = set(val_df["email_text"].map(normalize_text))
    test_norm = set(test_df["email_text"].map(normalize_text))
    eval_norm = set(eval_es_df["email_text"].astype(str).map(normalize_text)) if eval_es_df is not None else set()

    overlaps = {
        "train_val": int(len(train_norm & val_norm)),
        "train_test": int(len(train_norm & test_norm)),
        "val_test": int(len(val_norm & test_norm)),
        "train_eval_es": int(len(train_norm & eval_norm)),
        "val_eval_es": int(len(val_norm & eval_norm)),
        "test_eval_es": int(len(test_norm & eval_norm)),
    }

    forbidden_sources = {"enron", "spamassassin", "spamassasin", "ling"}
    bad_spam_count = 0
    total_positives = 0
    for split_df in (train_df, val_df, test_df):
        bad_mask = split_df["source"].str.lower().isin(forbidden_sources) & (split_df["label"] == 1)
        bad_spam_count += int(bad_mask.sum())
        total_positives += int((split_df["label"] == 1).sum())

    synthetic_in_test = int((test_df["source"].str.lower() == "novafin_es_train").sum())

    all_passed = (
        all(val == 0 for val in overlaps.values())
        and bad_spam_count == 0
        and synthetic_in_test == 0
        and total_positives >= 4000
    )

    if not all_passed:
        raise AssertionError(
            f"Fallo de integridad: overlaps={overlaps}, bad_spam={bad_spam_count}, "
            f"synthetic_in_test={synthetic_in_test}, total_positives={total_positives}"
        )

    return {
        "normalized_overlaps": overlaps,
        "enron_spamassassin_ling_label_1_count": bad_spam_count,
        "synthetic_in_test_count": synthetic_in_test,
        "total_positives_label_1": total_positives,
        "all_checks_passed": True,
    }


def save_outputs_and_audit(
    clean_df: pd.DataFrame,
    train_df: pd.DataFrame,
    val_df: pd.DataFrame,
    test_df: pd.DataFrame,
    audit_payload: Dict[str, Any],
) -> None:
    """Persiste los CSV curados/particionados y el archivo JSON de auditoría."""
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(REPORTS_DIR, exist_ok=True)

    outputs = {
        "phishing_dataset_clean.csv": clean_df,
        "train.csv": train_df,
        "val.csv": val_df,
        "test.csv": test_df,
    }
    for filename, frame in outputs.items():
        target_path = os.path.join(DATA_DIR, filename)
        frame.to_csv(target_path, index=False, encoding="utf-8")
        size_mb = os.path.getsize(target_path) / (1024 * 1024)
        print(f"[GUARDADO] {target_path} ({len(frame):,} filas, {size_mb:.2f} MB)")

    audit_path = os.path.join(REPORTS_DIR, "dataset_audit.json")
    with open(audit_path, "w", encoding="utf-8") as audit_file:
        json.dump(audit_payload, audit_file, indent=2, ensure_ascii=False)
    print(f"[AUDITORÍA] {audit_path}")


def main() -> None:
    """Orquesta la curaduría 3A+3B, limpieza, deduplicación, split y auditoría."""
    print("=" * 72)
    print("FASE 1 (Variante 3A + 3B): Curaduría Sin Spam y Ampliación Zenodo")
    print("=" * 72)

    filtered_frames: List[pd.DataFrame] = []
    raw_sources_audit: Dict[str, Any] = {}

    for config in FILE_CONFIGS:
        try:
            sub_frame, source_audit = load_and_filter_source(config)
            filtered_frames.append(sub_frame)
            raw_sources_audit[config["filename"]] = source_audit
        except (FileNotFoundError, ValueError) as error:
            print(f"[ERROR] Falló procesamiento de {config['filename']}: {error}")
            sys.exit(1)

    combined_post_filter = pd.concat(filtered_frames, ignore_index=True)
    enron_discarded = raw_sources_audit["Enron.csv"]["discarded_by_label_filter"]
    sa_discarded = raw_sources_audit["SpamAssasin.csv"]["discarded_by_label_filter"]
    ling_discarded = raw_sources_audit["Ling.csv"]["discarded_by_label_filter"]
    variant_3a_audit = {
        "enron_spam_discarded": int(enron_discarded),
        "spamassassin_spam_discarded": int(sa_discarded),
        "ling_spam_discarded": int(ling_discarded),
        "total_spam_discarded": int(enron_discarded + sa_discarded + ling_discarded),
        "post_3a_rows": int(len(combined_post_filter)),
    }

    clean_df, cleaning_cascade = clean_and_deduplicate(combined_post_filter)
    print("\n[LIMPIEZA Y DEDUPLICACIÓN PRE-SPLIT]")
    for step_name, step_count in cleaning_cascade.items():
        print(f"  - {step_name}: {step_count:,}")

    train_z, val_z, test_df = stratified_split_by_source_label(clean_df)
    zenodo_norms = set(clean_df["email_text"].map(normalize_text))
    es_train_path = os.path.join(DATA_DIR, ES_TRAIN_FILENAME)
    eval_es_path = os.path.join(DATA_DIR, EVAL_ES_FILENAME)
    es_train_df, es_val_df, es_audit = split_spanish_train_corpus(
        es_train_path=es_train_path,
        eval_es_path=eval_es_path,
        zenodo_norms=zenodo_norms,
        seed=RANDOM_STATE,
    )
    train_df = pd.concat([train_z, es_train_df], ignore_index=True).sample(
        frac=1.0, random_state=RANDOM_STATE
    ).reset_index(drop=True)
    val_df = pd.concat([val_z, es_val_df], ignore_index=True).sample(
        frac=1.0, random_state=RANDOM_STATE
    ).reset_index(drop=True)

    eval_es_df = _read_csv_with_fallback(eval_es_path)
    verification = verify_split_integrity(train_df, val_df, test_df, eval_es_df=eval_es_df)

    audit_payload: Dict[str, Any] = {
        "metadata": {
            "variant": "3A_no_commercial_spam_with_ling_3B_nigerian_fraud_plus_es_train",
            "doi": "10.5281/zenodo.8339691",
            "random_state": RANDOM_STATE,
            "split_ratios": {
                "zenodo_train": TRAIN_RATIO,
                "zenodo_val": VAL_RATIO,
                "zenodo_test": TEST_RATIO,
                "es_train": ES_TRAIN_RATIO,
                "es_val": round(1.0 - ES_TRAIN_RATIO, 2),
                "es_test": 0.0,
            },
            "stratify_by": ["source", "label"],
            "imbalance_policy": "preserve_all_clean_ham_and_use_class_weight_balanced",
            "normalization_regex": r"re.sub(r'\s+', ' ', text.lower().strip())",
        },
        "raw_sources": raw_sources_audit,
        "variant_3a_filter": variant_3a_audit,
        "cleaning_cascade": cleaning_cascade,
        "novafin_es_train_injection": es_audit,
        "splits": {
            "clean": summarize_split(clean_df),
            "train": summarize_split(train_df),
            "val": summarize_split(val_df),
            "test": summarize_split(test_df),
        },
        "verification": verification,
    }

    save_outputs_and_audit(clean_df, train_df, val_df, test_df, audit_payload)
    print("\n[VERIFICACIÓN RDD]")
    print(f"  - Overlaps normalizados: {verification['normalized_overlaps']}")
    print(f"  - Spam Enron/SA/Ling label=1: {verification['enron_spamassassin_ling_label_1_count']}")
    print(f"  - Sintéticos en test.csv: {verification['synthetic_in_test_count']}")
    print(f"  - Total positivos (label=1): {verification['total_positives_label_1']:,}")
    print("=" * 72)


if __name__ == "__main__":
    main()
