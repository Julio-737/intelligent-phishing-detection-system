#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Entrenamiento, seleccion de hiperparametros en validacion y evaluacion del modelo Baseline.

Pipeline:
  TfidfVectorizer(ngram_range=(1, 2), max_features=10000, sublinear_tf=True,
                  strip_accents="unicode", stop_words="english")
  + CalibratedClassifierCV(
        LinearSVC(C=best_c, class_weight="balanced", max_iter=3000, random_state=42),
        cv=5,
        method="isotonic",
    )

Reglas de rigor experimental:
  - La busqueda de C en [0.25, 0.5, 1.0, 2.0] se realiza exclusivamente sobre data/val.csv.
  - data/test.csv se evalua una sola vez al final con el mejor C seleccionado.
  - Todas las metricas, tablas y graficos se calculan dinamicamente sin valores fijos.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import sklearn
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

DEFAULT_C_GRID: Tuple[float, ...] = (0.25, 0.5, 1.0, 2.0)


def get_default_paths() -> Dict[str, Path]:
    """Calcula rutas base relativas al directorio raiz del proyecto IA."""
    project_root = Path(__file__).resolve().parent.parent
    return {
        "project_root": project_root,
        "train_csv": project_root / "data" / "train.csv",
        "val_csv": project_root / "data" / "val.csv",
        "test_csv": project_root / "data" / "test.csv",
        "model_output": project_root / "models" / "svm_pipeline.joblib",
        "cm_figure": project_root / "figures" / "confusion_matrix_svm.png",
        "roc_figure": project_root / "figures" / "roc_curve_svm.png",
        "metrics_json": project_root / "reports" / "baseline_metrics.json",
    }


def parse_arguments() -> argparse.Namespace:
    """Configura argumentos CLI para ejecucion reproducible del baseline."""
    defaults = get_default_paths()
    parser = argparse.ArgumentParser(
        description="Entrenamiento y evaluacion del Baseline TF-IDF + Calibrated LinearSVC",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--train-path", type=str, default=str(defaults["train_csv"]))
    parser.add_argument("--val-path", type=str, default=str(defaults["val_csv"]))
    parser.add_argument("--test-path", type=str, default=str(defaults["test_csv"]))
    parser.add_argument("--model-output", type=str, default=str(defaults["model_output"]))
    parser.add_argument("--cm-figure", type=str, default=str(defaults["cm_figure"]))
    parser.add_argument("--roc-figure", type=str, default=str(defaults["roc_figure"]))
    parser.add_argument("--metrics-json", type=str, default=str(defaults["metrics_json"]))
    parser.add_argument("--max-features", type=int, default=10000)
    parser.add_argument("--max-iter", type=int, default=3000)
    parser.add_argument("--c-grid", type=float, nargs="+", default=list(DEFAULT_C_GRID))
    parser.add_argument("--random-state", type=int, default=42)
    return parser.parse_args()


def load_dataset_split(file_path: Path, split_name: str) -> Tuple[List[str], np.ndarray]:
    """Carga y valida un split CSV verificando columnas de texto y etiqueta binaria."""
    if not file_path.exists():
        raise FileNotFoundError(f"No se encontro el archivo de {split_name}: {file_path}")

    frame = pd.read_csv(file_path)
    if frame.empty:
        raise ValueError(f"El split de {split_name} esta vacio: {file_path}")

    text_col = next((col for col in ("email_text", "text", "body", "content") if col in frame.columns), None)
    if text_col is None:
        raise KeyError(f"Columna de texto ausente en {file_path}. Disponibles: {list(frame.columns)}")

    label_col = next((col for col in ("label", "Category", "target", "class") if col in frame.columns), None)
    if label_col is None:
        raise KeyError(f"Columna de etiqueta ausente en {file_path}. Disponibles: {list(frame.columns)}")

    cleaned = frame.dropna(subset=[label_col]).copy()
    texts = cleaned[text_col].fillna("").astype(str).tolist()
    labels = cleaned[label_col].astype(int).to_numpy()

    total_rows = len(labels)
    phishing_count = int(np.sum(labels == 1))
    legit_count = int(np.sum(labels == 0))
    phish_pct = (phishing_count / total_rows) * 100.0 if total_rows > 0 else 0.0
    print(
        f"[DATA] {split_name:<10} | Total: {total_rows:,} | "
        f"Legitimo (0): {legit_count:,} | Phishing (1): {phishing_count:,} ({phish_pct:.2f}%)"
    )
    return texts, labels


def build_baseline_pipeline(
    c_value: float = 1.0,
    max_features: int = 10000,
    max_iter: int = 3000,
    random_state: int = 42,
) -> Pipeline:
    """Construye el Pipeline TF-IDF + CalibratedClassifierCV(LinearSVC)."""
    if c_value <= 0:
        raise ValueError(f"El hiperparametro C debe ser positivo; recibido {c_value}")
    if max_features <= 0:
        raise ValueError(f"max_features debe ser positivo; recibido {max_features}")

    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=max_features,
        sublinear_tf=True,
        strip_accents="unicode",
        stop_words="english",
    )
    base_svc = LinearSVC(
        C=c_value,
        class_weight="balanced",
        max_iter=max_iter,
        random_state=random_state,
        dual="auto",
    )
    calibrated_clf = CalibratedClassifierCV(
        estimator=base_svc,
        cv=5,
        method="isotonic",
    )
    return Pipeline([("tfidf", vectorizer), ("classifier", calibrated_clf)])


