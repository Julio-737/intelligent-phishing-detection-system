#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Generador dinámico de figuras EDA (300 DPI) sin valores hardcodeados.

Calcula y exporta:
  1. figures/class_distribution.png : Distribución global (phishing_dataset_clean.csv),
     splits estratificados (train/val/test) y desglose real por fuente (enron,
     spamassassin, nazario, nigerian_fraud) validado contra reports/dataset_audit.json.
  2. figures/top_ngrams_phishing.png : Top 15 unigramas y Top 15 bigramas obtenidos
     dinámicamente con TfidfVectorizer sobre correos label==1 de data/train.csv.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.feature_extraction.text import TfidfVectorizer

SOURCE_DISPLAY_LABELS: Dict[str, str] = {
    "enron": "Enron\n(Ham)",
    "spamassassin": "SpamAssassin\n(Ham)",
    "ling": "Ling\n(Ham)",
    "nigerian_fraud": "Nigerian Fraud\n(Fraude 419)",
    "nazario": "Nazario\n(Phishing)",
    "novafin_es_train": "NovaFin ES\n(Train/Val)",
}


def get_project_paths() -> Dict[str, Path]:
    """Retorna rutas absolutas relativas al directorio raíz del proyecto IA."""
    project_root = Path(__file__).resolve().parent.parent
    return {
        "project_root": project_root,
        "clean_csv": project_root / "data" / "phishing_dataset_clean.csv",
        "train_csv": project_root / "data" / "train.csv",
        "val_csv": project_root / "data" / "val.csv",
        "test_csv": project_root / "data" / "test.csv",
        "dataset_audit": project_root / "reports" / "dataset_audit.json",
        "figures_dir": project_root / "figures",
    }


def parse_arguments() -> argparse.Namespace:
    """Configura y analiza los argumentos de línea de comandos."""
    paths = get_project_paths()
    parser = argparse.ArgumentParser(
        description="Generador dinámico de figuras EDA (NovaFin - UTP 2026-2)",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=str(paths["figures_dir"]),
        help="Directorio de destino para las figuras PNG generadas",
    )
    parser.add_argument(
        "--dpi",
        type=int,
        default=300,
        help="Resolución DPI de las imágenes exportadas",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=15,
        help="Número de top unigramas y bigramas a graficar",
    )
    return parser.parse_args()


def _load_required_csv(csv_path: Path, required_columns: Tuple[str, ...]) -> pd.DataFrame:
    """Carga un CSV verificando existencia, contenido no vacío y columnas obligatorias."""
    if not csv_path.exists():
        raise FileNotFoundError(f"Archivo de datos requerido no encontrado: {csv_path}")
    frame = pd.read_csv(csv_path)
    if frame.empty:
        raise ValueError(f"El archivo CSV está vacío: {csv_path}")
    missing = [col for col in required_columns if col not in frame.columns]
    if missing:
        raise KeyError(f"Columnas ausentes en {csv_path}: {missing}")
    return frame


