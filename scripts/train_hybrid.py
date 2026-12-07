#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Entrenamiento del Ensamble Híbrido Anti-Sesgo (Stacking sobre data/val.csv).

Ejecuta una ablación documentada en 5-fold CV sobre val.csv comparando:
  1. Set Completo (15 features): incluye señales de formato/longitud de fuente
     (char_len_log, word_count_log, uppercase_ratio, exclamation_count, html_tag_count).
  2. Set Limpio Anti-Sesgo (10 features):
     [prob_svm, prob_char, prob_bilstm, url_count, has_ip_url, has_suspicious_tld,
      has_typosquatting, has_dangerous_ext, urgency_hit_count, has_bec_signal]

Seleccionado mediante 5-fold CV en val.csv (priorizando F1-Macro, ROC-AUC y calibración log-loss),
serializando el ganador del Set Limpio (10 features) + `char_pipeline` en models/hybrid_ensemble.joblib
y registrando ablación, umbral óptimo y XAI en reports/hybrid_training_log.json.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import joblib
import numpy as np
import pandas as pd
import sklearn
import torch
from sklearn.base import clone
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import (
    ExtraTreesClassifier,
    HistGradientBoostingClassifier,
    RandomForestClassifier,
    VotingClassifier,
)
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    log_loss,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.triage_engine import (  # noqa: E402
    CLEAN_STRUCTURAL_FEATURE_NAMES,
    extract_clean_structural_vector,
)
from scripts.train_bilstm import (  # noqa: E402
    BiLSTMTextClassifier,
    load_bilstm_checkpoint,
    predict_bilstm_probabilities,
)

BIASED_FORMAT_FEATURE_NAMES: Tuple[str, ...] = (
    "char_len_log",
    "word_count_log",
    "uppercase_ratio",
    "exclamation_count",
    "html_tag_count",
)

CLEAN_META_FEATURE_NAMES: Tuple[str, ...] = (
    "prob_svm",
    "prob_char",
    "prob_bilstm",
    *CLEAN_STRUCTURAL_FEATURE_NAMES,
)

FULL_META_FEATURE_NAMES: Tuple[str, ...] = (
    *CLEAN_META_FEATURE_NAMES,
    *BIASED_FORMAT_FEATURE_NAMES,
)

WORD_PATTERN = re.compile(r"\b\w+\b")
HTML_TAG_PATTERN = re.compile(r"<[a-zA-Z][^>]*>")


def get_default_paths() -> Dict[str, Path]:
    """Calcula rutas base relativas al directorio raíz del proyecto IA."""
    return {
        "train_csv": PROJECT_ROOT / "data" / "train.csv",
        "val_csv": PROJECT_ROOT / "data" / "val.csv",
        "svm_model": PROJECT_ROOT / "models" / "svm_pipeline.joblib",
        "bilstm_model": PROJECT_ROOT / "models" / "bilstm_classifier.pt",
        "hybrid_model": PROJECT_ROOT / "models" / "hybrid_ensemble.joblib",
        "hybrid_log": PROJECT_ROOT / "reports" / "hybrid_training_log.json",
    }


