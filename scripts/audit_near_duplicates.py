#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Auditoría de Correos Similares (Near-Duplicates) y Prueba de Sensibilidad.

Calcula la similitud coseno TF-IDF entre data/test.csv y data/train.csv,
contabiliza los correos de test con similitud máxima >= 0.95 respecto a train (desagregado
por fuente) y ejecuta una prueba de sensibilidad recalculando Accuracy, F1-Macro, Recall,
Precision, FPR y ROC-AUC de los 3 modelos reales (Baseline SVM, BiLSTM Optimizado y Ensamble
Híbrido v2 10f) sobre el subconjunto de test.csv excluyendo near-duplicates (>= 0.95).

Exporta el reporte completo a reports/near_duplicate_audit.json.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.train_bilstm import load_bilstm_checkpoint  # noqa: E402
from scripts.train_hybrid import (  # noqa: E402
    predict_hybrid_components,
)

DEFAULT_SIMILARITY_THRESHOLD = 0.95
BINARY_THRESHOLD = 0.50
CHUNK_SIZE = 256


def get_default_paths() -> Dict[str, Path]:
    """Calcula rutas base relativas al directorio raíz del proyecto IA."""
    return {
        "train_csv": PROJECT_ROOT / "data" / "train.csv",
        "test_csv": PROJECT_ROOT / "data" / "test.csv",
        "svm_model": PROJECT_ROOT / "models" / "svm_pipeline.joblib",
        "bilstm_model": PROJECT_ROOT / "models" / "bilstm_classifier.pt",
        "hybrid_model": PROJECT_ROOT / "models" / "hybrid_ensemble.joblib",
        "output_json": PROJECT_ROOT / "reports" / "near_duplicate_audit.json",
    }


def parse_arguments() -> argparse.Namespace:
    """Configura argumentos CLI para la auditoría de near-duplicates."""
    defaults = get_default_paths()
    parser = argparse.ArgumentParser(
        description="Auditoría TF-IDF de correos similares (near-duplicates) entre train y test",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--train-path", type=str, default=str(defaults["train_csv"]))
    parser.add_argument("--test-path", type=str, default=str(defaults["test_csv"]))
    parser.add_argument("--svm-model-path", type=str, default=str(defaults["svm_model"]))
    parser.add_argument("--bilstm-model-path", type=str, default=str(defaults["bilstm_model"]))
    parser.add_argument("--hybrid-model-path", type=str, default=str(defaults["hybrid_model"]))
    parser.add_argument("--output-json", type=str, default=str(defaults["output_json"]))
    parser.add_argument("--threshold", type=float, default=DEFAULT_SIMILARITY_THRESHOLD)
    return parser.parse_args()


def _validate_inputs(required_paths: Sequence[Path], threshold: float) -> None:
    """Valida fail-fast existencia de archivos y rango del umbral de similitud."""
    if not (0.0 < threshold <= 1.0):
        raise ValueError(f"threshold debe estar en (0, 1], recibido: {threshold}")
    missing = [str(item) for item in required_paths if not item.exists()]
    if missing:
        raise FileNotFoundError(f"Artefactos requeridos ausentes: {missing}")


def compute_max_cosine_similarities(
    train_texts: Sequence[str],
    test_texts: Sequence[str],
    chunk_size: int = CHUNK_SIZE,
) -> np.ndarray:
    """Calcula la similitud coseno TF-IDF máxima de cada correo de test contra todo train."""
    if not train_texts or not test_texts:
        raise ValueError("train_texts y test_texts no pueden estar vacíos.")

    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=30000,
        sublinear_tf=True,
        strip_accents="unicode",
        norm="l2",
    )
    combined_texts = list(train_texts) + list(test_texts)
    vectorizer.fit(combined_texts)

    train_matrix = vectorizer.transform(train_texts)
    test_matrix = vectorizer.transform(test_texts)
    train_transposed = train_matrix.T.tocsr()

    test_count = test_matrix.shape[0]
    max_similarities = np.zeros(test_count, dtype=np.float64)

    for start_idx in range(0, test_count, chunk_size):
        end_idx = min(start_idx + chunk_size, test_count)
        similarity_block = test_matrix[start_idx:end_idx] @ train_transposed
        block_max = np.asarray(similarity_block.max(axis=1).toarray()).ravel()
        max_similarities[start_idx:end_idx] = block_max

    return np.clip(max_similarities, 0.0, 1.0)


def _summarize_near_duplicates_by_source(
    test_df: pd.DataFrame,
    max_similarities: np.ndarray,
    threshold: float,
) -> Dict[str, Any]:
    """Desagrega el conteo y porcentaje de near-duplicates (>= threshold) por fuente."""
    sources = test_df["source"].fillna("unknown").astype(str)
    near_dup_mask = max_similarities >= threshold
    by_source: Dict[str, Any] = {}

    for source_name in sorted(sources.unique()):
        source_mask = (sources == source_name).to_numpy()
        source_total = int(np.sum(source_mask))
        source_near_dups = int(np.sum(source_mask & near_dup_mask))
        source_sims = max_similarities[source_mask]
        by_source[source_name] = {
            "total_test_emails": source_total,
            "near_duplicate_count": source_near_dups,
            "near_duplicate_pct": round((source_near_dups / source_total) * 100.0, 4)
            if source_total > 0
            else 0.0,
            "max_similarity_p50": round(float(np.percentile(source_sims, 50)), 6),
            "max_similarity_p95": round(float(np.percentile(source_sims, 95)), 6),
            "max_similarity_max": round(float(np.max(source_sims)), 6),
        }

    return by_source