def compute_classification_metrics(
    y_true: np.ndarray,
    y_proba: np.ndarray,
    threshold: float = 0.5,
) -> Tuple[Dict[str, float], Dict[str, int]]:
    """Calcula metricas de clasificacion binaria y matriz de confusion dinamicamente."""
    if len(y_true) == 0 or len(y_true) != len(y_proba):
        raise ValueError("y_true y y_proba deben tener la misma longitud no nula.")

    y_pred = (y_proba >= threshold).astype(int)
    cm_array = confusion_matrix(y_true, y_pred, labels=[0, 1])
    tn_count, fp_count, fn_count, tp_count = (int(cell_count) for cell_count in cm_array.ravel())

    fpr_value = fp_count / (fp_count + tn_count) if (fp_count + tn_count) > 0 else 0.0
    fnr_value = fn_count / (fn_count + tp_count) if (fn_count + tp_count) > 0 else 0.0
    tnr_value = tn_count / (tn_count + fp_count) if (tn_count + fp_count) > 0 else 0.0

    metrics = {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 6),
        "precision_class_0_legitimate": round(float(precision_score(y_true, y_pred, pos_label=0, zero_division=0)), 6),
        "precision_class_1_phishing": round(float(precision_score(y_true, y_pred, pos_label=1, zero_division=0)), 6),
        "precision_macro": round(float(precision_score(y_true, y_pred, average="macro", zero_division=0)), 6),
        "precision_weighted": round(float(precision_score(y_true, y_pred, average="weighted", zero_division=0)), 6),
        "recall_class_0_legitimate": round(float(recall_score(y_true, y_pred, pos_label=0, zero_division=0)), 6),
        "recall_class_1_phishing": round(float(recall_score(y_true, y_pred, pos_label=1, zero_division=0)), 6),
        "recall_macro": round(float(recall_score(y_true, y_pred, average="macro", zero_division=0)), 6),
        "recall_weighted": round(float(recall_score(y_true, y_pred, average="weighted", zero_division=0)), 6),
        "f1_class_0_legitimate": round(float(f1_score(y_true, y_pred, pos_label=0, zero_division=0)), 6),
        "f1_class_1_phishing": round(float(f1_score(y_true, y_pred, pos_label=1, zero_division=0)), 6),
        "f1_macro": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 6),
        "f1_weighted": round(float(f1_score(y_true, y_pred, average="weighted", zero_division=0)), 6),
        "false_positive_rate_fpr": round(float(fpr_value), 6),
        "false_negative_rate_fnr": round(float(fnr_value), 6),
        "true_negative_rate_specificity": round(float(tnr_value), 6),
        "roc_auc": round(float(roc_auc_score(y_true, y_proba)), 6),
    }
    cm_dict = {"tn": tn_count, "fp": fp_count, "fn": fn_count, "tp": tp_count}
    return metrics, cm_dict