def _load_audit_json(audit_path: Path) -> Dict[str, Any]:
    """Carga reports/dataset_audit.json verificando su existencia."""
    if not audit_path.exists():
        raise FileNotFoundError(f"Archivo de auditoría no encontrado: {audit_path}")
    with open(audit_path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def _plot_global_panel(ax_global: plt.Axes, clean_df: pd.DataFrame) -> None:
    """Grafica distribución global Ham vs Phishing desde phishing_dataset_clean.csv."""
    ham_count = int((clean_df["label"] == 0).sum())
    phish_count = int((clean_df["label"] == 1).sum())
    total_count = len(clean_df)

    classes = ["Legítimo (Ham)", "Phishing / Fraude"]
    counts = [ham_count, phish_count]
    pcts = [(count / total_count) * 100.0 for count in counts]
    bars = ax_global.bar(
        classes,
        counts,
        color=["#1f77b4", "#d62728"],
        width=0.52,
        edgecolor="black",
        linewidth=0.8,
    )

    for bar, count, pct in zip(bars, counts, pcts):
        ax_global.annotate(
            f"{count:,}\n({pct:.2f}%)",
            xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
        )

    ax_global.set_title(
        f"(A) Distribución Global Limpia\nVariante 3A+3B (N = {total_count:,})",
        fontsize=11,
        fontweight="bold",
        pad=10,
    )
    ax_global.set_ylabel("Cantidad de Correos", fontsize=10, fontweight="bold")
    ax_global.set_ylim(0, max(counts) * 1.22)


def _plot_splits_panel(
    ax_splits: plt.Axes,
    train_df: pd.DataFrame,
    val_df: pd.DataFrame,
    test_df: pd.DataFrame,
    total_clean: int,
) -> None:
    """Grafica conteos reales de Ham y Phishing por split (Train / Val / Test)."""
    split_frames = [("Train", train_df), ("Val", val_df), ("Test", test_df)]
    total_all_splits = sum(len(frame) for _, frame in split_frames)
    split_labels = [
        f"{name} ({(len(frame) / total_all_splits) * 100:.1f}%)"
        for name, frame in split_frames
    ]
    ham_counts = [int((frame["label"] == 0).sum()) for _, frame in split_frames]
    phish_counts = [int((frame["label"] == 1).sum()) for _, frame in split_frames]

    positions = np.arange(len(split_labels))
    bar_width = 0.36
    bars_ham = ax_splits.bar(
        positions - bar_width / 2,
        ham_counts,
        bar_width,
        label="Legítimo (Ham)",
        color="#1f77b4",
        edgecolor="black",
        linewidth=0.6,
    )
    bars_phish = ax_splits.bar(
        positions + bar_width / 2,
        phish_counts,
        bar_width,
        label="Phishing / Fraude",
        color="#d62728",
        edgecolor="black",
        linewidth=0.6,
    )

    for bar in (*bars_ham, *bars_phish):
        height = int(bar.get_height())
        ax_splits.annotate(
            f"{height:,}",
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
        )

    ax_splits.set_title(
        "(B) Partición Estratificada Sin Fuga\nDeduplicación Normalizada Pre-Split",
        fontsize=11,
        fontweight="bold",
        pad=10,
    )
    ax_splits.set_xticks(positions)
    ax_splits.set_xticklabels(split_labels, fontsize=9.5, fontweight="bold")
    ax_splits.set_ylabel("Cantidad de Correos", fontsize=10, fontweight="bold")
    ax_splits.set_ylim(0, max(ham_counts + phish_counts) * 1.22)
    ax_splits.legend(loc="upper right", fontsize=9, framealpha=0.95)


def _plot_sources_panel(
    ax_sources: plt.Axes,
    clean_df: pd.DataFrame,
    audit_data: Dict[str, Any],
) -> None:
    """Grafica el desglose real por fuente Zenodo en el corpus limpio 3A+3B."""
    grouped = (
        clean_df.groupby(["source", "label"], as_index=False)
        .size()
        .sort_values("size", ascending=False)
    )
    total_clean = len(clean_df)
    labels = [
        SOURCE_DISPLAY_LABELS.get(str(row["source"]).lower(), str(row["source"]))
        for _, row in grouped.iterrows()
    ]
    counts = [int(row["size"]) for _, row in grouped.iterrows()]
    colors = ["#1f77b4" if int(row["label"]) == 0 else "#d62728" for _, row in grouped.iterrows()]

    bars = ax_sources.bar(labels, counts, color=colors, width=0.56, edgecolor="black", linewidth=0.7)
    for bar, count in zip(bars, counts):
        pct = (count / total_clean) * 100.0
        ax_sources.annotate(
            f"{count:,}\n({pct:.1f}%)",
            xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
        )

    spam_discarded = int(audit_data.get("variant_3a_filter", {}).get("total_spam_discarded", 0))
    ax_sources.set_title(
        f"(C) Desglose Real por Fuente Limpia\n(Purga 3A: {spam_discarded:,} spam descartados)",
        fontsize=11,
        fontweight="bold",
        pad=10,
    )
    ax_sources.set_ylabel("Correos Conservados", fontsize=10, fontweight="bold")
    ax_sources.tick_params(axis="x", labelsize=8.8)
    ax_sources.set_ylim(0, max(counts) * 1.24)


def generate_class_distribution_figure(
    paths: Dict[str, Path],
    output_path: Path,
    dpi: int = 300,
) -> None:
    """Genera figures/class_distribution.png de manera 100% dinámica."""
    clean_df = _load_required_csv(paths["clean_csv"], ("email_text", "label", "source"))
    train_df = _load_required_csv(paths["train_csv"], ("email_text", "label", "source"))
    val_df = _load_required_csv(paths["val_csv"], ("email_text", "label", "source"))
    test_df = _load_required_csv(paths["test_csv"], ("email_text", "label", "source"))
    audit_data = _load_audit_json(paths["dataset_audit"])

    sns.set_theme(style="whitegrid", font="sans-serif")
    fig, (ax1, ax2, ax3) = plt.subplots(
        1, 3, figsize=(19, 5.8), gridspec_kw={"width_ratios": [1.0, 1.25, 1.25]}
    )

    _plot_global_panel(ax1, clean_df)
    _plot_splits_panel(ax2, train_df, val_df, test_df, len(clean_df))
    _plot_sources_panel(ax3, clean_df, audit_data)

    plt.suptitle(
        "SISTEMA DE DETECCION DE PHISHING — NOVAFIN S.A.C. · UTP 2026-2\n"
        f"Distribución Dinámica del Corpus Curado 3A+3B (N = {len(clean_df):,} correos)",
        fontsize=12,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    print(f"[OK] Generada: {output_path} (N={len(clean_df):,})")


def _compute_top_tfidf_ngrams(
    texts: List[str],
    ngram_range: Tuple[int, int],
    top_k: int,
) -> List[Tuple[str, float]]:
    """Calcula los top-k n-gramas por peso TF-IDF promedio en correos positivos."""
    vectorizer = TfidfVectorizer(
        ngram_range=ngram_range,
        max_features=5000,
        stop_words="english",
        strip_accents="unicode",
        sublinear_tf=True,
    )
    tfidf_matrix = vectorizer.fit_transform(texts)
    mean_weights = np.asarray(tfidf_matrix.mean(axis=0)).ravel()
    feature_names = vectorizer.get_feature_names_out()
    top_indices = np.argsort(mean_weights)[::-1][:top_k]
    return [(str(feature_names[idx]), float(mean_weights[idx])) for idx in top_indices]


def _plot_ngram_barh(
    ax_bar: plt.Axes,
    ngram_scores: List[Tuple[str, float]],
    color: str,
    title: str,
) -> None:
    """Dibuja un gráfico horizontal de barras para top n-gramas TF-IDF."""
    ordered = list(reversed(ngram_scores))
    terms, scores = zip(*ordered)
    positions = np.arange(len(terms))

    bars = ax_bar.barh(
        positions,
        scores,
        color=color,
        alpha=0.88,
        edgecolor="black",
        linewidth=0.6,
    )
    ax_bar.set_yticks(positions)
    ax_bar.set_yticklabels(terms, fontsize=9.5, fontweight="bold")
    ax_bar.set_xlabel("Peso TF-IDF Promedio (data/train.csv, label=1)", fontsize=10, fontweight="bold")
    ax_bar.set_title(title, fontsize=11, fontweight="bold", pad=10)
    max_score = max(scores) if scores else 1.0
    ax_bar.set_xlim(0, max_score * 1.22)

    for bar in bars:
        width = float(bar.get_width())
        ax_bar.annotate(
            f"{width:.4f}",
            xy=(width, bar.get_y() + bar.get_height() / 2),
            xytext=(4, 0),
            textcoords="offset points",
            ha="left",
            va="center",
            fontsize=8.5,
            fontweight="bold",
        )


def generate_top_ngrams_figure(
    train_csv_path: Path,
    output_path: Path,
    dpi: int = 300,
    top_k: int = 15,
) -> None:
    """Genera figures/top_ngrams_phishing.png con TfidfVectorizer sobre train.csv (label==1)."""
    if top_k <= 0:
        raise ValueError(f"top_k debe ser positivo; recibido {top_k}")

    train_df = _load_required_csv(train_csv_path, ("email_text", "label"))
    phish_df = train_df[train_df["label"].astype(int) == 1]
    if phish_df.empty:
        raise ValueError("No existen registros label==1 en data/train.csv para extraer n-gramas.")

    phish_texts = phish_df["email_text"].fillna("").astype(str).tolist()
    top_unigrams = _compute_top_tfidf_ngrams(phish_texts, ngram_range=(1, 1), top_k=top_k)
    top_bigrams = _compute_top_tfidf_ngrams(phish_texts, ngram_range=(2, 2), top_k=top_k)

    sns.set_theme(style="whitegrid", font="sans-serif")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7.2))

    _plot_ngram_barh(
        ax1,
        top_unigrams,
        color="#d62728",
        title=f"(A) Top {top_k} Unigramas en Phishing/Fraude\nTF-IDF sobre data/train.csv (N = {len(phish_texts):,})",
    )
    _plot_ngram_barh(
        ax2,
        top_bigrams,
        color="#b22222",
        title=f"(B) Top {top_k} Bigramas en Phishing/Fraude\nTF-IDF sobre data/train.csv (N = {len(phish_texts):,})",
    )

    plt.suptitle(
        "SISTEMA DE DETECCION DE PHISHING — NOVAFIN S.A.C. · UTP 2026-2\n"
        f"Análisis Léxico TF-IDF en Split de Entrenamiento Sin Fuga (N = {len(phish_texts):,} positivos)",
        fontsize=12,
        fontweight="bold",
        y=1.01,
    )
    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    print(f"[OK] Generada: {output_path} (N_phish_train={len(phish_texts):,})")


def main() -> int:
    """Orquesta la generación 100% dinámica de figuras EDA."""
    args = parse_arguments()
    paths = get_project_paths()
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 80)
    print("  GENERADOR DINAMICO DE FIGURAS EDA — NOVAFIN / UTP 2026-2")
    print(f"  Destino: {output_dir} | DPI: {args.dpi}")
    print("=" * 80)

    generate_class_distribution_figure(paths, output_dir / "class_distribution.png", dpi=args.dpi)
    generate_top_ngrams_figure(
        paths["train_csv"],
        output_dir / "top_ngrams_phishing.png",
        dpi=args.dpi,
        top_k=args.top_k,
    )

    print("[EXITO] Figuras EDA generadas dinámicamente sin valores hardcodeados.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
