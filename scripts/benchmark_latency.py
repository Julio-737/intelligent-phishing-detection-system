#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Protocolo Uniforme de Latencia en CPU con Repeticiones, Longitudes y Aislamiento de Red (FO-06).

Evalúa en el mismo CPU local con batch_size=1, 20 correos de calentamiento descartados
y una muestra fija estratificada reproducible de N=200 correos de data/test.csv
repetida 3 veces (600 mediciones por modelo, random_state=42):
  1. Baseline (TF-IDF + LinearSVC Calibrado)
  2. BiLSTM Optimizado (PyTorch CPU)
  3. Ensamble Híbrido Anti-Sesgo (cómputo real SVM + BiLSTM + features estructurales + meta-clasificador)

Desglosa prep_ms, infer_ms y total_ms con mean, std, p50, p95 y p99, reporta consistencia
por repetición (per_repetition_p50_ms), estadísticas de longitud de entrada (input_length_stats)
y separación explícita de I/O de red (network_isolation) en reports/latency_benchmark.json.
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
import numpy as np
import pandas as pd
import sklearn
import torch
from sklearn.model_selection import train_test_split

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.train_bilstm import (  # noqa: E402
    BiLSTMTextClassifier,
    encode_texts,
    load_bilstm_checkpoint,
)
from scripts.train_hybrid import (  # noqa: E402
    CLEAN_META_FEATURE_NAMES,
    build_meta_matrix_from_probs,
)


def get_default_paths() -> Dict[str, Path]:
    """Calcula rutas base relativas al directorio raíz del proyecto IA."""
    return {
        "test_csv": PROJECT_ROOT / "data" / "test.csv",
        "svm_model": PROJECT_ROOT / "models" / "svm_pipeline.joblib",
        "bilstm_model": PROJECT_ROOT / "models" / "bilstm_classifier.pt",
        "hybrid_model": PROJECT_ROOT / "models" / "hybrid_ensemble.joblib",
        "latency_json": PROJECT_ROOT / "reports" / "latency_benchmark.json",
    }