def _predict_three_models(
    test_texts: Sequence[str],
    svm_path: Path,
    bilstm_path: Path,
    hybrid_path: Path,
) -> Dict[str, np.ndarray]:
    """Carga los 3 modelos reales desde disco y predice probabilidades sobre test_texts."""
    svm_pipeline = joblib.load(svm_path)
    bilstm_model, bilstm_vocab, bilstm_max_seq_len, _ = load_bilstm_checkpoint(bilstm_path)
    hybrid_artifact = joblib.load(hybrid_path)

    prob_svm, prob_bilstm, prob_hybrid = predict_hybrid_components(
        texts=test_texts,
        svm_pipeline=svm_pipeline,
        bilstm_model=bilstm_model,
        bilstm_vocab=bilstm_vocab,
        bilstm_max_seq_len=bilstm_max_seq_len,
        hybrid_artifact=hybrid_artifact,
    )
    return {
        "baseline_linearsvc": prob_svm,
        "bilstm_optimized": prob_bilstm,
        "hybrid_ensemble": prob_hybrid,
    }


def _evaluate_subset_metrics(labels: np.ndarray, probs: np.ndarray) -> Dict[str, Any]:
    """Calcula métricas binarias y matriz de confusión sobre un subconjunto de test."""
    preds = (probs >= BINARY_THRESHOLD).astype(int)
    cm_array = confusion_matrix(labels, preds, labels=[0, 1])
    tn_val, fp_val, fn_val, tp_val = (int(cell) for cell in cm_array.ravel())
    fpr_val = fp_val / (fp_val + tn_val) if (fp_val + tn_val) > 0 else 0.0
    return {
        "accuracy": round(float(accuracy_score(labels, preds)), 6),
        "precision_phishing": round(float(precision_score(labels, preds, pos_label=1, zero_division=0)), 6),
        "recall_phishing": round(float(recall_score(labels, preds, pos_label=1, zero_division=0)), 6),
        "f1_macro": round(float(f1_score(labels, preds, average="macro", zero_division=0)), 6),
        "roc_auc": round(float(roc_auc_score(labels, probs)), 6),
        "fpr": round(float(fpr_val), 6),
        "confusion_matrix": {"tn": tn_val, "fp": fp_val, "fn": fn_val, "tp": tp_val},
    }


def _compute_deltas(full_metrics: Dict[str, Any], filtered_metrics: Dict[str, Any]) -> Dict[str, float]:
    """Calcula la variación (filtrado - completo) de las métricas principales."""
    metric_keys = ("accuracy", "f1_macro", "recall_phishing", "precision_phishing", "fpr", "roc_auc")
    return {
        key: round(float(filtered_metrics[key]) - float(full_metrics[key]), 6)
        for key in metric_keys
    }