def select_best_c_on_validation(
    train_texts: List[str],
    train_labels: np.ndarray,
    val_texts: List[str],
    val_labels: np.ndarray,
    c_grid: Sequence[float],
    max_features: int,
    max_iter: int,
    random_state: int,
) -> Tuple[float, List[Dict[str, Any]], float]:
    """Evalua cada valor de C en data/val.csv y retorna el mejor C y su tabla."""
    if not c_grid:
        raise ValueError("c_grid no puede estar vacio.")

    search_results: List[Dict[str, Any]] = []
    search_start = time.perf_counter()

    for c_value in c_grid:
        candidate_pipeline = build_baseline_pipeline(
            c_value=float(c_value),
            max_features=max_features,
            max_iter=max_iter,
            random_state=random_state,
        )
        fit_start = time.perf_counter()
        candidate_pipeline.fit(train_texts, train_labels)
        fit_elapsed = time.perf_counter() - fit_start

        val_proba = candidate_pipeline.predict_proba(val_texts)[:, 1]
        val_metrics, _ = compute_classification_metrics(val_labels, val_proba)
        search_results.append({
            "C": float(c_value),
            "val_accuracy": val_metrics["accuracy"],
            "val_f1_macro": val_metrics["f1_macro"],
            "val_roc_auc": val_metrics["roc_auc"],
            "val_precision_phishing": val_metrics["precision_class_1_phishing"],
            "val_recall_phishing": val_metrics["recall_class_1_phishing"],
            "val_fpr": val_metrics["false_positive_rate_fpr"],
            "fit_time_seconds": round(fit_elapsed, 4),
            "is_selected": False,
        })
        print(
            f"[SEARCH val.csv] C={c_value:<4} | F1-Macro={val_metrics['f1_macro']:.6f} | "
            f"ROC-AUC={val_metrics['roc_auc']:.6f} | Acc={val_metrics['accuracy']:.6f} | "
            f"Fit={fit_elapsed:.2f}s"
        )

    best_entry = max(
        search_results,
        key=lambda row: (row["val_f1_macro"], row["val_roc_auc"]),
    )
    best_c = float(best_entry["C"])
    for row in search_results:
        row["is_selected"] = row["C"] == best_c

    total_search_time = round(time.perf_counter() - search_start, 4)
    print(
        f"[SEARCH] Mejor hiperparametro en val.csv: C={best_c} "
        f"(F1-Macro={best_entry['val_f1_macro']:.6f}, ROC-AUC={best_entry['val_roc_auc']:.6f})"
    )
    return best_c, search_results, total_search_time


def measure_inference_latency(
    pipeline: Pipeline,
    texts: List[str],
    single_sample_cap: int = 200,
) -> Tuple[np.ndarray, Dict[str, float]]:
    """Ejecuta inferencia batch y mide latencia promedio y percentiles por correo."""
    if not texts:
        raise ValueError("La lista de textos para inferencia esta vacia.")

    warmup_count = min(50, len(texts))
    _ = pipeline.predict_proba(texts[:warmup_count])

    batch_start = time.perf_counter()
    probabilities = pipeline.predict_proba(texts)[:, 1]
    batch_elapsed = time.perf_counter() - batch_start
    avg_batch_ms = (batch_elapsed / len(texts)) * 1000.0

    sample_texts = texts[: min(single_sample_cap, len(texts))]
    single_latencies_ms: List[float] = []
    for email_text in sample_texts:
        single_start = time.perf_counter()
        _ = pipeline.predict_proba([email_text])
        single_latencies_ms.append((time.perf_counter() - single_start) * 1000.0)

    latency_stats = {
        "avg_inference_latency_ms": round(avg_batch_ms, 4),
        "single_email_mean_ms": round(float(np.mean(single_latencies_ms)), 4),
        "single_email_p50_ms": round(float(np.percentile(single_latencies_ms, 50)), 4),
        "single_email_p95_ms": round(float(np.percentile(single_latencies_ms, 95)), 4),
    }
    return probabilities, latency_stats


