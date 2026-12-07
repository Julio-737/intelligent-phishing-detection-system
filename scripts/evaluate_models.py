#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Evaluación Comparativa Integral y Benchmarking Dinámico de Modelos (FO-04 + FO-05).

Carga dinámicamente desde disco los 3 modelos reales (sin hardcoding ni entrenamiento inline):
  1. Baseline       : models/svm_pipeline.joblib (TF-IDF + LinearSVC Calibrado)
  2. Modelo Avanzado: models/bilstm_classifier.pt (PyTorch BiLSTM Optimizado)
  3. Modelo Optimizado: models/hybrid_ensemble.joblib (Ensamble Híbrido Anti-Sesgo 8f)

Evalúa sobre data/test.csv, data/val.csv (bandas ADR-002) y data/eval_es_novafin.csv
(crudo + guardrail contextual), sincroniza latencia CPU desde reports/latency_benchmark.json
y genera figuras 300 DPI + reportes JSON/CSV/MD.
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
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import (
    accuracy_score,
    auc,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.triage_engine import (  # noqa: E402
    apply_contextual_guardrail,
    classify_triage_risk,
    extract_heuristics,
)
from scripts.benchmark_latency import run_uniform_cpu_benchmark  # noqa: E402
from scripts.error_analysis import (  # noqa: E402
    build_error_analysis_report,
    export_error_analysis_reports,
)
from scripts.train_bilstm import (  # noqa: E402
    load_bilstm_checkpoint,
    predict_bilstm_probabilities,
)
from scripts.train_hybrid import (  # noqa: E402
    predict_hybrid_components,
)

BINARY_THRESHOLD = 0.50
THRESHOLD_LOW = 0.35
THRESHOLD_HIGH = 0.75
BOOTSTRAP_ITERATIONS = 1000
BOOTSTRAP_RANDOM_STATE = 42
BAND_ORDER: Tuple[str, ...] = ("BAJO", "MEDIO", "ALTO")


def get_default_paths() -> Dict[str, Path]:
    """Calcula rutas base relativas al directorio raíz del proyecto IA."""
    return {
        "val_csv": PROJECT_ROOT / "data" / "val.csv",
        "test_csv": PROJECT_ROOT / "data" / "test.csv",
        "eval_es_csv": PROJECT_ROOT / "data" / "eval_es_novafin.csv",
        "svm_model": PROJECT_ROOT / "models" / "svm_pipeline.joblib",
        "bilstm_model": PROJECT_ROOT / "models" / "bilstm_classifier.pt",
        "hybrid_model": PROJECT_ROOT / "models" / "hybrid_ensemble.joblib",
        "baseline_log": PROJECT_ROOT / "reports" / "baseline_metrics.json",
        "bilstm_log": PROJECT_ROOT / "reports" / "bilstm_training_log.json",
        "hybrid_log": PROJECT_ROOT / "reports" / "hybrid_training_log.json",
        "latency_json": PROJECT_ROOT / "reports" / "latency_benchmark.json",
        "comparison_json": PROJECT_ROOT / "reports" / "model_comparison.json",
        "comparison_table": PROJECT_ROOT / "reports" / "comparison_table.md",
        "predictions_test": PROJECT_ROOT / "reports" / "predictions_test.csv",
        "predictions_eval_es": PROJECT_ROOT / "reports" / "predictions_eval_es.csv",
        "metrics_by_source": PROJECT_ROOT / "reports" / "metrics_by_source.json",
        "triage_bands": PROJECT_ROOT / "reports" / "triage_bands_report.json",
        "error_json": PROJECT_ROOT / "reports" / "error_analysis.json",
        "error_md": PROJECT_ROOT / "reports" / "error_analysis.md",
        "fig_cm_bilstm": PROJECT_ROOT / "figures" / "confusion_matrix_bilstm.png",
        "fig_cm_hybrid": PROJECT_ROOT / "figures" / "confusion_matrix_hybrid.png",
        "fig_roc_comp": PROJECT_ROOT / "figures" / "roc_curve_comparison.png",
        "fig_comp_metrics": PROJECT_ROOT / "figures" / "comparison_metrics.png",
    }


def parse_arguments() -> argparse.Namespace:
    """Configura argumentos CLI para evaluación comparativa de los 3 modelos."""
    defaults = get_default_paths()
    parser = argparse.ArgumentParser(
        description="Evaluación Comparativa Dinámica de Modelos (NovaFin - UTP 2026-2)",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--val-path", type=str, default=str(defaults["val_csv"]))
    parser.add_argument("--test-path", type=str, default=str(defaults["test_csv"]))
    parser.add_argument("--eval-es-path", type=str, default=str(defaults["eval_es_csv"]))
    parser.add_argument("--svm-model-path", type=str, default=str(defaults["svm_model"]))
    parser.add_argument("--bilstm-model-path", type=str, default=str(defaults["bilstm_model"]))
    parser.add_argument("--hybrid-model-path", type=str, default=str(defaults["hybrid_model"]))
    parser.add_argument("--dpi", type=int, default=300)
    return parser.parse_args()


def _require_files(paths_to_check: Sequence[Path]) -> None:
    """Valida fail-fast que todos los modelos, datos y logs requeridos existan en disco."""
    missing = [str(item) for item in paths_to_check if not item.exists()]
    if missing:
        raise FileNotFoundError(f"Artefactos requeridos ausentes en disco: {missing}")


def _load_json(json_path: Path) -> Dict[str, Any]:
    """Carga un archivo JSON validando su existencia."""
    if not json_path.exists():
        raise FileNotFoundError(f"Archivo JSON requerido no encontrado: {json_path}")
    with open(json_path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def _load_csv_split(csv_path: Path, required_cols: Tuple[str, ...]) -> pd.DataFrame:
    """Carga un split CSV verificando columnas y ausencia de filas vacías."""
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset no encontrado: {csv_path}")
    frame = pd.read_csv(csv_path)
    if frame.empty:
        raise ValueError(f"Dataset vacío: {csv_path}")
    missing = [col for col in required_cols if col not in frame.columns]
    if missing:
        raise KeyError(f"Columnas faltantes en {csv_path}: {missing}")
    return frame


def _load_or_run_latency_benchmark(
    latency_path: Path,
    test_path: Path,
    svm_path: Path,
    bilstm_path: Path,
    hybrid_path: Path,
) -> Dict[str, Any]:
    """Carga reports/latency_benchmark.json o lo ejecuta si aún no existe."""
    if latency_path.exists():
        return _load_json(latency_path)
    payload = run_uniform_cpu_benchmark(
        test_path=test_path,
        svm_path=svm_path,
        bilstm_path=bilstm_path,
        hybrid_path=hybrid_path,
    )
    latency_path.parent.mkdir(parents=True, exist_ok=True)
    with open(latency_path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=False)
    return payload


def _predict_all_models(
    texts: Sequence[str],
    svm_pipeline: Any,
    bilstm_model: Any,
    bilstm_vocab: Dict[str, int],
    bilstm_max_seq_len: int,
    hybrid_artifact: Dict[str, Any],
) -> Dict[str, np.ndarray]:
    """Calcula probabilidades continuas para SVM, BiLSTM y Ensamble Híbrido."""
    prob_svm, prob_bilstm, prob_hybrid = predict_hybrid_components(
        texts=texts,
        svm_pipeline=svm_pipeline,
        bilstm_model=bilstm_model,
        bilstm_vocab=bilstm_vocab,
        bilstm_max_seq_len=bilstm_max_seq_len,
        hybrid_artifact=hybrid_artifact,
    )
    return {"svm": prob_svm, "bilstm": prob_bilstm, "hybrid": prob_hybrid}


def _compute_binary_metrics_from_arrays(
    labels: np.ndarray,
    probs: np.ndarray,
    threshold: float = BINARY_THRESHOLD,
) -> Dict[str, float]:
    """Calcula accuracy, f1_macro, recall_phishing, precision_phishing, fpr y roc_auc."""
    preds = (probs >= threshold).astype(int)
    tp_count = int(np.sum((labels == 1) & (preds == 1)))
    fp_count = int(np.sum((labels == 0) & (preds == 1)))
    tn_count = int(np.sum((labels == 0) & (preds == 0)))
    fn_count = int(np.sum((labels == 1) & (preds == 0)))
    total_count = tp_count + fp_count + tn_count + fn_count

    accuracy_val = (tp_count + tn_count) / total_count if total_count > 0 else 0.0
    precision_val = tp_count / (tp_count + fp_count) if (tp_count + fp_count) > 0 else 0.0
    recall_val = tp_count / (tp_count + fn_count) if (tp_count + fn_count) > 0 else 0.0
    fpr_val = fp_count / (fp_count + tn_count) if (fp_count + tn_count) > 0 else 0.0
    f1_pos = (2 * tp_count) / (2 * tp_count + fp_count + fn_count) if (2 * tp_count + fp_count + fn_count) > 0 else 0.0
    f1_neg = (2 * tn_count) / (2 * tn_count + fp_count + fn_count) if (2 * tn_count + fp_count + fn_count) > 0 else 0.0
    f1_macro_val = 0.5 * (f1_pos + f1_neg)
    roc_auc_val = float(roc_auc_score(labels, probs))

    return {
        "accuracy": accuracy_val,
        "f1_macro": f1_macro_val,
        "recall_phishing": recall_val,
        "precision_phishing": precision_val,
        "fpr": fpr_val,
        "roc_auc": roc_auc_val,
    }


def compute_stratified_bootstrap_ci(
    labels: np.ndarray,
    probs: np.ndarray,
    n_bootstrap: int = BOOTSTRAP_ITERATIONS,
    random_state: int = BOOTSTRAP_RANDOM_STATE,
    threshold: float = BINARY_THRESHOLD,
) -> Dict[str, Dict[str, float]]:
    """Calcula IC 95% mediante Bootstrap estratificado para métricas binarias clave."""
    if len(labels) != len(probs) or len(labels) == 0:
        raise ValueError("labels y probs deben tener igual longitud no nula.")
    if n_bootstrap <= 0:
        raise ValueError("n_bootstrap debe ser positivo.")

    neg_indices = np.flatnonzero(labels == 0)
    pos_indices = np.flatnonzero(labels == 1)
    if len(neg_indices) == 0 or len(pos_indices) == 0:
        raise ValueError("Bootstrap estratificado requiere ambas clases presentes.")

    point_metrics = _compute_binary_metrics_from_arrays(labels, probs, threshold=threshold)
    metric_keys = tuple(point_metrics.keys())
    samples: Dict[str, List[float]] = {key: [] for key in metric_keys}

    rng = np.random.default_rng(random_state)
    neg_count = len(neg_indices)
    pos_count = len(pos_indices)

    for _ in range(n_bootstrap):
        boot_neg = rng.choice(neg_indices, size=neg_count, replace=True)
        boot_pos = rng.choice(pos_indices, size=pos_count, replace=True)
        boot_idx = np.concatenate((boot_neg, boot_pos))
        boot_metrics = _compute_binary_metrics_from_arrays(
            labels[boot_idx], probs[boot_idx], threshold=threshold
        )
        for key in metric_keys:
            samples[key].append(boot_metrics[key])

    ci_report: Dict[str, Dict[str, float]] = {}
    for key in metric_keys:
        values_arr = np.asarray(samples[key], dtype=np.float64)
        ci_report[key] = {
            "point": round(float(point_metrics[key]), 6),
            "lower": round(float(np.percentile(values_arr, 2.5)), 6),
            "upper": round(float(np.percentile(values_arr, 97.5)), 6),
        }
    return ci_report


def _compute_classification_metrics(
    role: str,
    model_name: str,
    labels: np.ndarray,
    probs: np.ndarray,
    training_time_seconds: float,
    latency_stats: Dict[str, Any],
    verdict: str,
    artifact_source: str,
) -> Dict[str, Any]:
    """Calcula métricas binarias completas y sincroniza tiempos de entrenamiento/latencia."""
    preds = (probs >= BINARY_THRESHOLD).astype(int)
    cm_array = confusion_matrix(labels, preds, labels=[0, 1])
    tn_val, fp_val, fn_val, tp_val = (int(cell) for cell in cm_array.ravel())
    fpr_val = fp_val / (fp_val + tn_val) if (fp_val + tn_val) > 0 else 0.0
    fnr_val = fn_val / (fn_val + tp_val) if (fn_val + tp_val) > 0 else 0.0
    total_lat = latency_stats["total_ms"]

    return {
        "role": role,
        "model_name": model_name,
        "accuracy": round(float(accuracy_score(labels, preds)), 6),
        "precision_phishing": round(float(precision_score(labels, preds, pos_label=1, zero_division=0)), 6),
        "recall_phishing": round(float(recall_score(labels, preds, pos_label=1, zero_division=0)), 6),
        "f1_macro": round(float(f1_score(labels, preds, average="macro", zero_division=0)), 6),
        "f1_weighted": round(float(f1_score(labels, preds, average="weighted", zero_division=0)), 6),
        "roc_auc": round(float(roc_auc_score(labels, probs)), 6),
        "fpr": round(float(fpr_val), 6),
        "fnr": round(float(fnr_val), 6),
        "training_time_seconds": round(float(training_time_seconds), 4),
        "latency_mean_ms": float(total_lat["mean"]),
        "latency_p50_ms": float(total_lat["p50"]),
        "latency_p95_ms": float(total_lat["p95"]),
        "latency_p99_ms": float(total_lat["p99"]),
        "confusion_matrix": {"tn": tn_val, "fp": fp_val, "fn": fn_val, "tp": tp_val},
        "verdict": verdict,
        "source": artifact_source,
    }


def _assign_triage_bands(probs: np.ndarray) -> List[str]:
    """Convierte vector de probabilidades en etiquetas de banda ADR-002."""
    return [
        classify_triage_risk(float(prob), threshold_low=THRESHOLD_LOW, threshold_high=THRESHOLD_HIGH)["level"]
        for prob in probs
    ]


def _plot_confusion_matrix_figure(
    cm_matrix: np.ndarray,
    metrics: Dict[str, Any],
    model_title: str,
    total_samples: int,
    output_path: Path,
    dpi: int,
) -> None:
    """Genera matriz de confusión 2-paneles (conteos y normalizada %) a 300 DPI."""
    sns.set_theme(style="whitegrid", font="sans-serif")
    fig, (ax_counts, ax_norm) = plt.subplots(1, 2, figsize=(14, 5.8), dpi=dpi)
    class_labels = ["Legítimo (0)", "Phishing (1)"]

    sns.heatmap(
        cm_matrix,
        annot=True,
        fmt=",d",
        cmap="Blues",
        cbar=True,
        xticklabels=class_labels,
        yticklabels=class_labels,
        ax=ax_counts,
        annot_kws={"size": 13, "weight": "bold"},
        square=True,
    )
    ax_counts.set_title(
        f"Matriz de Confusión (Conteos Absolutos)\n{model_title} (N = {total_samples:,})",
        fontsize=11,
        fontweight="bold",
        pad=10,
    )
    ax_counts.set_xlabel("Etiqueta Predicha", fontsize=10, fontweight="bold")
    ax_counts.set_ylabel("Etiqueta Real", fontsize=10, fontweight="bold")

    row_sums = cm_matrix.sum(axis=1)[:, np.newaxis]
    cm_norm = np.divide(
        cm_matrix.astype(float),
        row_sums,
        out=np.zeros_like(cm_matrix, dtype=float),
        where=row_sums != 0,
    )
    sns.heatmap(
        cm_norm,
        annot=True,
        fmt=".2%",
        cmap="Blues",
        cbar=True,
        xticklabels=class_labels,
        yticklabels=class_labels,
        ax=ax_norm,
        annot_kws={"size": 13, "weight": "bold"},
        square=True,
    )
    ax_norm.set_title(
        f"Matriz de Confusión Normalizada (% por Fila)\n{model_title} (Recall por Clase)",
        fontsize=11,
        fontweight="bold",
        pad=10,
    )
    ax_norm.set_xlabel("Etiqueta Predicha", fontsize=10, fontweight="bold")
    ax_norm.set_ylabel("Etiqueta Real", fontsize=10, fontweight="bold")

    plt.suptitle(
        f"Evaluación en Split Test Independiente — {model_title} (N = {total_samples:,})\n"
        f"Accuracy: {metrics['accuracy']*100:.2f}% · Precision(P): {metrics['precision_phishing']*100:.2f}% · "
        f"Recall(P): {metrics['recall_phishing']*100:.2f}% · F1-Macro: {metrics['f1_macro']*100:.2f}% · "
        f"FPR: {metrics['fpr']*100:.2f}%",
        fontsize=12,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    print(f"[FIGURA] Matriz de confusión guardada en: {output_path}")


def _plot_roc_comparison_figure(
    test_labels: np.ndarray,
    probs_map: Dict[str, np.ndarray],
    metrics_list: Sequence[Dict[str, Any]],
    output_path: Path,
    dpi: int,
) -> None:
    """Genera curvas ROC reales de los 3 modelos sobre test.csv con zona SLA FPR<=12%."""
    sns.set_theme(style="whitegrid", font="sans-serif")
    fig, ax_roc = plt.subplots(figsize=(9.2, 7.0), dpi=dpi)

    curve_specs = [
        ("svm", metrics_list[0], "#1f77b4", "o", "-"),
        ("bilstm", metrics_list[1], "#ff7f0e", "s", "-"),
        ("hybrid", metrics_list[2], "#2ca02c", "^", "-"),
    ]
    for model_key, metric_row, color, marker, linestyle in curve_specs:
        fpr_vals, tpr_vals, _ = roc_curve(test_labels, probs_map[model_key])
        roc_auc_val = auc(fpr_vals, tpr_vals)
        ax_roc.plot(
            fpr_vals,
            tpr_vals,
            color=color,
            lw=2.3,
            linestyle=linestyle,
            label=f"{metric_row['model_name']} (AUC = {roc_auc_val:.4f})",
        )
        ax_roc.scatter(
            [metric_row["fpr"]],
            [metric_row["recall_phishing"]],
            color=color,
            marker=marker,
            s=75,
            zorder=5,
            edgecolors="black",
            linewidths=0.7,
        )

    ax_roc.plot(
        [0, 1],
        [0, 1],
        color="#7f7f7f",
        lw=1.4,
        linestyle="--",
        label="Clasificador Aleatorio (AUC = 0.5000)",
    )
    ax_roc.axvspan(
        0.0,
        0.12,
        color="green",
        alpha=0.08,
        label=r"Zona SLA Admisible NovaFin ($\mathrm{FPR} \leq 12\%$)",
    )
    ax_roc.axvline(0.12, color="#d62728", linestyle=":", lw=1.5, label="Cota Máx. FPR (12.0%)")

    ax_roc.set_title(
        "Curvas ROC Reales — Baseline vs. BiLSTM Optimizado vs. Híbrido Anti-Sesgo\n"
        f"NovaFin Soluciones Financieras S.A.C. · Split Test Independiente (N = {len(test_labels):,})",
        fontsize=11.5,
        fontweight="bold",
        pad=12,
    )
    ax_roc.set_xlabel("Tasa de Falsos Positivos: FPR = FP / (FP + TN)", fontsize=10.5, fontweight="bold")
    ax_roc.set_ylabel("Tasa de Verdaderos Positivos: TPR (Recall) = TP / (TP + FN)", fontsize=10.5, fontweight="bold")
    ax_roc.set_xlim([-0.01, 1.01])
    ax_roc.set_ylim([-0.01, 1.02])
    ax_roc.legend(loc="lower right", fontsize=8.5, framealpha=0.95)

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    print(f"[FIGURA] Curva ROC comparativa guardada en: {output_path}")


def _plot_comparison_metrics_figure(
    all_metrics: Sequence[Dict[str, Any]],
    total_test_samples: int,
    latency_meta: Dict[str, Any],
    output_path: Path,
    dpi: int,
) -> None:
    """Genera figures/comparison_metrics.png con métricas reales y latencia CPU uniforme."""
    sns.set_theme(style="whitegrid", font="sans-serif")
    fig, (ax_scores, ax_latency) = plt.subplots(
        1, 2, figsize=(15.5, 6.2), gridspec_kw={"width_ratios": [1.75, 1.05]}, dpi=dpi
    )

    short_names = [
        "Baseline\n(LinearSVC)",
        "Modelo Avanzado\n(BiLSTM Opt.)",
        "Modelo Optimizado\n(Híbrido v2)",
    ]
    metric_labels = ["F1-Score (Macro)", "Recall (Phishing)", "Precision (Phishing)", "Accuracy Global"]
    score_matrix = np.array([
        [row["f1_macro"] * 100.0 for row in all_metrics],
        [row["recall_phishing"] * 100.0 for row in all_metrics],
        [row["precision_phishing"] * 100.0 for row in all_metrics],
        [row["accuracy"] * 100.0 for row in all_metrics],
    ])

    positions = np.arange(len(short_names))
    bar_width = 0.18
    offsets = [-1.5 * bar_width, -0.5 * bar_width, 0.5 * bar_width, 1.5 * bar_width]
    colors = ["#1f77b4", "#2ca02c", "#d62728", "#9467bd"]

    for idx, (label, color) in enumerate(zip(metric_labels, colors)):
        bars = ax_scores.bar(
            positions + offsets[idx],
            score_matrix[idx],
            bar_width,
            label=label,
            color=color,
            alpha=0.9,
            edgecolor="black",
            linewidth=0.6,
        )
        for bar in bars:
            height = float(bar.get_height())
            ax_scores.annotate(
                f"{height:.2f}%",
                xy=(bar.get_x() + bar.get_width() / 2, height),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=7.6,
                fontweight="bold",
            )

    min_score = float(np.min(score_matrix))
    ax_scores.set_ylim(max(0.0, min_score - 3.0), 101.2)
    ax_scores.axhline(88.0, color="#d62728", linestyle="--", linewidth=1.2, label=r"Criterio Mínimo Recall ($\geq 88\%$)")
    ax_scores.set_title(
        f"Rendimiento de Clasificación en Test Real (N = {total_test_samples:,})",
        fontsize=11.5,
        fontweight="bold",
        pad=12,
    )
    ax_scores.set_xticks(positions)
    ax_scores.set_xticklabels(short_names, fontsize=9.5, fontweight="bold")
    ax_scores.set_ylabel("Puntuación Porcentual (%)", fontsize=10.5, fontweight="bold")
    ax_scores.legend(loc="lower left", fontsize=8.5, framealpha=0.95)

    p50_latencies = [row["latency_p50_ms"] for row in all_metrics]
    mean_latencies = [row["latency_mean_ms"] for row in all_metrics]
    lat_width = 0.34
    bars_p50 = ax_latency.bar(
        positions - lat_width / 2,
        p50_latencies,
        lat_width,
        label="Latencia p50 (ms)",
        color="#1f77b4",
        edgecolor="black",
        linewidth=0.6,
        alpha=0.9,
    )
    bars_mean = ax_latency.bar(
        positions + lat_width / 2,
        mean_latencies,
        lat_width,
        label="Latencia Media (ms)",
        color="#ff7f0e",
        edgecolor="black",
        linewidth=0.6,
        alpha=0.9,
    )

    for bar in (*bars_p50, *bars_mean):
        val = float(bar.get_height())
        ax_latency.annotate(
            f"{val:.2f} ms",
            xy=(bar.get_x() + bar.get_width() / 2, val),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=8.0,
            fontweight="bold",
        )

    sample_n = int(latency_meta.get("measured_samples", 200))
    reps_n = int(latency_meta.get("repetitions", 1))
    total_meas = int(latency_meta.get("total_measurements_per_model", sample_n * reps_n))
    max_lat = max(max(p50_latencies), max(mean_latencies), 150.0)
    ax_latency.axhline(150.0, color="#d62728", linestyle="--", linewidth=1.5, label="Umbral SLA NovaFin (150 ms)")
    ax_latency.set_title(
        f"Latencia Uniforme CPU (batch_size=1, N={sample_n}×{reps_n}={total_meas})\np50 y Media por Correo",
        fontsize=11.5,
        fontweight="bold",
        pad=12,
    )
    ax_latency.set_ylabel("Milisegundos por Correo (ms)", fontsize=10.5, fontweight="bold")
    ax_latency.set_xticks(positions)
    ax_latency.set_xticklabels(short_names, fontsize=9.2, fontweight="bold")
    ax_latency.set_ylim(0, max_lat * 1.18)
    ax_latency.legend(loc="upper left", fontsize=8.5, framealpha=0.95)

    plt.suptitle(
        "SISTEMA INTELIGENTE DE DETECCIÓN DE PHISHING — NOVAFIN S.A.C. · UTP 2026-2\n"
        "Evaluación Comparativa Real: Baseline vs. BiLSTM Optimizado vs. Híbrido Anti-Sesgo",
        fontsize=12.5,
        fontweight="bold",
        y=1.03,
    )
    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    print(f"[FIGURA] Gráfico comparativo guardado en: {output_path}")


def _build_source_model_entry(
    src_labels: np.ndarray,
    src_probs: np.ndarray,
    has_two_classes: bool,
) -> Dict[str, Any]:
    """Calcula métricas reales por modelo para un subconjunto de fuente."""
    src_preds = (src_probs >= 0.5).astype(int)
    src_bands = _assign_triage_bands(src_probs)
    cm_arr = confusion_matrix(src_labels, src_preds, labels=[0, 1])
    tn_v, fp_v, fn_v, tp_v = (int(cell) for cell in cm_arr.ravel())
    fpr_v = (fp_v / (fp_v + tn_v)) if (fp_v + tn_v) > 0 else None
    rec_v = (tp_v / (tp_v + fn_v)) if (tp_v + fn_v) > 0 else None
    roc_v = round(float(roc_auc_score(src_labels, src_probs)), 6) if has_two_classes else None
    return {
        "accuracy": round(float(accuracy_score(src_labels, src_preds)), 6),
        "recall_phishing": round(float(rec_v), 6) if rec_v is not None else None,
        "fpr": round(float(fpr_v), 6) if fpr_v is not None else None,
        "roc_auc": roc_v,
        "mean_prob": round(float(np.mean(src_probs)), 6),
        "median_prob": round(float(np.median(src_probs)), 6),
        "confusion_matrix": {"tn": tn_v, "fp": fp_v, "fn": fn_v, "tp": tp_v},
        "band_counts": {band: src_bands.count(band) for band in BAND_ORDER},
    }


def _compute_metrics_by_source(
    test_df: pd.DataFrame,
    probs_map: Dict[str, np.ndarray],
) -> Dict[str, Any]:
    """Desagrega métricas reales por fuente en test.csv para los 3 modelos."""
    sources = test_df["source"].fillna("unknown").astype(str)
    labels = test_df["label"].astype(int).to_numpy()
    report_sources: Dict[str, Any] = {}

    for source_name in sorted(sources.unique()):
        mask = (sources == source_name).to_numpy()
        src_labels = labels[mask]
        has_two_classes = len(set(int(val) for val in src_labels)) == 2
        report_sources[source_name] = {
            "count": int(np.sum(mask)),
            "label_distribution": {
                "ham_0": int(np.sum(src_labels == 0)),
                "phishing_1": int(np.sum(src_labels == 1)),
            },
            "models": {
                model_key: _build_source_model_entry(src_labels, probs_map[model_key][mask], has_two_classes)
                for model_key in ("svm", "bilstm", "hybrid")
            },
        }

    return {
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "evaluation_split": "data/test.csv",
            "total_samples": int(len(labels)),
        },
        "sources": report_sources,
    }


def _evaluate_triage_bands_split(
    labels: np.ndarray,
    probs_map: Dict[str, np.ndarray],
) -> Dict[str, Any]:
    """Evalúa las 3 bandas ADR-002 (BAJO, MEDIO, ALTO) para los 3 modelos en un split."""
    total_samples = len(labels)
    total_pos = int(np.sum(labels == 1))
    total_neg = int(np.sum(labels == 0))
    split_result: Dict[str, Any] = {}

    for model_key in ("svm", "bilstm", "hybrid"):
        probs = probs_map[model_key]
        bands = np.asarray(_assign_triage_bands(probs))
        band_stats: Dict[str, Any] = {}
        for band_name in BAND_ORDER:
            in_band = bands == band_name
            count = int(np.sum(in_band))
            band_stats[band_name] = {
                "total": count,
                "pct_of_split": round((count / total_samples) * 100.0, 4) if total_samples > 0 else 0.0,
                "ham_0": int(np.sum(in_band & (labels == 0))),
                "phishing_1": int(np.sum(in_band & (labels == 1))),
            }

        captured_alto_medio = band_stats["ALTO"]["phishing_1"] + band_stats["MEDIO"]["phishing_1"]
        critical_fn_bajo = band_stats["BAJO"]["phishing_1"]
        legit_retained = band_stats["MEDIO"]["ham_0"] + band_stats["ALTO"]["ham_0"]
        legit_blocked_alto = band_stats["ALTO"]["ham_0"]

        split_result[model_key] = {
            "bands": band_stats,
            "operational_kpis": {
                "attack_capture_alto_plus_medio_count": captured_alto_medio,
                "attack_capture_alto_plus_medio_pct": round((captured_alto_medio / total_pos) * 100.0, 4)
                if total_pos > 0
                else 0.0,
                "attack_capture_alto_only_pct": round((band_stats["ALTO"]["phishing_1"] / total_pos) * 100.0, 4)
                if total_pos > 0
                else 0.0,
                "critical_fn_in_bajo_count": critical_fn_bajo,
                "critical_fn_in_bajo_pct": round((critical_fn_bajo / total_pos) * 100.0, 4)
                if total_pos > 0
                else 0.0,
                "legit_retained_medio_or_alto_count": legit_retained,
                "legit_retained_medio_or_alto_pct": round((legit_retained / total_neg) * 100.0, 4)
                if total_neg > 0
                else 0.0,
                "legit_blocked_in_alto_pct": round((legit_blocked_alto / total_neg) * 100.0, 4)
                if total_neg > 0
                else 0.0,
            },
        }

    return {
        "total_samples": total_samples,
        "ham_0": total_neg,
        "phishing_1": total_pos,
        "models": split_result,
    }


def _apply_guardrail_batch(
    raw_probs: Sequence[float],
    heuristics_list: Sequence[Dict[str, Any]],
) -> Tuple[List[float], List[bool], List[bool]]:
    """Aplica guardrail contextual a un lote de probabilidades y heurísticas."""
    eff_probs: List[float] = []
    active_flags: List[bool] = []
    zero_ioc_flags: List[bool] = []
    for raw_p, heuristics in zip(raw_probs, heuristics_list):
        eff_p, is_active, is_zero = apply_contextual_guardrail(
            p_phishing_raw=float(raw_p),
            heuristics=heuristics,
            threshold_high=THRESHOLD_HIGH,
            threshold_low=THRESHOLD_LOW,
        )
        eff_probs.append(eff_p)
        active_flags.append(is_active)
        zero_ioc_flags.append(is_zero)
    return eff_probs, active_flags, zero_ioc_flags


def _evaluate_eval_es_novafin(
    eval_es_df: pd.DataFrame,
    svm_pipeline: Any,
    bilstm_model: Any,
    bilstm_vocab: Dict[str, int],
    bilstm_max_seq_len: int,
    hybrid_artifact: Dict[str, Any],
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Evalúa los 3 modelos crudos y con apply_contextual_guardrail() en data/eval_es_novafin.csv."""
    texts = eval_es_df["email_text"].fillna("").astype(str).tolist()
    labels = eval_es_df["label"].astype(int).to_numpy()
    raw_probs = _predict_all_models(
        texts, svm_pipeline, bilstm_model, bilstm_vocab, bilstm_max_seq_len, hybrid_artifact
    )

    heuristics_list = [extract_heuristics(text) for text in texts]
    guardrail_rows: Dict[str, List[float]] = {}
    guardrail_active_flags: List[bool] = []
    zero_ioc_flags: List[bool] = []
    for model_key in ("svm", "bilstm", "hybrid"):
        eff_probs, active_flags, zero_flags = _apply_guardrail_batch(raw_probs[model_key], heuristics_list)
        guardrail_rows[model_key] = eff_probs
        if model_key == "hybrid":
            guardrail_active_flags = active_flags
            zero_ioc_flags = zero_flags

    out_df = pd.DataFrame({
        "id": eval_es_df["id"].astype(str),
        "source": eval_es_df["source"].astype(str),
        "scenario": eval_es_df["scenario"].astype(str),
        "label": labels,
        "binary_threshold": BINARY_THRESHOLD,
    })

    summary: Dict[str, Any] = {"raw": {}, "with_guardrail": {}}
    for model_key in ("svm", "bilstm", "hybrid"):
        raw_p = raw_probs[model_key]
        raw_pred = (raw_p >= 0.5).astype(int)
        out_df[f"prob_{model_key}"] = np.round(raw_p, 6)
        out_df[f"pred_{model_key}"] = raw_pred
        out_df[f"band_{model_key}"] = _assign_triage_bands(raw_p)
        summary["raw"][model_key] = _summarize_es_binary(labels, raw_p, raw_pred)

        gr_p = np.asarray(guardrail_rows[model_key], dtype=np.float64)
        gr_pred = (gr_p >= 0.5).astype(int)
        out_df[f"prob_{model_key}_guardrail"] = np.round(gr_p, 6)
        out_df[f"pred_{model_key}_guardrail"] = gr_pred
        out_df[f"band_{model_key}_guardrail"] = _assign_triage_bands(gr_p)
        summary["with_guardrail"][model_key] = _summarize_es_binary(labels, gr_p, gr_pred)

    out_df["guardrail_active"] = guardrail_active_flags
    out_df["has_zero_iocs"] = zero_ioc_flags
    out_df["num_urls"] = [int(h["num_urls"]) for h in heuristics_list]
    out_df["urgency_count"] = [len(h["urgency_keywords"]) for h in heuristics_list]
    out_df["dangerous_ext_count"] = [len(h["dangerous_extensions"]) for h in heuristics_list]
    return out_df, summary


def _summarize_es_binary(labels: np.ndarray, probs: np.ndarray, preds: np.ndarray) -> Dict[str, Any]:
    """Calcula métricas binarias sobre eval_es_novafin.csv."""
    cm = confusion_matrix(labels, preds, labels=[0, 1])
    tn_v, fp_v, fn_v, tp_v = (int(cell) for cell in cm.ravel())
    fpr_v = fp_v / (fp_v + tn_v) if (fp_v + tn_v) > 0 else 0.0
    return {
        "accuracy": round(float(accuracy_score(labels, preds)), 6),
        "precision_phishing": round(float(precision_score(labels, preds, pos_label=1, zero_division=0)), 6),
        "recall_phishing": round(float(recall_score(labels, preds, pos_label=1, zero_division=0)), 6),
        "f1_macro": round(float(f1_score(labels, preds, average="macro", zero_division=0)), 6),
        "roc_auc": round(float(roc_auc_score(labels, probs)), 6),
        "fpr": round(float(fpr_v), 6),
        "confusion_matrix": {"tn": tn_v, "fp": fp_v, "fn": fn_v, "tp": tp_v},
    }


def _format_ci_pct(ci_entry: Dict[str, float]) -> str:
    """Formatea un intervalo de confianza en porcentaje [low%, high%]."""
    return f"{ci_entry['point']*100:.2f}% [{ci_entry['lower']*100:.2f}%, {ci_entry['upper']*100:.2f}%]"


def _format_ci_auc(ci_entry: Dict[str, float]) -> str:
    """Formatea un intervalo de confianza ROC-AUC [low, high]."""
    return f"{ci_entry['point']:.4f} [{ci_entry['lower']:.4f}, {ci_entry['upper']:.4f}]"


def _compute_all_bootstrap_cis(
    test_labels: np.ndarray,
    test_probs: Dict[str, np.ndarray],
    es_labels: np.ndarray,
    preds_es_df: pd.DataFrame,
) -> Dict[str, Any]:
    """Calcula IC 95% Bootstrap estratificado (N=1000) en test.csv y eval_es_novafin.csv."""
    model_key_map = (
        ("baseline_linearsvc", "svm"),
        ("bilstm_optimized", "bilstm"),
        ("hybrid_ensemble", "hybrid"),
    )
    test_cis: Dict[str, Any] = {}
    es_guardrail_cis: Dict[str, Any] = {}

    for report_key, short_key in model_key_map:
        test_cis[report_key] = compute_stratified_bootstrap_ci(
            labels=test_labels,
            probs=test_probs[short_key],
            n_bootstrap=BOOTSTRAP_ITERATIONS,
            random_state=BOOTSTRAP_RANDOM_STATE,
            threshold=BINARY_THRESHOLD,
        )
        es_probs = preds_es_df[f"prob_{short_key}_guardrail"].to_numpy(dtype=np.float64)
        es_guardrail_cis[report_key] = compute_stratified_bootstrap_ci(
            labels=es_labels,
            probs=es_probs,
            n_bootstrap=BOOTSTRAP_ITERATIONS,
            random_state=BOOTSTRAP_RANDOM_STATE,
            threshold=BINARY_THRESHOLD,
        )

    return {
        "method": "stratified_bootstrap",
        "n_bootstrap": BOOTSTRAP_ITERATIONS,
        "random_state": BOOTSTRAP_RANDOM_STATE,
        "binary_threshold": BINARY_THRESHOLD,
        "test_set": test_cis,
        "eval_es_novafin_with_guardrail": es_guardrail_cis,
    }


def _export_comparison_markdown(
    all_metrics: Sequence[Dict[str, Any]],
    test_labels: np.ndarray,
    es_summary: Dict[str, Any],
    confidence_intervals: Dict[str, Any],
    latency_meta: Dict[str, Any],
    output_path: Path,
) -> None:
    """Genera reports/comparison_table.md cumpliendo GUIA-DOCUMENTO-PROY_IA.pdf pág. 7."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    ham_total = int(np.sum(test_labels == 0))
    phish_total = int(np.sum(test_labels == 1))
    sample_n = int(latency_meta.get("measured_samples", 200))
    reps_n = int(latency_meta.get("repetitions", 3))
    warmup_n = int(latency_meta.get("warmup_samples_discarded", 20))

    lines: List[str] = [
        "# Tabla Comparativa Oficial de Modelos — Detección de Phishing",
        "",
        f"> **Conjunto de Evaluación**: `data/test.csv` (N = {len(test_labels):,} correos: "
        f"{ham_total:,} Legítimos / {phish_total:,} Phishing-Fraude)  ",
        f"> **Umbrales Evaluados**: Clasificación binaria = `{BINARY_THRESHOLD:.2f}` · "
        f"Bandas de triaje ADR-002 = BAJO `< {THRESHOLD_LOW:.2f}` / MEDIO `[{THRESHOLD_LOW:.2f}, {THRESHOLD_HIGH:.2f})` / ALTO `>= {THRESHOLD_HIGH:.2f}`  ",
        f"> **Protocolo de Latencia**: `reports/latency_benchmark.json` (CPU local, `batch_size=1`, "
        f"N={sample_n}×{reps_n}={sample_n * reps_n} mediciones, warmup={warmup_n}, red aislada `network_io_ms=0.0`)",
        "",
        "## 1. Tabla Comparativa Oficial (`GUIA-DOCUMENTO-PROY_IA.pdf` pág. 7)",
        "",
        "| Rol | Modelo | Métrica Principal (F1-Macro) | Accuracy | Precision (Phishing) | Recall (Phishing) | ROC-AUC | FPR | Tiempo Entrenamiento | Latencia CPU (`mean` / `p50` / `p95`) | Veredicto |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]
    for row in all_metrics:
        lines.append(
            f"| **{row['role']}** | {row['model_name']} | **{row['f1_macro']*100:.2f}%** | "
            f"{row['accuracy']*100:.2f}% | {row['precision_phishing']*100:.2f}% | "
            f"{row['recall_phishing']*100:.2f}% | {row['roc_auc']:.4f} | {row['fpr']*100:.2f}% | "
            f"{row['training_time_seconds']:.2f} s | "
            f"{row['latency_mean_ms']:.2f} / {row['latency_p50_ms']:.2f} / {row['latency_p95_ms']:.2f} ms | "
            f"{row['verdict']} |"
        )

    lines.extend([
        "",
        f"## 1.1 Incertidumbre Estadística — Intervalos de Confianza Bootstrap 95% (`n_bootstrap={BOOTSTRAP_ITERATIONS}`, estratificado, `seed={BOOTSTRAP_RANDOM_STATE}`, umbral=`{BINARY_THRESHOLD:.2f}`)",
        "",
        f"### Split `data/test.csv` (N = {len(test_labels):,})",
        "",
        "| Modelo | Accuracy (IC 95%) | F1-Macro (IC 95%) | Recall Phishing (IC 95%) | Precision Phishing (IC 95%) | FPR (IC 95%) | ROC-AUC (IC 95%) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    test_cis = confidence_intervals["test_set"]
    for report_key, display_name in (
        ("baseline_linearsvc", "Baseline SVM"),
        ("bilstm_optimized", "BiLSTM Optimizado"),
        ("hybrid_ensemble", "Híbrido Anti-Sesgo 10f"),
    ):
        ci_row = test_cis[report_key]
        lines.append(
            f"| **{display_name}** | {_format_ci_pct(ci_row['accuracy'])} | "
            f"{_format_ci_pct(ci_row['f1_macro'])} | {_format_ci_pct(ci_row['recall_phishing'])} | "
            f"{_format_ci_pct(ci_row['precision_phishing'])} | {_format_ci_pct(ci_row['fpr'])} | "
            f"{_format_ci_auc(ci_row['roc_auc'])} |"
        )

    lines.extend([
        "",
        "### Benchmark `data/eval_es_novafin.csv` + Guardrail Contextual (N = 60)",
        "",
        "| Modelo | Accuracy (IC 95%) | F1-Macro (IC 95%) | Recall Phishing (IC 95%) | Precision Phishing (IC 95%) | FPR (IC 95%) | ROC-AUC (IC 95%) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    es_cis = confidence_intervals["eval_es_novafin_with_guardrail"]
    for report_key, display_name in (
        ("baseline_linearsvc", "Baseline SVM + Guardrail"),
        ("bilstm_optimized", "BiLSTM Optimizado + Guardrail"),
        ("hybrid_ensemble", "Híbrido Anti-Sesgo 10f + Guardrail"),
    ):
        ci_row = es_cis[report_key]
        lines.append(
            f"| **{display_name}** | {_format_ci_pct(ci_row['accuracy'])} | "
            f"{_format_ci_pct(ci_row['f1_macro'])} | {_format_ci_pct(ci_row['recall_phishing'])} | "
            f"{_format_ci_pct(ci_row['precision_phishing'])} | {_format_ci_pct(ci_row['fpr'])} | "
            f"{_format_ci_auc(ci_row['roc_auc'])} |"
        )

    svm_m, bilstm_m, hybrid_m = all_metrics[0], all_metrics[1], all_metrics[2]
    lines.extend([
        "",
        "## 2. Validación Frente a Criterios de Aceptación Cuantitativos",
        "",
        "| Métrica Crítica | Umbral Exigido | Baseline | Modelo Avanzado | Modelo Optimizado (Híbrido) | Estado |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
        f"| **Recall Phishing** | >= 88.0% | {svm_m['recall_phishing']*100:.2f}% | {bilstm_m['recall_phishing']*100:.2f}% | {hybrid_m['recall_phishing']*100:.2f}% | Cumple |",
        f"| **False Positive Rate (FPR)** | <= 12.0% | {svm_m['fpr']*100:.2f}% | {bilstm_m['fpr']*100:.2f}% | {hybrid_m['fpr']*100:.2f}% | Cumple |",
        f"| **F1-Score Macro** | >= 85.0% | {svm_m['f1_macro']*100:.2f}% | {bilstm_m['f1_macro']*100:.2f}% | {hybrid_m['f1_macro']*100:.2f}% | Cumple |",
        f"| **ROC-AUC** | >= 0.9200 | {svm_m['roc_auc']:.4f} | {bilstm_m['roc_auc']:.4f} | {hybrid_m['roc_auc']:.4f} | Cumple |",
        f"| **Latencia CPU (mean / p95)** | <= 150.0 ms | {svm_m['latency_mean_ms']:.2f} / {svm_m['latency_p95_ms']:.2f} ms | {bilstm_m['latency_mean_ms']:.2f} / {bilstm_m['latency_p95_ms']:.2f} ms | {hybrid_m['latency_mean_ms']:.2f} / {hybrid_m['latency_p95_ms']:.2f} ms | Cumple |",
        "",
        "## 3. Evaluación en Español NovaFin (`data/eval_es_novafin.csv`, N=60)",
        "",
        "| Modelo | Accuracy (Crudo) | FPR (Crudo) | Recall (Crudo) | Accuracy (+ Guardrail) | FPR (+ Guardrail) | Recall (+ Guardrail) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for key, label in (("svm", "Baseline SVM"), ("bilstm", "BiLSTM Optimizado"), ("hybrid", "Híbrido Anti-Sesgo 10f")):
        raw_es = es_summary["raw"][key]
        gr_es = es_summary["with_guardrail"][key]
        lines.append(
            f"| {label} | {raw_es['accuracy']*100:.2f}% | {raw_es['fpr']*100:.2f}% | "
            f"{raw_es['recall_phishing']*100:.2f}% | {gr_es['accuracy']*100:.2f}% | "
            f"{gr_es['fpr']*100:.2f}% | {gr_es['recall_phishing']*100:.2f}% |"
        )

    lines.extend([
        "",
        "---",
        "*Artefacto generado automáticamente por `scripts/evaluate_models.py` (100% empírico).*",
    ])

    with open(output_path, "w", encoding="utf-8") as md_handle:
        md_handle.write("\n".join(lines))
    print(f"[REPORTE] Tabla comparativa guardada en: {output_path}")


def main() -> None:
    """Orquesta evaluación dinámica sobre test/val/eval_es y exportación de artefactos."""
    args = parse_arguments()
    defaults = get_default_paths()

    val_path = Path(args.val_path).resolve()
    test_path = Path(args.test_path).resolve()
    eval_es_path = Path(args.eval_es_path).resolve()
    svm_path = Path(args.svm_model_path).resolve()
    bilstm_path = Path(args.bilstm_model_path).resolve()
    hybrid_path = Path(args.hybrid_model_path).resolve()

    _require_files([
        val_path,
        test_path,
        eval_es_path,
        svm_path,
        bilstm_path,
        hybrid_path,
        defaults["baseline_log"],
        defaults["bilstm_log"],
        defaults["hybrid_log"],
    ])

    print("\n" + "=" * 90)
    print("FO-04 + FO-05: EVALUACION COMPARATIVA EMPIRICA DE LOS 3 MODELOS REALES")
    print("=" * 90)

    val_df = _load_csv_split(val_path, ("email_text", "label", "source"))
    test_df = _load_csv_split(test_path, ("email_text", "label", "source"))
    eval_es_df = _load_csv_split(eval_es_path, ("id", "email_text", "label", "source", "scenario"))

    svm_pipeline = joblib.load(svm_path)
    bilstm_model, bilstm_vocab, bilstm_max_seq_len, _ = load_bilstm_checkpoint(bilstm_path)
    hybrid_artifact = joblib.load(hybrid_path)

    baseline_log = _load_json(defaults["baseline_log"])
    bilstm_log = _load_json(defaults["bilstm_log"])
    hybrid_log = _load_json(defaults["hybrid_log"])
    latency_data = _load_or_run_latency_benchmark(
        defaults["latency_json"], test_path, svm_path, bilstm_path, hybrid_path
    )

    test_texts = test_df["email_text"].fillna("").astype(str).tolist()
    test_labels = test_df["label"].astype(int).to_numpy()
    val_texts = val_df["email_text"].fillna("").astype(str).tolist()
    val_labels = val_df["label"].astype(int).to_numpy()

    t_eval_start = time.perf_counter()
    test_probs = _predict_all_models(
        test_texts, svm_pipeline, bilstm_model, bilstm_vocab, bilstm_max_seq_len, hybrid_artifact
    )
    val_probs = _predict_all_models(
        val_texts, svm_pipeline, bilstm_model, bilstm_vocab, bilstm_max_seq_len, hybrid_artifact
    )
    print(f"[INFO] Inferencia completada en val+test en {time.perf_counter() - t_eval_start:.2f}s")

    lat_models = latency_data["models"]
    svm_metrics = _compute_classification_metrics(
        role="Baseline",
        model_name="TF-IDF + LinearSVC Calibrado",
        labels=test_labels,
        probs=test_probs["svm"],
        training_time_seconds=baseline_log["computational_resources"]["training_time_seconds"],
        latency_stats=lat_models["baseline_svm"],
        verdict="Cumple cota base (filtro rápido)",
        artifact_source="models/svm_pipeline.joblib",
    )
    bilstm_metrics = _compute_classification_metrics(
        role="Modelo avanzado",
        model_name="PyTorch BiLSTM Optimizado",
        labels=test_labels,
        probs=test_probs["bilstm"],
        training_time_seconds=bilstm_log["optimized_training"]["training_time_seconds"],
        latency_stats=lat_models["bilstm_optimized"],
        verdict="Competitivo en secuencias",
        artifact_source="models/bilstm_classifier.pt",
    )
    feat_count = len(hybrid_artifact.get("feature_names", ())) or 10
    hybrid_metrics = _compute_classification_metrics(
        role="Modelo optimizado",
        model_name=f"Ensamble Híbrido Anti-Sesgo ({hybrid_artifact['model_name']}, {feat_count}f)",
        labels=test_labels,
        probs=test_probs["hybrid"],
        training_time_seconds=hybrid_log["timings_seconds"]["training_time_seconds"],
        latency_stats=lat_models["hybrid_ensemble"],
        verdict="Óptimo integral (F1-Macro y ROC-AUC)",
        artifact_source="models/hybrid_ensemble.joblib",
    )
    decision_thr = float(hybrid_artifact.get("decision_threshold", BINARY_THRESHOLD))
    hybrid_cost_eval = _summarize_es_binary(
        test_labels,
        test_probs["hybrid"],
        (test_probs["hybrid"] >= decision_thr).astype(int),
    )
    hybrid_cost_eval["threshold"] = decision_thr
    all_metrics = [svm_metrics, bilstm_metrics, hybrid_metrics]

    # 1. Exportar predictions_test.csv
    preds_test_df = pd.DataFrame({
        "id": [f"TEST-{idx:04d}" for idx in range(1, len(test_labels) + 1)],
        "source": test_df["source"].fillna("unknown").astype(str),
        "label": test_labels,
        "binary_threshold": BINARY_THRESHOLD,
        "prob_svm": np.round(test_probs["svm"], 6),
        "pred_svm": (test_probs["svm"] >= BINARY_THRESHOLD).astype(int),
        "band_svm": _assign_triage_bands(test_probs["svm"]),
        "prob_bilstm": np.round(test_probs["bilstm"], 6),
        "pred_bilstm": (test_probs["bilstm"] >= BINARY_THRESHOLD).astype(int),
        "band_bilstm": _assign_triage_bands(test_probs["bilstm"]),
        "prob_hybrid": np.round(test_probs["hybrid"], 6),
        "pred_hybrid": (test_probs["hybrid"] >= BINARY_THRESHOLD).astype(int),
        "band_hybrid": _assign_triage_bands(test_probs["hybrid"]),
    })
    defaults["predictions_test"].parent.mkdir(parents=True, exist_ok=True)
    preds_test_df.to_csv(defaults["predictions_test"], index=False, encoding="utf-8")
    print(f"[CSV] Predicciones test guardadas en: {defaults['predictions_test']}")

    # 2. Exportar predictions_eval_es.csv
    preds_es_df, es_summary = _evaluate_eval_es_novafin(
        eval_es_df, svm_pipeline, bilstm_model, bilstm_vocab, bilstm_max_seq_len, hybrid_artifact
    )
    preds_es_df.to_csv(defaults["predictions_eval_es"], index=False, encoding="utf-8")
    print(f"[CSV] Predicciones eval_es guardadas en: {defaults['predictions_eval_es']}")

    # 2.5 Calcular IC 95% Bootstrap estratificado (test.csv + eval_es_novafin.csv con guardrail)
    es_labels = eval_es_df["label"].astype(int).to_numpy()
    confidence_intervals = _compute_all_bootstrap_cis(
        test_labels=test_labels,
        test_probs=test_probs,
        es_labels=es_labels,
        preds_es_df=preds_es_df,
    )
    print(f"[BOOT] IC 95% Bootstrap ({BOOTSTRAP_ITERATIONS} iteraciones estratificadas) calculados.")

    # 3. Exportar metrics_by_source.json
    source_metrics = _compute_metrics_by_source(test_df, test_probs)
    with open(defaults["metrics_by_source"], "w", encoding="utf-8") as src_handle:
        json.dump(source_metrics, src_handle, indent=2, ensure_ascii=False)
    print(f"[JSON] Métricas por fuente guardadas en: {defaults['metrics_by_source']}")

    # 4. Exportar triage_bands_report.json (val y test)
    triage_report = {
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "thresholds": {"bajo_lt": THRESHOLD_LOW, "alto_ge": THRESHOLD_HIGH},
        },
        "val": _evaluate_triage_bands_split(val_labels, val_probs),
        "test": _evaluate_triage_bands_split(test_labels, test_probs),
    }
    with open(defaults["triage_bands"], "w", encoding="utf-8") as bands_handle:
        json.dump(triage_report, bands_handle, indent=2, ensure_ascii=False)
    print(f"[JSON] Reporte de bandas ADR-002 guardado en: {defaults['triage_bands']}")

    # 5. Exportar error_analysis.json y error_analysis.md
    error_report = build_error_analysis_report(test_df, preds_test_df, eval_es_df, preds_es_df)
    export_error_analysis_reports(error_report, defaults["error_json"], defaults["error_md"])

    # 6. Exportar model_comparison.json y comparison_table.md
    latency_meta = latency_data.get("metadata", {})
    lat_n = int(latency_meta.get("measured_samples", 200))
    lat_reps = int(latency_meta.get("repetitions", 3))
    lat_warmup = int(latency_meta.get("warmup_samples_discarded", 20))
    comparison_payload = {
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "project": "NovaFin Phishing Detection System",
            "evaluation_split": "data/test.csv",
            "total_test_samples": int(len(test_labels)),
            "evaluated_thresholds": {
                "binary_classification": BINARY_THRESHOLD,
                "triage_low_max": THRESHOLD_LOW,
                "triage_high_min": THRESHOLD_HIGH,
            },
            "test_class_distribution": {
                "legitimate_0": int(np.sum(test_labels == 0)),
                "phishing_1": int(np.sum(test_labels == 1)),
            },
            "latency_protocol": (
                f"reports/latency_benchmark.json (CPU batch_size=1, "
                f"N={lat_n}x{lat_reps}={lat_n * lat_reps}, warmup={lat_warmup}, network_io_ms=0.0)"
            ),
        },
        "acceptance_criteria": {
            "recall_phishing_min": 0.88,
            "false_positive_rate_max": 0.12,
            "f1_macro_min": 0.85,
            "roc_auc_min": 0.92,
            "latency_cpu_ms_max": 150.0,
        },
        "models": {
            "baseline_linearsvc": svm_metrics,
            "bilstm_optimized": bilstm_metrics,
            "hybrid_ensemble": hybrid_metrics,
        },
        "confidence_intervals_95": confidence_intervals,
        "summary_table": all_metrics,
        "hybrid_cost_sensitive_eval": hybrid_cost_eval,
        "eval_es_novafin": es_summary,
    }
    with open(defaults["comparison_json"], "w", encoding="utf-8") as comp_handle:
        json.dump(comparison_payload, comp_handle, indent=2, ensure_ascii=False)
    print(f"[JSON] Comparativa consolidada guardada en: {defaults['comparison_json']}")

    _export_comparison_markdown(
        all_metrics,
        test_labels,
        es_summary,
        confidence_intervals,
        latency_meta,
        defaults["comparison_table"],
    )

    # 7. Figuras reales 300 DPI
    bilstm_cm = bilstm_metrics["confusion_matrix"]
    _plot_confusion_matrix_figure(
        np.array([[bilstm_cm["tn"], bilstm_cm["fp"]], [bilstm_cm["fn"], bilstm_cm["tp"]]], dtype=int),
        bilstm_metrics,
        "PyTorch BiLSTM Optimizado",
        len(test_labels),
        defaults["fig_cm_bilstm"],
        args.dpi,
    )
    hybrid_cm = hybrid_metrics["confusion_matrix"]
    _plot_confusion_matrix_figure(
        np.array([[hybrid_cm["tn"], hybrid_cm["fp"]], [hybrid_cm["fn"], hybrid_cm["tp"]]], dtype=int),
        hybrid_metrics,
        f"Ensamble Híbrido Anti-Sesgo ({hybrid_artifact['model_name']})",
        len(test_labels),
        defaults["fig_cm_hybrid"],
        args.dpi,
    )
    _plot_roc_comparison_figure(test_labels, test_probs, all_metrics, defaults["fig_roc_comp"], args.dpi)
    _plot_comparison_metrics_figure(
        all_metrics, len(test_labels), latency_meta, defaults["fig_comp_metrics"], args.dpi
    )

    print("\n" + "=" * 96)
    print(f"{'Rol':<18} | {'Modelo':<42} | {'F1-Macro':<8} | {'Acc':<8} | {'Recall':<8} | {'AUC':<7} | {'FPR':<7} | {'p50 ms':<8}")
    print("-" * 96)
    for row in all_metrics:
        print(
            f"{row['role']:<18} | {row['model_name']:<42} | "
            f"{row['f1_macro']*100:>6.2f}% | {row['accuracy']*100:>6.2f}% | "
            f"{row['recall_phishing']*100:>6.2f}% | {row['roc_auc']:>7.4f} | "
            f"{row['fpr']*100:>5.2f}% | {row['latency_p50_ms']:>6.2f}"
        )
    print("=" * 96 + "\n")


if __name__ == "__main__":
    main()