def run_near_duplicate_audit(
    train_path: Path,
    test_path: Path,
    svm_path: Path,
    bilstm_path: Path,
    hybrid_path: Path,
    threshold: float = DEFAULT_SIMILARITY_THRESHOLD,
) -> Dict[str, Any]:
    """Ejecuta auditoría de near-duplicates TF-IDF y prueba de sensibilidad de los 3 modelos."""
    _validate_inputs((train_path, test_path, svm_path, bilstm_path, hybrid_path), threshold)

    audit_start = time.perf_counter()
    train_df = pd.read_csv(train_path)
    test_df = pd.read_csv(test_path)

    train_texts = train_df["email_text"].fillna("").astype(str).tolist()
    test_texts = test_df["email_text"].fillna("").astype(str).tolist()
    test_labels = test_df["label"].astype(int).to_numpy()

    max_similarities = compute_max_cosine_similarities(train_texts, test_texts)
    near_dup_mask = max_similarities >= threshold
    keep_mask = ~near_dup_mask

    near_dup_count = int(np.sum(near_dup_mask))
    kept_count = int(np.sum(keep_mask))
    total_test = int(len(test_labels))

    by_source = _summarize_near_duplicates_by_source(test_df, max_similarities, threshold)
    probs_map = _predict_three_models(test_texts, svm_path, bilstm_path, hybrid_path)

    sensitivity_models: Dict[str, Any] = {}
    for model_key, probs in probs_map.items():
        full_metrics = _evaluate_subset_metrics(test_labels, probs)
        filtered_metrics = _evaluate_subset_metrics(test_labels[keep_mask], probs[keep_mask])
        sensitivity_models[model_key] = {
            "full_test": full_metrics,
            "excluding_near_duplicates": filtered_metrics,
            "delta_filtered_minus_full": _compute_deltas(full_metrics, filtered_metrics),
        }

    elapsed_seconds = round(time.perf_counter() - audit_start, 4)
    return {
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "train_source": "data/train.csv",
            "test_source": "data/test.csv",
            "train_samples": int(len(train_texts)),
            "test_samples": total_test,
            "similarity_metric": "tfidf_cosine_max_vs_train",
            "tfidf_config": {
                "ngram_range": [1, 2],
                "max_features": 30000,
                "sublinear_tf": True,
                "strip_accents": "unicode",
                "norm": "l2",
            },
            "similarity_threshold": threshold,
            "binary_classification_threshold": BINARY_THRESHOLD,
            "elapsed_seconds": elapsed_seconds,
        },
        "near_duplicate_summary": {
            "threshold": threshold,
            "total_test_emails": total_test,
            "near_duplicate_count": near_dup_count,
            "near_duplicate_pct": round((near_dup_count / total_test) * 100.0, 4),
            "clean_retained_count": kept_count,
            "clean_retained_pct": round((kept_count / total_test) * 100.0, 4),
            "clean_retained_class_distribution": {
                "ham_0": int(np.sum(test_labels[keep_mask] == 0)),
                "phishing_1": int(np.sum(test_labels[keep_mask] == 1)),
            },
            "near_duplicate_class_distribution": {
                "ham_0": int(np.sum(test_labels[near_dup_mask] == 0)),
                "phishing_1": int(np.sum(test_labels[near_dup_mask] == 1)),
            },
            "similarity_distribution_all_test": {
                "mean": round(float(np.mean(max_similarities)), 6),
                "p50": round(float(np.percentile(max_similarities, 50)), 6),
                "p90": round(float(np.percentile(max_similarities, 90)), 6),
                "p95": round(float(np.percentile(max_similarities, 95)), 6),
                "p99": round(float(np.percentile(max_similarities, 99)), 6),
                "max": round(float(np.max(max_similarities)), 6),
                "count_ge_090": int(np.sum(max_similarities >= 0.90)),
                "count_ge_095": near_dup_count,
                "count_ge_099": int(np.sum(max_similarities >= 0.99)),
            },
            "by_source": by_source,
        },
        "sensitivity_analysis": {
            "description": (
                f"Re-evaluación de los 3 modelos reales sobre test.csv excluyendo "
                f"{near_dup_count} correos con similitud coseno TF-IDF >= {threshold:.2f} "
                f"respecto a train.csv (N_filtrado = {kept_count})."
            ),
            "models": sensitivity_models,
        },
    }


def main() -> None:
    """Ejecuta la auditoría de near-duplicates y exporta reports/near_duplicate_audit.json."""
    args = parse_arguments()
    output_path = Path(args.output_json).resolve()

    print("\n" + "=" * 92)
    print(f"AUDITORÍA DE CORREOS SIMILARES (NEAR-DUPLICATES TF-IDF >= {args.threshold:.2f})")
    print("=" * 92)

    report = run_near_duplicate_audit(
        train_path=Path(args.train_path).resolve(),
        test_path=Path(args.test_path).resolve(),
        svm_path=Path(args.svm_model_path).resolve(),
        bilstm_path=Path(args.bilstm_model_path).resolve(),
        hybrid_path=Path(args.hybrid_model_path).resolve(),
        threshold=args.threshold,
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, ensure_ascii=False)
    print(f"[JSON] Reporte guardado en: {output_path}\n")

    summary = report["near_duplicate_summary"]
    print(
        f"  Near-duplicates (>= {args.threshold:.2f}): {summary['near_duplicate_count']} / "
        f"{summary['total_test_emails']} ({summary['near_duplicate_pct']:.2f}%) | "
        f"Retenidos limpios: {summary['clean_retained_count']} ({summary['clean_retained_pct']:.2f}%)"
    )
    for src, src_data in summary["by_source"].items():
        print(
            f"    - {src:<16}: {src_data['near_duplicate_count']:>4} / "
            f"{src_data['total_test_emails']:<4} ({src_data['near_duplicate_pct']:>5.2f}%)"
        )
    print("\n  Prueba de Sensibilidad (Test Completo vs. Excluyendo Near-Duplicates >= 0.95):")
    for model_key, model_data in report["sensitivity_analysis"]["models"].items():
        full_m = model_data["full_test"]
        filt_m = model_data["excluding_near_duplicates"]
        delta_m = model_data["delta_filtered_minus_full"]
        print(
            f"    - {model_key:<20} | F1-Macro: {full_m['f1_macro']*100:.2f}% -> {filt_m['f1_macro']*100:.2f}% "
            f"({delta_m['f1_macro']*100:+.2f} pp) | Recall: {full_m['recall_phishing']*100:.2f}% -> "
            f"{filt_m['recall_phishing']*100:.2f}% | FPR: {full_m['fpr']*100:.2f}% -> {filt_m['fpr']*100:.2f}% | "
            f"AUC: {full_m['roc_auc']:.4f} -> {filt_m['roc_auc']:.4f}"
        )
    print("=" * 92 + "\n")


if __name__ == "__main__":
    main()