def plot_confusion_matrices(
    cm_matrix: np.ndarray,
    test_metrics: Dict[str, float],
    best_c: float,
    total_samples: int,
    output_path: Path,
) -> None:
    """Genera la figura de matriz de confusion con metricas 100% dinamicas."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", font="sans-serif")

    fig, (ax_counts, ax_norm) = plt.subplots(1, 2, figsize=(14, 5.8), dpi=300)
    labels = ["Legitimo (0)", "Phishing (1)"]

    sns.heatmap(
        cm_matrix,
        annot=True,
        fmt=",d",
        cmap="Blues",
        cbar=True,
        xticklabels=labels,
        yticklabels=labels,
        ax=ax_counts,
        annot_kws={"size": 13, "weight": "bold"},
        square=True,
    )
    ax_counts.set_title(
        f"Matriz de Confusion (Conteos Absolutos)\n"
        f"TF-IDF + LinearSVC Calibrado (C={best_c}, N={total_samples:,})",
        fontsize=11,
        fontweight="bold",
        pad=10,
    )
    ax_counts.set_xlabel("Etiqueta Predicha", fontsize=10, fontweight="bold")
    ax_counts.set_ylabel("Etiqueta Real", fontsize=10, fontweight="bold")

    row_sums = cm_matrix.sum(axis=1)[:, np.newaxis]
    cm_normalized = np.divide(cm_matrix.astype(float), row_sums, where=row_sums != 0)
    sns.heatmap(
        cm_normalized,
        annot=True,
        fmt=".2%",
        cmap="Blues",
        cbar=True,
        xticklabels=labels,
        yticklabels=labels,
        ax=ax_norm,
        annot_kws={"size": 13, "weight": "bold"},
        square=True,
    )
    ax_norm.set_title(
        "Matriz de Confusion Normalizada (% por Fila)\n"
        "TF-IDF + LinearSVC (Recall por Clase)",
        fontsize=11,
        fontweight="bold",
        pad=10,
    )
    ax_norm.set_xlabel("Etiqueta Predicha", fontsize=10, fontweight="bold")
    ax_norm.set_ylabel("Etiqueta Real", fontsize=10, fontweight="bold")

    acc_pct = test_metrics["accuracy"] * 100.0
    prec_pct = test_metrics["precision_class_1_phishing"] * 100.0
    rec_pct = test_metrics["recall_class_1_phishing"] * 100.0
    fpr_pct = test_metrics["false_positive_rate_fpr"] * 100.0
    f1_pct = test_metrics["f1_macro"] * 100.0

    plt.suptitle(
        f"Evaluacion Baseline LinearSVC (C={best_c}, Test N={total_samples:,})\n"
        f"Accuracy: {acc_pct:.2f}% | Precision(P): {prec_pct:.2f}% | "
        f"Recall(P): {rec_pct:.2f}% | F1-Macro: {f1_pct:.2f}% | FPR: {fpr_pct:.2f}%",
        fontsize=12,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"[FIGURA] Matriz de confusion guardada en: {output_path}")


def plot_roc_curve(
    y_true: np.ndarray,
    y_proba: np.ndarray,
    roc_auc: float,
    fpr_op: float,
    tpr_op: float,
    best_c: float,
    total_samples: int,
    output_path: Path,
) -> None:
    """Genera la figura de curva ROC con valores calculados dinamicamente."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    fpr_values, tpr_values, _ = roc_curve(y_true, y_proba)
    fig, ax_roc = plt.subplots(figsize=(8, 6.2), dpi=300)

    ax_roc.plot(
        fpr_values,
        tpr_values,
        color="#1f77b4",
        lw=2.5,
        label=f"LinearSVC Calibrado C={best_c} (AUC = {roc_auc:.4f})",
    )
    ax_roc.plot(
        [0, 1],
        [0, 1],
        color="#7f7f7f",
        lw=1.5,
        linestyle="--",
        label="Clasificador Aleatorio (AUC = 0.5000)",
    )
    ax_roc.scatter(
        [fpr_op],
        [tpr_op],
        color="#d62728",
        s=80,
        zorder=5,
        label=f"Umbral 0.50 (FPR = {fpr_op:.4f}, TPR = {tpr_op:.4f})",
    )

    ax_roc.set_xlim([-0.01, 1.01])
    ax_roc.set_ylim([-0.01, 1.02])
    ax_roc.set_xlabel("Tasa de Falsos Positivos: FPR = FP / (FP + TN)", fontsize=11, labelpad=8)
    ax_roc.set_ylabel("Tasa de Verdaderos Positivos: TPR (Recall) = TP / (TP + FN)", fontsize=11, labelpad=8)
    ax_roc.set_title(
        f"Curva ROC — Baseline SVM Calibrado Isotonico (C={best_c})\n"
        f"Split Test Limpio 3A+3B (N = {total_samples:,} correos)",
        fontsize=12,
        weight="bold",
        pad=12,
    )
    ax_roc.legend(loc="lower right", frameon=True, fontsize=10, fancybox=True, framealpha=0.9)
    ax_roc.grid(True, linestyle=":", alpha=0.6)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"[FIGURA] Curva ROC guardada en: {output_path}")