def parse_arguments() -> argparse.Namespace:
    """Configura argumentos CLI para entrenamiento y ablación del ensamble híbrido."""
    defaults = get_default_paths()
    parser = argparse.ArgumentParser(
        description="Entrenamiento y ablación anti-sesgo del Meta-Clasificador Híbrido v2",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--train-path", type=str, default=str(defaults["train_csv"]))
    parser.add_argument("--val-path", type=str, default=str(defaults["val_csv"]))
    parser.add_argument("--svm-model-path", type=str, default=str(defaults["svm_model"]))
    parser.add_argument("--bilstm-model-path", type=str, default=str(defaults["bilstm_model"]))
    parser.add_argument("--hybrid-model-path", type=str, default=str(defaults["hybrid_model"]))
    parser.add_argument("--hybrid-log-path", type=str, default=str(defaults["hybrid_log"]))
    parser.add_argument("--cv-folds", type=int, default=5)
    parser.add_argument("--random-state", type=int, default=42)
    return parser.parse_args()


def _extract_biased_format_vector(raw_text: Any) -> List[float]:
    """Extrae las 5 señales dependientes de formato/longitud para ablación."""
    text = "" if raw_text is None else str(raw_text)
    text_len = len(text)
    word_count = len(WORD_PATTERN.findall(text))
    upper_count = sum(1 for ch in text if ch.isupper())
    uppercase_ratio = (upper_count / text_len) if text_len > 0 else 0.0
    return [
        float(np.log1p(text_len)),
        float(np.log1p(word_count)),
        float(uppercase_ratio),
        float(text.count("!")),
        float(len(HTML_TAG_PATTERN.findall(text))),
    ]


def extract_clean_structural_features(texts: Sequence[str]) -> np.ndarray:
    """Extrae la matriz determinista limpia de 6 señales IoC/estructurales."""
    if texts is None or isinstance(texts, (str, bytes)):
        raise TypeError("texts debe ser una secuencia de strings, no un string único.")
    if len(texts) == 0:
        return np.empty((0, len(CLEAN_STRUCTURAL_FEATURE_NAMES)), dtype=np.float64)

    rows = [extract_clean_structural_vector(str(item)) for item in texts]
    return np.asarray(rows, dtype=np.float64)


def extract_biased_format_features(texts: Sequence[str]) -> np.ndarray:
    """Extrae la matriz de 5 señales de formato/longitud solo para ablación."""
    if texts is None or isinstance(texts, (str, bytes)):
        raise TypeError("texts debe ser una secuencia de strings, no un string único.")
    if len(texts) == 0:
        return np.empty((0, len(BIASED_FORMAT_FEATURE_NAMES)), dtype=np.float64)

    rows = [_extract_biased_format_vector(item) for item in texts]
    return np.asarray(rows, dtype=np.float64)


def build_meta_matrix_from_probs(
    prob_svm: np.ndarray,
    prob_bilstm: np.ndarray,
    texts: Sequence[str],
    feature_names: Sequence[str] = CLEAN_META_FEATURE_NAMES,
    prob_char: Optional[np.ndarray] = None,
) -> np.ndarray:
    """Ensambla la matriz de meta-features alineada exactamente con `feature_names`."""
    expected = tuple(feature_names)
    structural = extract_clean_structural_features(texts)
    if expected == CLEAN_META_FEATURE_NAMES:
        if prob_char is None:
            raise ValueError("prob_char es requerido para ensamblar CLEAN_META_FEATURE_NAMES (10f).")
        return np.column_stack([prob_svm, prob_char, prob_bilstm, structural])
    if expected == FULL_META_FEATURE_NAMES:
        if prob_char is None:
            raise ValueError("prob_char es requerido para ensamblar FULL_META_FEATURE_NAMES (15f).")
        biased = extract_biased_format_features(texts)
        return np.column_stack([prob_svm, prob_char, prob_bilstm, structural, biased])
    legacy_clean_8 = ("prob_svm", "prob_bilstm", *CLEAN_STRUCTURAL_FEATURE_NAMES[:6])
    if expected == legacy_clean_8:
        return np.column_stack([prob_svm, prob_bilstm, structural[:, :6]])
    raise ValueError(f"Conjunto de feature_names no soportado: {feature_names}")


def build_clean_meta_features(
    texts: Sequence[str],
    svm_pipeline: Pipeline,
    bilstm_model: BiLSTMTextClassifier,
    bilstm_vocab: Dict[str, int],
    bilstm_max_seq_len: int,
    char_pipeline: Optional[Pipeline] = None,
) -> np.ndarray:
    """Construye la matriz limpia de 10 meta-features anti-sesgo para inferencia/entrenamiento."""
    if texts is None or isinstance(texts, (str, bytes)):
        raise TypeError("texts debe ser una secuencia de strings.")
    if len(texts) == 0:
        feat_count = len(CLEAN_META_FEATURE_NAMES) if char_pipeline is not None else 8
        return np.empty((0, feat_count), dtype=np.float64)

    text_list = [str(item) for item in texts]
    prob_svm = svm_pipeline.predict_proba(text_list)[:, 1].astype(np.float64)
    prob_bilstm = predict_bilstm_probabilities(
        model=bilstm_model,
        texts=text_list,
        vocab=bilstm_vocab,
        max_seq_len=bilstm_max_seq_len,
    )
    if char_pipeline is not None:
        prob_char = char_pipeline.predict_proba(text_list)[:, 1].astype(np.float64)
        return build_meta_matrix_from_probs(
            prob_svm=prob_svm,
            prob_char=prob_char,
            prob_bilstm=prob_bilstm,
            texts=text_list,
            feature_names=CLEAN_META_FEATURE_NAMES,
        )
    legacy_clean_8 = ("prob_svm", "prob_bilstm", *CLEAN_STRUCTURAL_FEATURE_NAMES[:6])
    return build_meta_matrix_from_probs(
        prob_svm=prob_svm,
        prob_bilstm=prob_bilstm,
        texts=text_list,
        feature_names=legacy_clean_8,
    )


def predict_hybrid_components(
    texts: Sequence[str],
    svm_pipeline: Any,
    bilstm_model: BiLSTMTextClassifier,
    bilstm_vocab: Dict[str, int],
    bilstm_max_seq_len: int,
    hybrid_artifact: Dict[str, Any],
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Calcula probabilidades continuas de SVM, BiLSTM y Ensamble Híbrido v2."""
    text_list = [str(item) for item in texts]
    prob_svm = svm_pipeline.predict_proba(text_list)[:, 1].astype(np.float64)
    prob_bilstm = predict_bilstm_probabilities(
        model=bilstm_model,
        texts=text_list,
        vocab=bilstm_vocab,
        max_seq_len=bilstm_max_seq_len,
    )
    char_pipeline = hybrid_artifact.get("char_pipeline")
    prob_char = (
        char_pipeline.predict_proba(text_list)[:, 1].astype(np.float64)
        if char_pipeline is not None
        else None
    )
    feature_names = tuple(hybrid_artifact.get("feature_names", CLEAN_META_FEATURE_NAMES))
    meta_matrix = build_meta_matrix_from_probs(
        prob_svm=prob_svm,
        prob_bilstm=prob_bilstm,
        texts=text_list,
        feature_names=feature_names,
        prob_char=prob_char,
    )
    prob_hybrid = hybrid_artifact["model"].predict_proba(meta_matrix)[:, 1].astype(np.float64)
    return prob_svm, prob_bilstm, prob_hybrid


def train_char_subword_pipeline(
    train_texts: Sequence[str],
    train_labels: np.ndarray,
    random_state: int,
) -> Tuple[Pipeline, float]:
    """Entrena clasificador complementario char_wb (3-5 n-gramas) + LinearSVC Platt calibrado."""
    char_vec = TfidfVectorizer(
        analyzer="char_wb",
        ngram_range=(3, 5),
        max_features=20000,
        min_df=3,
        sublinear_tf=True,
    )
    char_svc = LinearSVC(
        C=1.0,
        class_weight="balanced",
        max_iter=3000,
        random_state=random_state,
        dual="auto",
    )
    char_clf = CalibratedClassifierCV(estimator=char_svc, method="sigmoid", cv=3)
    char_pipe = Pipeline([("tfidf", char_vec), ("classifier", char_clf)])

    t0 = time.perf_counter()
    char_pipe.fit(list(train_texts), train_labels)
    return char_pipe, round(time.perf_counter() - t0, 4)


def load_validation_split(val_path: Path) -> Tuple[List[str], np.ndarray, List[str]]:
    """Carga data/val.csv validando textos, etiquetas y fuente para análisis de sesgo."""
    if not val_path.exists():
        raise FileNotFoundError(f"No se encontró data/val.csv en: {val_path}")

    frame = pd.read_csv(val_path)
    if frame.empty:
        raise ValueError(f"El split de validación está vacío: {val_path}")

    text_col = next((col for col in ("email_text", "text", "body", "content") if col in frame.columns), None)
    label_col = next((col for col in ("label", "Category", "target", "class") if col in frame.columns), None)
    if text_col is None or label_col is None:
        raise KeyError(f"Columnas requeridas ausentes en {val_path}: {list(frame.columns)}")

    cleaned = frame.dropna(subset=[label_col]).copy()
    texts = cleaned[text_col].fillna("").astype(str).tolist()
    labels = cleaned[label_col].astype(int).to_numpy()
    sources = (
        cleaned["source"].fillna("unknown").astype(str).tolist()
        if "source" in cleaned.columns
        else ["unknown"] * len(labels)
    )
    print(f"[DATA] Val split cargado: {len(labels):,} correos (Phishing={int(np.sum(labels == 1)):,})")
    return texts, labels, sources


def compute_source_bias_diagnostics(
    sources: Sequence[str],
    labels: np.ndarray,
    full_features: np.ndarray,
) -> Dict[str, Any]:
    """Cuantifica por fuente el sesgo de formato/longitud en las 5 features excluidas."""
    frame = pd.DataFrame(full_features, columns=list(FULL_META_FEATURE_NAMES))
    frame["source"] = list(sources)
    frame["label"] = labels

    diagnostics: Dict[str, Any] = {}
    for source_name, group in frame.groupby("source", sort=True):
        diagnostics[str(source_name)] = {
            "count": int(len(group)),
            "label": int(group["label"].iloc[0]),
            "mean_uppercase_ratio": round(float(group["uppercase_ratio"].mean()), 6),
            "mean_char_len_log": round(float(group["char_len_log"].mean()), 6),
            "mean_word_count_log": round(float(group["word_count_log"].mean()), 6),
            "mean_html_tag_count": round(float(group["html_tag_count"].mean()), 6),
            "mean_exclamation_count": round(float(group["exclamation_count"].mean()), 6),
        }
    return diagnostics


def build_candidate_strategies(random_state: int) -> Dict[str, Callable[[], Any]]:
    """Define meta-clasificadores sin re-ponderación de clase (preserva calibración Bayes nivel 1)."""
    return {
        "HybridLogisticStacker": lambda: Pipeline([
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(
                C=1.0,
                max_iter=1000,
                random_state=random_state,
            )),
        ]),
        "HybridHistGB": lambda: HistGradientBoostingClassifier(
            max_iter=80,
            max_depth=3,
            learning_rate=0.05,
            min_samples_leaf=40,
            l2_regularization=5.0,
            random_state=random_state,
        ),
        "HybridRandomForest": lambda: RandomForestClassifier(
            n_estimators=300,
            max_depth=5,
            min_samples_leaf=5,
            max_features=0.7,
            random_state=random_state,
            n_jobs=1,
        ),
        "HybridExtraTrees": lambda: ExtraTreesClassifier(
            n_estimators=300,
            max_depth=6,
            min_samples_leaf=5,
            max_features=0.7,
            random_state=random_state,
            n_jobs=1,
        ),
        "HybridSoftVotingBlend": lambda: VotingClassifier(
            estimators=[
                ("lr", Pipeline([
                    ("scaler", StandardScaler()),
                    ("classifier", LogisticRegression(
                        C=1.0,
                        max_iter=1000,
                        random_state=random_state,
                    )),
                ])),
                ("et", ExtraTreesClassifier(
                    n_estimators=300,
                    max_depth=6,
                    min_samples_leaf=5,
                    max_features=0.7,
                    random_state=random_state,
                    n_jobs=1,
                )),
                ("rf", RandomForestClassifier(
                    n_estimators=300,
                    max_depth=5,
                    min_samples_leaf=5,
                    max_features=0.7,
                    random_state=random_state,
                    n_jobs=1,
                )),
            ],
            voting="soft",
            weights=[1, 2, 1],
        ),
    }


def _evaluate_fold(
    estimator: Any,
    train_features: np.ndarray,
    train_labels: np.ndarray,
    valid_features: np.ndarray,
    valid_labels: np.ndarray,
) -> Tuple[Dict[str, float], np.ndarray]:
    """Ajusta un estimador en un fold y retorna métricas de CV más probabilidades."""
    fit_start = time.perf_counter()
    estimator.fit(train_features, train_labels)
    fit_elapsed = time.perf_counter() - fit_start

    probs = estimator.predict_proba(valid_features)[:, 1]
    preds = (probs >= 0.5).astype(int)
    cm_array = confusion_matrix(valid_labels, preds, labels=[0, 1])
    tn_count, fp_count, fn_count, _ = (int(cell) for cell in cm_array.ravel())
    fpr_val = fp_count / (fp_count + tn_count) if (fp_count + tn_count) > 0 else 0.0

    metrics = {
        "accuracy": float(accuracy_score(valid_labels, preds)),
        "f1_macro": float(f1_score(valid_labels, preds, average="macro", zero_division=0)),
        "roc_auc": float(roc_auc_score(valid_labels, probs)),
        "log_loss": float(log_loss(valid_labels, np.clip(probs, 1e-6, 1.0 - 1e-6))),
        "precision_phishing": float(precision_score(valid_labels, preds, pos_label=1, zero_division=0)),
        "recall_phishing": float(recall_score(valid_labels, preds, pos_label=1, zero_division=0)),
        "fpr": float(fpr_val),
        "fp_count": fp_count,
        "fn_count": fn_count,
        "fit_time_seconds": float(fit_elapsed),
    }
    return metrics, probs


def optimize_cost_sensitive_threshold(
    labels: np.ndarray,
    oof_probs: np.ndarray,
    fn_cost: int = 5,
    fp_cost: int = 1,
) -> Dict[str, Any]:
    """Optimiza umbral en [0.35, 0.60] minimizando costo 5*FN + 1*FP sobre OOF de val.csv."""
    best_thr = 0.50
    best_cost = float("inf")
    best_dist = float("inf")

    for thr in np.linspace(0.35, 0.60, 51):
        preds = (oof_probs >= float(thr)).astype(int)
        cm = confusion_matrix(labels, preds, labels=[0, 1])
        tn_v, fp_v, fn_v, _ = (int(cell) for cell in cm.ravel())
        cost = (fn_cost * fn_v) + (fp_cost * fp_v)
        dist = abs(float(thr) - 0.50)
        if (cost < best_cost) or (cost == best_cost and dist < best_dist):
            best_cost = cost
            best_dist = dist
            best_thr = round(float(thr), 4)

    def _metrics_at(thr_val: float) -> Dict[str, Any]:
        preds = (oof_probs >= thr_val).astype(int)
        cm = confusion_matrix(labels, preds, labels=[0, 1])
        tn_v, fp_v, fn_v, tp_v = (int(cell) for cell in cm.ravel())
        return {
            "threshold": thr_val,
            "cost_5fn_1fp": int(5 * fn_v + fp_v),
            "f1_macro": round(float(f1_score(labels, preds, average="macro", zero_division=0)), 6),
            "recall_phishing": round(float(recall_score(labels, preds, pos_label=1, zero_division=0)), 6),
            "fpr": round(float(fp_v / (fp_v + tn_v) if (fp_v + tn_v) > 0 else 0.0), 6),
            "fp": fp_v,
            "fn": fn_v,
            "tp": tp_v,
            "tn": tn_v,
        }

    return {
        "decision_threshold": best_thr,
        "at_standard_050": _metrics_at(0.50),
        "at_cost_sensitive": _metrics_at(best_thr),
    }


def run_stratified_cv_comparison(
    meta_features: np.ndarray,
    labels: np.ndarray,
    cv_folds: int,
    random_state: int,
    suite_label: str,
) -> Tuple[Dict[str, Dict[str, Any]], str, float, np.ndarray]:
    """Compara estrategias híbridas con StratifiedKFold sobre val.csv y elige la mejor."""
    if cv_folds < 2:
        raise ValueError(f"cv_folds debe ser >= 2; recibido {cv_folds}")

    skf = StratifiedKFold(n_splits=cv_folds, shuffle=True, random_state=random_state)
    strategies = build_candidate_strategies(random_state)
    cv_results: Dict[str, Dict[str, Any]] = {}
    oof_map: Dict[str, np.ndarray] = {}
    suite_start = time.perf_counter()

    for strategy_name, builder in strategies.items():
        fold_metrics: List[Dict[str, Any]] = []
        oof_probs = np.zeros(len(labels), dtype=np.float64)
        for fold_idx, (train_idx, valid_idx) in enumerate(skf.split(meta_features, labels), start=1):
            estimator = clone(builder())
            metrics, valid_probs = _evaluate_fold(
                estimator=estimator,
                train_features=meta_features[train_idx],
                train_labels=labels[train_idx],
                valid_features=meta_features[valid_idx],
                valid_labels=labels[valid_idx],
            )
            oof_probs[valid_idx] = valid_probs
            metrics["fold"] = fold_idx
            fold_metrics.append(metrics)

        summary = _summarize_fold_metrics(fold_metrics)
        oof_map[strategy_name] = oof_probs
        cv_results[strategy_name] = {
            "summary": summary,
            "folds": [
                {
                    metric_key: (round(metric_val, 6) if isinstance(metric_val, float) else metric_val)
                    for metric_key, metric_val in row.items()
                }
                for row in fold_metrics
            ],
        }
        print(
            f"[CV {cv_folds}f | {suite_label}] {strategy_name:<22} | "
            f"F1-Macro={summary['f1_macro_mean']:.6f}±{summary['f1_macro_std']:.6f} | "
            f"FN_tot={summary['fn_total']} | FP_tot={summary['fp_total']} | "
            f"AUC={summary['roc_auc_mean']:.6f} | FPR={summary['fpr_mean']:.6f}"
        )

    best_name = max(
        cv_results.keys(),
        key=lambda name: (
            round(cv_results[name]["summary"]["f1_macro_mean"], 3),
            -cv_results[name]["summary"]["log_loss_mean"],
            cv_results[name]["summary"]["roc_auc_mean"],
            -cv_results[name]["summary"]["fn_total"],
        ),
    )
    elapsed_seconds = round(time.perf_counter() - suite_start, 4)
    print(f"[SELECCION | {suite_label}] Mejor estrategia en val.csv: {best_name}")
    return cv_results, best_name, elapsed_seconds, oof_map[best_name]


def _summarize_fold_metrics(fold_metrics: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Agrega media, desviación estándar, conteo FN/FP total y tiempo CV."""
    metric_keys = ("accuracy", "f1_macro", "roc_auc", "log_loss", "precision_phishing", "recall_phishing", "fpr")
    summary: Dict[str, Any] = {
        f"{key}_mean": round(float(np.mean([row[key] for row in fold_metrics])), 6)
        for key in metric_keys
    }
    summary.update({
        f"{key}_std": round(float(np.std([row[key] for row in fold_metrics])), 6)
        for key in metric_keys
    })
    summary["fn_total"] = int(sum(int(row["fn_count"]) for row in fold_metrics))
    summary["fp_total"] = int(sum(int(row["fp_count"]) for row in fold_metrics))
    summary["total_cv_fit_time_seconds"] = round(
        sum(float(row["fit_time_seconds"]) for row in fold_metrics),
        4,
    )
    return summary


def extract_xai_explainability(
    fitted_model: Any,
    model_name: str,
    meta_features: np.ndarray,
    labels: np.ndarray,
    feature_names: Sequence[str],
    random_state: int,
) -> Dict[str, Any]:
    """Calcula importancias de permutación y coeficientes/importancias nativas para XAI."""
    perm = permutation_importance(
        fitted_model,
        meta_features,
        labels,
        n_repeats=10,
        random_state=random_state,
        scoring="f1_macro",
    )

    logistic_ref = build_candidate_strategies(random_state)["HybridLogisticStacker"]()
    logistic_ref.fit(meta_features, labels)
    logistic_clf = logistic_ref.named_steps["classifier"]
    logistic_coefs = logistic_clf.coef_[0]

    native_importances = _extract_native_importances(fitted_model)
    feature_rows: List[Dict[str, Any]] = []
    for idx, feat_name in enumerate(feature_names):
        row: Dict[str, Any] = {
            "feature": feat_name,
            "permutation_importance_f1_mean": round(float(perm.importances_mean[idx]), 6),
            "permutation_importance_f1_std": round(float(perm.importances_std[idx]), 6),
            "logistic_standardized_coef": round(float(logistic_coefs[idx]), 6),
        }
        if native_importances is not None:
            row["native_importance_or_coef"] = round(float(native_importances[idx]), 6)
        feature_rows.append(row)

    feature_rows.sort(
        key=lambda entry: abs(entry["permutation_importance_f1_mean"]),
        reverse=True,
    )
    return {
        "winning_model": model_name,
        "ranking_metric": "permutation_importance_f1_macro_on_val",
        "logistic_intercept": round(float(logistic_clf.intercept_[0]), 6),
        "features_ranked": feature_rows,
    }


def _extract_native_importances(fitted_model: Any) -> Optional[np.ndarray]:
    """Obtiene coeficientes lineales o importancias nativas del estimador si existen."""
    if hasattr(fitted_model, "named_steps") and "classifier" in fitted_model.named_steps:
        return fitted_model.named_steps["classifier"].coef_[0]
    if hasattr(fitted_model, "feature_importances_"):
        return fitted_model.feature_importances_
    return None


def collect_versions() -> Dict[str, str]:
    """Recopila versiones exactas del entorno de ejecución."""
    return {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "cpu_count": str(os.cpu_count() or 0),
        "scikit_learn": sklearn.__version__,
        "torch": torch.__version__,
        "joblib": joblib.__version__,
        "pandas": pd.__version__,
        "numpy": np.__version__,
    }


def _build_ablation_section(
    full_cv: Dict[str, Dict[str, Any]],
    full_best_name: str,
    clean_cv: Dict[str, Dict[str, Any]],
    clean_best_name: str,
    bias_diagnostics: Dict[str, Any],
) -> Dict[str, Any]:
    """Construye la sección estructurada de ablación Set Completo vs Set Limpio Anti-Sesgo."""
    full_best = full_cv[full_best_name]["summary"]
    clean_best = clean_cv[clean_best_name]["summary"]
    delta_keys = ("accuracy_mean", "f1_macro_mean", "roc_auc_mean", "recall_phishing_mean", "fpr_mean")

    return {
        "hypothesis": (
            "Enron (79.1% de ham) viene pre-lowercased en Zenodo (uppercase_ratio=0.0000) "
            "y tiene menor longitud media que nazario/nigerian_fraud; excluir las 5 señales "
            "de formato/longitud elimina sesgo de formato de fuente sin degradar el desempeño."
        ),
        "excluded_bias_features": list(BIASED_FORMAT_FEATURE_NAMES),
        "source_format_bias_diagnostics_val": bias_diagnostics,
        "full_15_features": {
            "feature_names": list(FULL_META_FEATURE_NAMES),
            "best_model": full_best_name,
            "best_cv_summary": full_best,
            "cv_comparison": full_cv,
        },
        "clean_10_features_antibias": {
            "feature_names": list(CLEAN_META_FEATURE_NAMES),
            "best_model": clean_best_name,
            "best_cv_summary": clean_best,
            "cv_comparison": clean_cv,
        },
        "deltas_clean_minus_full": {
            key: round(float(clean_best[key] - full_best[key]), 6)
            for key in delta_keys
        },
        "selected_feature_set": "clean_10_features_antibias",
    }


def main() -> None:
    """Orquesta entrenamiento subword char_wb, ablación 15f vs 10f en val.csv y serialización."""
    args = parse_arguments()
    train_path = Path(args.train_path).resolve()
    val_path = Path(args.val_path).resolve()
    svm_path = Path(args.svm_model_path).resolve()
    bilstm_path = Path(args.bilstm_model_path).resolve()
    hybrid_model_path = Path(args.hybrid_model_path).resolve()
    hybrid_log_path = Path(args.hybrid_log_path).resolve()

    if not svm_path.exists():
        raise FileNotFoundError(f"No se encontró el modelo SVM en: {svm_path}")

    print("\n" + "=" * 84)
    print("ENTRENAMIENTO ENSAMBLE HIBRIDO v2 ANTI-SESGO (ABLACION 15 vs. 10 FEATURES EN VAL.CSV)")
    print("=" * 84)

    train_texts, train_labels, _ = load_validation_split(train_path)
    val_texts, val_labels, val_sources = load_validation_split(val_path)
    svm_pipeline = joblib.load(svm_path)
    bilstm_model, bilstm_vocab, bilstm_max_seq_len, _ = load_bilstm_checkpoint(bilstm_path)
    char_pipeline, char_fit_seconds = train_char_subword_pipeline(
        train_texts=train_texts,
        train_labels=train_labels,
        random_state=args.random_state,
    )
    print(f"[CHAR_WB] Subword TF-IDF (3-5) + LinearSVC calibrado entrenado en {char_fit_seconds:.2f}s")

    meta_start = time.perf_counter()
    prob_svm = svm_pipeline.predict_proba(val_texts)[:, 1].astype(np.float64)
    prob_char = char_pipeline.predict_proba(val_texts)[:, 1].astype(np.float64)
    prob_bilstm = predict_bilstm_probabilities(
        model=bilstm_model,
        texts=val_texts,
        vocab=bilstm_vocab,
        max_seq_len=bilstm_max_seq_len,
    )
    full_features = build_meta_matrix_from_probs(
        prob_svm=prob_svm,
        prob_char=prob_char,
        prob_bilstm=prob_bilstm,
        texts=val_texts,
        feature_names=FULL_META_FEATURE_NAMES,
    )
    clean_features = full_features[:, : len(CLEAN_META_FEATURE_NAMES)]
    meta_extraction_seconds = round(time.perf_counter() - meta_start, 4)
    print(
        f"[META] Extraídas matrices val.csv: full={full_features.shape}, "
        f"clean={clean_features.shape} ({meta_extraction_seconds:.2f}s)"
    )

    bias_diagnostics = compute_source_bias_diagnostics(val_sources, val_labels, full_features)
    print("\n--- Ablación 1/2: Set Completo (15 features) ---")
    full_cv, full_best_name, full_cv_seconds, _ = run_stratified_cv_comparison(
        meta_features=full_features,
        labels=val_labels,
        cv_folds=args.cv_folds,
        random_state=args.random_state,
        suite_label="Full-15",
    )

    print("\n--- Ablación 2/2: Set Limpio Anti-Sesgo (10 features) ---")
    clean_cv, clean_best_name, clean_cv_seconds, clean_oof_probs = run_stratified_cv_comparison(
        meta_features=clean_features,
        labels=val_labels,
        cv_folds=args.cv_folds,
        random_state=args.random_state,
        suite_label="Clean-10",
    )

    threshold_summary = optimize_cost_sensitive_threshold(val_labels, clean_oof_probs)
    best_thr = float(threshold_summary["decision_threshold"])
    print(f"[THRESHOLD] Optimo sensible al costo (5*FN + FP) en val.csv OOF: {best_thr:.4f}")

    final_builder = build_candidate_strategies(args.random_state)[clean_best_name]
    final_estimator = final_builder()
    fit_start = time.perf_counter()
    final_estimator.fit(clean_features, val_labels)
    final_fit_seconds = round(time.perf_counter() - fit_start, 4)

    xai_summary = extract_xai_explainability(
        fitted_model=final_estimator,
        model_name=clean_best_name,
        meta_features=clean_features,
        labels=val_labels,
        feature_names=CLEAN_META_FEATURE_NAMES,
        random_state=args.random_state,
    )

    versions = collect_versions()
    total_training_seconds = round(char_fit_seconds + clean_cv_seconds + final_fit_seconds, 4)
    ablation_section = _build_ablation_section(
        full_cv=full_cv,
        full_best_name=full_best_name,
        clean_cv=clean_cv,
        clean_best_name=clean_best_name,
        bias_diagnostics=bias_diagnostics,
    )

    artifact_payload: Dict[str, Any] = {
        "model": final_estimator,
        "char_pipeline": char_pipeline,
        "model_name": clean_best_name,
        "decision_threshold": best_thr,
        "feature_names": list(CLEAN_META_FEATURE_NAMES),
        "structural_feature_names": list(CLEAN_STRUCTURAL_FEATURE_NAMES),
        "ablation_policy": "clean_10_features_antibias",
        "base_models": {
            "svm_model_path": str(svm_path),
            "bilstm_model_path": str(bilstm_path),
        },
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "random_state": args.random_state,
            "val_samples": len(val_labels),
            "cv_folds": args.cv_folds,
            "decision_threshold_val": threshold_summary,
            "cv_summary": clean_cv[clean_best_name]["summary"],
            "library_versions": versions,
        },
    }

    hybrid_model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(artifact_payload, hybrid_model_path)
    model_size_mb = round(hybrid_model_path.stat().st_size / (1024 * 1024), 4)
    print(f"\n[MODELO] Ensamble limpio (10 features) guardado en: {hybrid_model_path} ({model_size_mb:.4f} MB)")

    training_log: Dict[str, Any] = {
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "random_state": args.random_state,
            "meta_training_split": "data/val.csv",
            "val_samples": len(val_labels),
            "cv_folds": args.cv_folds,
            "base_models": {
                "svm_model": "models/svm_pipeline.joblib",
                "char_subword_embedded": True,
                "bilstm_model": "models/bilstm_classifier.pt",
            },
            "library_versions": versions,
        },
        "feature_names": list(CLEAN_META_FEATURE_NAMES),
        "structural_feature_names": list(CLEAN_STRUCTURAL_FEATURE_NAMES),
        "timings_seconds": {
            "char_subword_fit": char_fit_seconds,
            "meta_feature_extraction_val": meta_extraction_seconds,
            "cv_full_15_total": full_cv_seconds,
            "cv_clean_10_total": clean_cv_seconds,
            "final_full_val_fit": final_fit_seconds,
            "training_time_seconds": total_training_seconds,
        },
        "ablation_study": ablation_section,
        "cv_comparison": clean_cv,
        "threshold_optimization_val": threshold_summary,
        "selected_model": {
            "name": clean_best_name,
            "feature_set": "clean_10_features_antibias",
            "decision_threshold": best_thr,
            "selection_criterion": "max(cv_f1_macro_mean, -fn_total, cv_roc_auc_mean) on clean 10-feature set",
            "cv_summary": clean_cv[clean_best_name]["summary"],
            "model_path": str(hybrid_model_path),
            "model_size_mb": model_size_mb,
        },
        "feature_explainability": xai_summary,
    }

    hybrid_log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(hybrid_log_path, "w", encoding="utf-8") as log_handle:
        json.dump(training_log, log_handle, indent=2, ensure_ascii=False)
    print(f"[JSON] Log del ensamble híbrido guardado en: {hybrid_log_path}")

    print("\n" + "=" * 84)
    print("EXPLICABILIDAD XAI — SET LIMPIO ANTI-SESGO (10 FEATURES EN VAL.CSV)")
    print("=" * 84)
    for rank_idx, feat_row in enumerate(xai_summary["features_ranked"], start=1):
        native_str = (
            f" | Native={feat_row['native_importance_or_coef']:+.4f}"
            if "native_importance_or_coef" in feat_row
            else ""
        )
        print(
            f"  {rank_idx:>2}. {feat_row['feature']:<20} | "
            f"PermF1={feat_row['permutation_importance_f1_mean']:+.6f} "
            f"(±{feat_row['permutation_importance_f1_std']:.6f}) | "
            f"LogitCoef={feat_row['logistic_standardized_coef']:+.4f}{native_str}"
        )
    print("=" * 84 + "\n")


if __name__ == "__main__":
    main()