def parse_arguments() -> argparse.Namespace:
    """Configura argumentos CLI del protocolo uniforme de latencia CPU."""
    defaults = get_default_paths()
    parser = argparse.ArgumentParser(
        description="Protocolo Uniforme de Benchmark de Latencia CPU (batch_size=1, repeticiones)",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--test-path", type=str, default=str(defaults["test_csv"]))
    parser.add_argument("--svm-model-path", type=str, default=str(defaults["svm_model"]))
    parser.add_argument("--bilstm-model-path", type=str, default=str(defaults["bilstm_model"]))
    parser.add_argument("--hybrid-model-path", type=str, default=str(defaults["hybrid_model"]))
    parser.add_argument("--output-json", type=str, default=str(defaults["latency_json"]))
    parser.add_argument("--sample-size", type=int, default=200)
    parser.add_argument("--repetitions", type=int, default=3)
    parser.add_argument("--warmup-size", type=int, default=20)
    parser.add_argument("--random-state", type=int, default=42)
    return parser.parse_args()


def load_benchmark_samples(
    test_path: Path,
    sample_size: int,
    warmup_size: int,
    random_state: int,
) -> Tuple[List[str], List[str]]:
    """Extrae muestra estratificada reproducible de N correos y 20 correos de calentamiento."""
    if not test_path.exists():
        raise FileNotFoundError(f"No se encontró data/test.csv en: {test_path}")
    if sample_size <= 0 or warmup_size <= 0:
        raise ValueError("sample_size y warmup_size deben ser positivos.")

    frame = pd.read_csv(test_path)
    text_col = next((col for col in ("email_text", "text", "body", "content") if col in frame.columns), None)
    if text_col is None:
        raise KeyError(f"No se encontró columna textual en {test_path}: {list(frame.columns)}")
    if len(frame) < sample_size + warmup_size:
        raise ValueError(
            f"test.csv tiene {len(frame)} filas; requiere al menos {sample_size + warmup_size}."
        )

    if "label" in frame.columns and frame["label"].nunique() >= 2:
        measured_df, remaining_df = train_test_split(
            frame,
            train_size=sample_size,
            stratify=frame["label"],
            random_state=random_state,
        )
    else:
        measured_df = frame.sample(n=sample_size, random_state=random_state)
        remaining_df = frame.drop(index=measured_df.index)

    warmup_df = remaining_df.sample(n=warmup_size, random_state=random_state)
    warmup_texts = warmup_df[text_col].fillna("").astype(str).tolist()
    measured_texts = measured_df[text_col].fillna("").astype(str).tolist()
    return warmup_texts, measured_texts


def _summarize_ms(values_ms: Sequence[float]) -> Dict[str, float]:
    """Calcula mean, std, p50, p95, p99, min y max en milisegundos."""
    values_array = np.asarray(values_ms, dtype=np.float64)
    return {
        "mean": round(float(np.mean(values_array)), 4),
        "std": round(float(np.std(values_array)), 4),
        "p50": round(float(np.percentile(values_array, 50)), 4),
        "p95": round(float(np.percentile(values_array, 95)), 4),
        "p99": round(float(np.percentile(values_array, 99)), 4),
        "min": round(float(np.min(values_array)), 4),
        "max": round(float(np.max(values_array)), 4),
    }


def _summarize_length_metric(lengths: Sequence[int]) -> Dict[str, float]:
    """Resume distribución de longitudes (min, mean, p50, p95, p99, max)."""
    length_array = np.asarray(lengths, dtype=np.float64)
    return {
        "min": int(np.min(length_array)),
        "mean": round(float(np.mean(length_array)), 2),
        "p50": round(float(np.percentile(length_array, 50)), 2),
        "p95": round(float(np.percentile(length_array, 95)), 2),
        "p99": round(float(np.percentile(length_array, 99)), 2),
        "max": int(np.max(length_array)),
    }


def compute_input_length_stats(measured_texts: Sequence[str]) -> Dict[str, Dict[str, float]]:
    """Calcula estadísticas de longitud en caracteres y palabras de la muestra medida."""
    if not measured_texts:
        raise ValueError("measured_texts no puede estar vacío.")
    char_lengths = [len(email_text) for email_text in measured_texts]
    word_counts = [len(email_text.split()) for email_text in measured_texts]
    return {
        "char_length": _summarize_length_metric(char_lengths),
        "word_count": _summarize_length_metric(word_counts),
    }


def _time_svm_single(svm_pipeline: Any, email_text: str) -> Tuple[float, float, float]:
    """Mide prep_ms (TF-IDF) e infer_ms (LinearSVC calibrado) para 1 correo."""
    vectorizer = svm_pipeline.named_steps["tfidf"]
    classifier = svm_pipeline.named_steps["classifier"]

    prep_start = time.perf_counter()
    tfidf_vec = vectorizer.transform([email_text])
    infer_start = time.perf_counter()
    prob = float(classifier.predict_proba(tfidf_vec)[0, 1])
    infer_end = time.perf_counter()

    prep_ms = (infer_start - prep_start) * 1000.0
    infer_ms = (infer_end - infer_start) * 1000.0
    return prep_ms, infer_ms, prob


def _time_bilstm_single(
    bilstm_model: BiLSTMTextClassifier,
    bilstm_vocab: Dict[str, int],
    bilstm_max_seq_len: int,
    email_text: str,
) -> Tuple[float, float, float]:
    """Mide prep_ms (tokenización/tensor) e infer_ms (forward+softmax) para 1 correo."""
    temp = float(getattr(bilstm_model, "temperature", 1.0))
    prep_start = time.perf_counter()
    encoded = encode_texts([email_text], vocab=bilstm_vocab, max_seq_len=bilstm_max_seq_len)
    infer_start = time.perf_counter()
    with torch.no_grad():
        logits = bilstm_model(encoded)
        prob = float(torch.softmax(logits / temp, dim=1)[0, 1].item())
    infer_end = time.perf_counter()

    prep_ms = (infer_start - prep_start) * 1000.0
    infer_ms = (infer_end - infer_start) * 1000.0
    return prep_ms, infer_ms, prob


def benchmark_svm(
    svm_pipeline: Any,
    warmup_texts: Sequence[str],
    measured_texts: Sequence[str],
    repetitions: int = 3,
) -> Dict[str, Any]:
    """Ejecuta protocolo uniforme CPU (batch=1) sobre Baseline SVM con repeticiones."""
    for warmup_text in warmup_texts:
        _time_svm_single(svm_pipeline, warmup_text)

    prep_list: List[float] = []
    infer_list: List[float] = []
    total_list: List[float] = []
    per_rep_p50: List[float] = []

    for _ in range(repetitions):
        rep_totals: List[float] = []
        for email_text in measured_texts:
            prep_ms, infer_ms, _ = _time_svm_single(svm_pipeline, email_text)
            total_ms = prep_ms + infer_ms
            prep_list.append(prep_ms)
            infer_list.append(infer_ms)
            total_list.append(total_ms)
            rep_totals.append(total_ms)
        per_rep_p50.append(round(float(np.percentile(rep_totals, 50)), 4))

    return {
        "model_name": "Baseline (TF-IDF + LinearSVC Calibrado)",
        "total_measurements": len(total_list),
        "per_repetition_p50_ms": per_rep_p50,
        "prep_ms": _summarize_ms(prep_list),
        "infer_ms": _summarize_ms(infer_list),
        "total_ms": _summarize_ms(total_list),
    }


def benchmark_bilstm(
    bilstm_model: BiLSTMTextClassifier,
    bilstm_vocab: Dict[str, int],
    bilstm_max_seq_len: int,
    warmup_texts: Sequence[str],
    measured_texts: Sequence[str],
    repetitions: int = 3,
) -> Dict[str, Any]:
    """Ejecuta protocolo uniforme CPU (batch=1) sobre BiLSTM Optimizado con repeticiones."""
    bilstm_model.eval()
    for warmup_text in warmup_texts:
        _time_bilstm_single(bilstm_model, bilstm_vocab, bilstm_max_seq_len, warmup_text)

    prep_list: List[float] = []
    infer_list: List[float] = []
    total_list: List[float] = []
    per_rep_p50: List[float] = []

    for _ in range(repetitions):
        rep_totals: List[float] = []
        for email_text in measured_texts:
            prep_ms, infer_ms, _ = _time_bilstm_single(
                bilstm_model, bilstm_vocab, bilstm_max_seq_len, email_text
            )
            total_ms = prep_ms + infer_ms
            prep_list.append(prep_ms)
            infer_list.append(infer_ms)
            total_list.append(total_ms)
            rep_totals.append(total_ms)
        per_rep_p50.append(round(float(np.percentile(rep_totals, 50)), 4))

    return {
        "model_name": "Modelo Avanzado (PyTorch BiLSTM Optimizado)",
        "total_measurements": len(total_list),
        "per_repetition_p50_ms": per_rep_p50,
        "prep_ms": _summarize_ms(prep_list),
        "infer_ms": _summarize_ms(infer_list),
        "total_ms": _summarize_ms(total_list),
    }


def _time_hybrid_single(
    svm_pipeline: Any,
    bilstm_model: BiLSTMTextClassifier,
    bilstm_vocab: Dict[str, int],
    bilstm_max_seq_len: int,
    hybrid_estimator: Any,
    feature_names: Sequence[str],
    email_text: str,
    char_pipeline: Any = None,
) -> Dict[str, float]:
    """Mide la cadena end-to-end del ensamble híbrido (SVM + Char + BiLSTM + IoC + meta)."""
    svm_prep_ms, svm_infer_ms, prob_svm = _time_svm_single(svm_pipeline, email_text)
    char_prep_ms, char_infer_ms = 0.0, 0.0
    prob_char_arr = None
    if char_pipeline is not None:
        char_prep_ms, char_infer_ms, prob_char = _time_svm_single(char_pipeline, email_text)
        prob_char_arr = np.array([prob_char], dtype=np.float64)

    bilstm_prep_ms, bilstm_infer_ms, prob_bilstm = _time_bilstm_single(
        bilstm_model, bilstm_vocab, bilstm_max_seq_len, email_text
    )

    struct_start = time.perf_counter()
    meta_row = build_meta_matrix_from_probs(
        prob_svm=np.array([prob_svm], dtype=np.float64),
        prob_bilstm=np.array([prob_bilstm], dtype=np.float64),
        texts=[email_text],
        feature_names=feature_names,
        prob_char=prob_char_arr,
    )
    struct_end = time.perf_counter()

    meta_start = time.perf_counter()
    _ = hybrid_estimator.predict_proba(meta_row)[0, 1]
    meta_end = time.perf_counter()

    struct_ms = (struct_end - struct_start) * 1000.0
    meta_infer_ms = (meta_end - meta_start) * 1000.0
    total_prep_ms = svm_prep_ms + char_prep_ms + bilstm_prep_ms + struct_ms
    total_infer_ms = svm_infer_ms + char_infer_ms + bilstm_infer_ms + meta_infer_ms

    return {
        "prep_ms": total_prep_ms,
        "infer_ms": total_infer_ms,
        "total_ms": total_prep_ms + total_infer_ms,
        "svm_total_ms": svm_prep_ms + svm_infer_ms,
        "char_total_ms": char_prep_ms + char_infer_ms,
        "bilstm_total_ms": bilstm_prep_ms + bilstm_infer_ms,
        "structural_extract_ms": struct_ms,
        "meta_classifier_infer_ms": meta_infer_ms,
    }


def _summarize_hybrid_breakdown(records: List[Dict[str, float]]) -> Dict[str, Any]:
    """Resume latencias por componente interno del Ensamble Híbrido."""
    return {
        key: _summarize_ms([row[key] for row in records])
        for key in (
            "svm_total_ms",
            "char_total_ms",
            "bilstm_total_ms",
            "structural_extract_ms",
            "meta_classifier_infer_ms",
        )
    }


def benchmark_hybrid(
    svm_pipeline: Any,
    bilstm_model: BiLSTMTextClassifier,
    bilstm_vocab: Dict[str, int],
    bilstm_max_seq_len: int,
    hybrid_artifact: Dict[str, Any],
    warmup_texts: Sequence[str],
    measured_texts: Sequence[str],
    repetitions: int = 3,
) -> Dict[str, Any]:
    """Ejecuta protocolo uniforme CPU (batch=1) sobre Ensamble Híbrido con repeticiones."""
    hybrid_estimator = hybrid_artifact["model"]
    char_pipeline = hybrid_artifact.get("char_pipeline")
    feature_names = tuple(hybrid_artifact.get("feature_names", CLEAN_META_FEATURE_NAMES))

    for warmup_text in warmup_texts:
        _time_hybrid_single(
            svm_pipeline,
            bilstm_model,
            bilstm_vocab,
            bilstm_max_seq_len,
            hybrid_estimator,
            feature_names,
            warmup_text,
            char_pipeline=char_pipeline,
        )

    records: List[Dict[str, float]] = []
    per_rep_p50: List[float] = []
    for _ in range(repetitions):
        rep_records = [
            _time_hybrid_single(
                svm_pipeline,
                bilstm_model,
                bilstm_vocab,
                bilstm_max_seq_len,
                hybrid_estimator,
                feature_names,
                email_text,
                char_pipeline=char_pipeline,
            )
            for email_text in measured_texts
        ]
        records.extend(rep_records)
        per_rep_p50.append(
            round(float(np.percentile([row["total_ms"] for row in rep_records], 50)), 4)
        )

    return {
        "model_name": f"Modelo Optimizado (Híbrido {hybrid_artifact.get('model_name', 'Stacking')})",
        "feature_count": len(feature_names),
        "feature_names": list(feature_names),
        "total_measurements": len(records),
        "per_repetition_p50_ms": per_rep_p50,
        "prep_ms": _summarize_ms([row["prep_ms"] for row in records]),
        "infer_ms": _summarize_ms([row["infer_ms"] for row in records]),
        "total_ms": _summarize_ms([row["total_ms"] for row in records]),
        "component_breakdown_ms": _summarize_hybrid_breakdown(records),
    }


def run_uniform_cpu_benchmark(
    test_path: Path,
    svm_path: Path,
    bilstm_path: Path,
    hybrid_path: Path,
    sample_size: int = 200,
    repetitions: int = 3,
    warmup_size: int = 20,
    random_state: int = 42,
) -> Dict[str, Any]:
    """Ejecuta el protocolo completo con repeticiones y retorna el payload JSON de latencia CPU."""
    if repetitions <= 0:
        raise ValueError("repetitions debe ser un entero positivo.")
    for required_path in (test_path, svm_path, bilstm_path, hybrid_path):
        if not required_path.exists():
            raise FileNotFoundError(f"Artefacto requerido ausente: {required_path}")

    warmup_texts, measured_texts = load_benchmark_samples(
        test_path=test_path,
        sample_size=sample_size,
        warmup_size=warmup_size,
        random_state=random_state,
    )
    input_length_stats = compute_input_length_stats(measured_texts)

    svm_pipeline = joblib.load(svm_path)
    bilstm_model, bilstm_vocab, bilstm_max_seq_len, _ = load_bilstm_checkpoint(bilstm_path)
    hybrid_artifact = joblib.load(hybrid_path)

    svm_stats = benchmark_svm(
        svm_pipeline, warmup_texts, measured_texts, repetitions=repetitions
    )
    bilstm_stats = benchmark_bilstm(
        bilstm_model,
        bilstm_vocab,
        bilstm_max_seq_len,
        warmup_texts,
        measured_texts,
        repetitions=repetitions,
    )
    hybrid_stats = benchmark_hybrid(
        svm_pipeline,
        bilstm_model,
        bilstm_vocab,
        bilstm_max_seq_len,
        hybrid_artifact,
        warmup_texts,
        measured_texts,
        repetitions=repetitions,
    )

    return {
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "protocol": "uniform_cpu_batch_1_repeated",
            "batch_size": 1,
            "warmup_samples_discarded": warmup_size,
            "measured_samples": sample_size,
            "repetitions": repetitions,
            "total_measurements_per_model": sample_size * repetitions,
            "sampling_strategy": "stratified_by_label",
            "sampling_source": "data/test.csv",
            "random_state": random_state,
            "sla_threshold_ms": 150.0,
            "input_length_stats": input_length_stats,
            "network_isolation": {
                "network_io_ms": 0.0,
                "note": (
                    "Local CPU inference strictly isolated from IMAP SSL network I/O; "
                    "network retrieval runs asynchronously in app/email_gateway.py"
                ),
            },
            "hardware": {
                "device": "cpu",
                "cpu_count": int(os.cpu_count() or 0),
                "torch_num_threads": int(torch.get_num_threads()),
                "platform": platform.platform(),
            },
            "versions": {
                "python": sys.version.split()[0],
                "scikit_learn": sklearn.__version__,
                "torch": torch.__version__,
                "joblib": joblib.__version__,
            },
        },
        "models": {
            "baseline_svm": svm_stats,
            "bilstm_optimized": bilstm_stats,
            "hybrid_ensemble": hybrid_stats,
        },
    }