def get_library_versions() -> Dict[str, str]:
    """Recopila versiones exactas del runtime Python y librerias cientificas."""
    return {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "cpu_count": str(os.cpu_count() or 0),
        "scikit_learn": sklearn.__version__,
        "joblib": joblib.__version__,
        "pandas": pd.__version__,
        "numpy": np.__version__,
        "matplotlib": matplotlib.__version__,
        "seaborn": sns.__version__,
    }


def print_summary_report(payload: Dict[str, Any]) -> None:
    """Imprime un resumen estructurado en consola para trazabilidad RDD."""
    test_m = payload["test_metrics"]
    val_m = payload["validation_metrics"]
    cm = payload["confusion_matrix"]
    res = payload["computational_resources"]
    best_c = payload["metadata"]["hyperparameters"]["linearsvc_c"]

    print("\n" + "=" * 84)
    print("BASELINE TF-IDF + CALIBRATED LINEARSVC — REPORTE DE ENTRENAMIENTO Y EVALUACION")
    print("=" * 84)
    print(f"Mejor C (seleccionado en val.csv): {best_c}")
    print(
        f"Tiempo entrenamiento final: {res['training_time_seconds']:.4f} s | "
        f"Busqueda C total: {res['hyperparameter_search_time_seconds']:.4f} s | "
        f"Tamano modelo: {res['model_size_mb']:.2f} MB"
    )
    print(
        f"Latencia batch promedio: {res['avg_inference_latency_ms']:.4f} ms/correo | "
        f"Single email p50/p95: {res['single_email_p50_ms']:.4f} / {res['single_email_p95_ms']:.4f} ms"
    )
    print(
        f"VAL  -> Acc: {val_m['accuracy']:.6f} | F1-Macro: {val_m['f1_macro']:.6f} | "
        f"ROC-AUC: {val_m['roc_auc']:.6f}"
    )
    print(
        f"TEST -> Acc: {test_m['accuracy']:.6f} | F1-Macro: {test_m['f1_macro']:.6f} | "
        f"ROC-AUC: {test_m['roc_auc']:.6f} | Recall(P): {test_m['recall_class_1_phishing']:.6f} | "
        f"FPR: {test_m['false_positive_rate_fpr']:.6f}"
    )
    print(f"TEST CM -> TN={cm['tn']}, FP={cm['fp']}, FN={cm['fn']}, TP={cm['tp']}")
    print("=" * 84 + "\n")