def main() -> None:
    """Ejecuta el benchmark uniforme de latencia CPU y exporta reports/latency_benchmark.json."""
    args = parse_arguments()
    output_path = Path(args.output_json).resolve()

    print("\n" + "=" * 92)
    print(
        f"FO-06: PROTOCOLO UNIFORME DE LATENCIA EN CPU "
        f"(BATCH_SIZE=1, N={args.sample_size}x{args.repetitions}={args.sample_size * args.repetitions}, "
        f"WARMUP={args.warmup_size})"
    )
    print("=" * 92)

    payload = run_uniform_cpu_benchmark(
        test_path=Path(args.test_path).resolve(),
        svm_path=Path(args.svm_model_path).resolve(),
        bilstm_path=Path(args.bilstm_model_path).resolve(),
        hybrid_path=Path(args.hybrid_model_path).resolve(),
        sample_size=args.sample_size,
        repetitions=args.repetitions,
        warmup_size=args.warmup_size,
        random_state=args.random_state,
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=False)
    print(f"[JSON] Benchmark de latencia guardado en: {output_path}\n")

    length_stats = payload["metadata"]["input_length_stats"]
    print(
        f"  Input lengths (N={args.sample_size}): "
        f"chars p50={length_stats['char_length']['p50']} (p95={length_stats['char_length']['p95']}, "
        f"max={length_stats['char_length']['max']}) | "
        f"words p50={length_stats['word_count']['p50']} (p95={length_stats['word_count']['p95']}, "
        f"max={length_stats['word_count']['max']})"
    )
    for model_key, stats in payload["models"].items():
        tot = stats["total_ms"]
        prep = stats["prep_ms"]
        inf = stats["infer_ms"]
        print(
            f"  {model_key:<18} | Total mean={tot['mean']:.3f} ± {tot['std']:.3f} ms | "
            f"p50={tot['p50']:.3f} | p95={tot['p95']:.3f} | p99={tot['p99']:.3f} | "
            f"rep_p50={stats['per_repetition_p50_ms']} | "
            f"(prep p50={prep['p50']:.3f}, infer p50={inf['p50']:.3f})"
        )
    print("=" * 92 + "\n")


if __name__ == "__main__":
    main()