def main() -> None:
    """Orquesta la carga, seleccion de C en validacion, entrenamiento y exportacion."""
    args = parse_arguments()
    train_path = Path(args.train_path).resolve()
    val_path = Path(args.val_path).resolve()
    test_path = Path(args.test_path).resolve()
    model_output_path = Path(args.model_output).resolve()
    cm_fig_path = Path(args.cm_figure).resolve()
    roc_fig_path = Path(args.roc_figure).resolve()
    metrics_json_path = Path(args.metrics_json).resolve()

    print("\n" + "=" * 80)
    print("ENTRENAMIENTO BASELINE (TF-IDF + LINEARSVC CALIBRADO) — CORPUS LIMPIO 3A+3B")
    print("=" * 80)

    train_texts, train_labels = load_dataset_split(train_path, "Train")
    val_texts, val_labels = load_dataset_split(val_path, "Val")
    test_texts, test_labels = load_dataset_split(test_path, "Test")

    best_c, search_table, search_time_sec = select_best_c_on_validation(
        train_texts=train_texts,
        train_labels=train_labels,
        val_texts=val_texts,
        val_labels=val_labels,
        c_grid=args.c_grid,
        max_features=args.max_features,
        max_iter=args.max_iter,
        random_state=args.random_state,
    )

    final_pipeline = build_baseline_pipeline(
        c_value=best_c,
        max_features=args.max_features,
        max_iter=args.max_iter,
        random_state=args.random_state,
    )
    train_start = time.perf_counter()
    final_pipeline.fit(train_texts, train_labels)
    training_time_seconds = round(time.perf_counter() - train_start, 4)

    model_output_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(final_pipeline, model_output_path)
    model_size_mb = round(model_output_path.stat().st_size / (1024 * 1024), 4)
    print(f"[MODELO] Guardado en: {model_output_path} ({model_size_mb:.4f} MB)")

    val_proba = final_pipeline.predict_proba(val_texts)[:, 1]
    val_metrics, val_cm = compute_classification_metrics(val_labels, val_proba)

    test_proba, latency_stats = measure_inference_latency(final_pipeline, test_texts)
    test_metrics, test_cm = compute_classification_metrics(test_labels, test_proba)
    test_metrics["avg_inference_latency_ms"] = latency_stats["avg_inference_latency_ms"]

    cm_matrix = np.array(
        [[test_cm["tn"], test_cm["fp"]], [test_cm["fn"], test_cm["tp"]]],
        dtype=int,
    )
    plot_confusion_matrices(
        cm_matrix=cm_matrix,
        test_metrics=test_metrics,
        best_c=best_c,
        total_samples=len(test_labels),
        output_path=cm_fig_path,
    )
    plot_roc_curve(
        y_true=test_labels,
        y_proba=test_proba,
        roc_auc=test_metrics["roc_auc"],
        fpr_op=test_metrics["false_positive_rate_fpr"],
        tpr_op=test_metrics["recall_class_1_phishing"],
        best_c=best_c,
        total_samples=len(test_labels),
        output_path=roc_fig_path,
    )

    payload: Dict[str, Any] = {
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "model_name": "TF-IDF + Calibrated LinearSVC Baseline",
            "framework": "scikit-learn",
            "random_state": args.random_state,
            "library_versions": get_library_versions(),
            "hyperparameters": {
                "tfidf_ngram_range": [1, 2],
                "tfidf_max_features": args.max_features,
                "tfidf_sublinear_tf": True,
                "tfidf_strip_accents": "unicode",
                "tfidf_stop_words": "english",
                "linearsvc_c": best_c,
                "linearsvc_c_search_grid": [float(c_candidate) for c_candidate in args.c_grid],
                "linearsvc_class_weight": "balanced",
                "linearsvc_max_iter": args.max_iter,
                "calibration_method": "isotonic",
                "calibration_cv": 5,
            },
        },
        "dataset_split_sizes": {
            "train_samples": len(train_labels),
            "val_samples": len(val_labels),
            "test_samples": len(test_labels),
        },
        "val_hyperparameter_search": {
            "selection_split": "data/val.csv",
            "selection_criterion": "max(val_f1_macro, val_roc_auc)",
            "best_c": best_c,
            "search_time_seconds": search_time_sec,
            "candidates": search_table,
        },
        "computational_resources": {
            "training_time_seconds": training_time_seconds,
            "hyperparameter_search_time_seconds": search_time_sec,
            **latency_stats,
            "model_size_mb": model_size_mb,
        },
        "validation_metrics": val_metrics,
        "validation_confusion_matrix": val_cm,
        "confusion_matrix": test_cm,
        "test_metrics": test_metrics,
        "saved_artifacts": {
            "model_path": str(model_output_path),
            "confusion_matrix_path": str(cm_fig_path),
            "roc_curve_path": str(roc_fig_path),
            "metrics_json_path": str(metrics_json_path),
        },
    }

    metrics_json_path.parent.mkdir(parents=True, exist_ok=True)
    with open(metrics_json_path, "w", encoding="utf-8") as json_handle:
        json.dump(payload, json_handle, indent=2, ensure_ascii=False)
    print(f"[JSON] Reporte guardado en: {metrics_json_path}")

    print_summary_report(payload)


if __name__ == "__main__":
    main()
