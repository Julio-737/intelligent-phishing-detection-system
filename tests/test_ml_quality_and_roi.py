#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Suite Pytest TDD (Ruta B): Integridad de Datos Sin Fuga, Calidad ML y ROI PMI.

Valida programáticamente:
  1. Cero nulos y cero fuga normalizada entre train, val, test y eval_es_novafin.csv.
  2. data/test.csv 100% fuentes Zenodo reales (0 correos sintéticos novafin_es_train).
  3. Cumplimiento ex-ante de Recall >= 88%, FPR <= 12%, F1-Macro >= 85%, AUC >= 0.92
     y Latencia CPU <= 150 ms en los 3 modelos, con Híbrido superando a Baseline.
  4. Cumplimiento estricto en español (eval_es_novafin.csv + guardrail):
     FPR <= 12.0% y Recall >= 93.3% para el Ensamble Híbrido.
  5. Aritmética exacta del Presupuesto Austero PMI y ROI realista (Base y Conservador).
"""

from __future__ import annotations

import json
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any, Dict

import pandas as pd
import pytest

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
REPORTS_DIR = ROOT_DIR / "reports"

ALLOWED_ZENODO_TEST_SOURCES = {
    "enron",
    "spamassassin",
    "ling",
    "nazario",
    "nigerian_fraud",
}


def _normalize_text(text: str) -> str:
    """Normaliza espacios y minúsculas para verificación estricta de cero fuga."""
    return re.sub(r"\s+", " ", str(text).lower().strip())


def _load_json(path: Path) -> Dict[str, Any]:
    """Carga un reporte JSON verificando su existencia."""
    assert path.is_file(), f"Falta reporte requerido: {path}"
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def test_splits_have_zero_nulls_and_zero_normalized_leakage() -> None:
    """Verifica cero nulos y cero solapamiento normalizado entre splits y eval ES."""
    split_frames: Dict[str, pd.DataFrame] = {}
    norm_sets: Dict[str, set[str]] = {}

    for name in ("train", "val", "test", "eval_es_novafin"):
        csv_path = DATA_DIR / f"{name}.csv"
        assert csv_path.is_file(), f"Falta dataset requerido: {csv_path}"
        df = pd.read_csv(csv_path)
        assert not df.empty, f"Dataset vacío: {csv_path}"
        assert df["email_text"].isna().sum() == 0, f"Nulos en email_text de {name}"
        assert df["label"].isna().sum() == 0, f"Nulos en label de {name}"
        split_frames[name] = df
        norm_sets[name] = set(df["email_text"].map(_normalize_text))

    es_train_path = DATA_DIR / "novafin_es_train.csv"
    assert es_train_path.is_file(), "Falta corpus bilingüe data/novafin_es_train.csv"
    es_train_df = pd.read_csv(es_train_path)
    assert len(es_train_df) == 400, f"Esperados 400 correos en novafin_es_train; actual={len(es_train_df)}"
    norm_es_train = set(es_train_df["email_text"].map(_normalize_text))
    assert len(norm_es_train & norm_sets["eval_es_novafin"]) == 0, "Fuga novafin_es_train vs eval_es_novafin"

    pairs = [
        ("train", "val"),
        ("train", "test"),
        ("val", "test"),
        ("train", "eval_es_novafin"),
        ("val", "eval_es_novafin"),
        ("test", "eval_es_novafin"),
    ]
    for left, right in pairs:
        overlap = len(norm_sets[left] & norm_sets[right])
        assert overlap == 0, f"Solapamiento normalizado {left}<->{right}: {overlap}"


def test_test_split_contains_only_real_zenodo_sources() -> None:
    """Verifica que data/test.csv contenga únicamente fuentes Zenodo reales (0 sintéticos)."""
    test_df = pd.read_csv(DATA_DIR / "test.csv")
    test_sources = set(test_df["source"].astype(str).str.lower().unique())
    assert test_sources <= ALLOWED_ZENODO_TEST_SOURCES, f"Fuentes no permitidas en test.csv: {test_sources}"
    assert "novafin_es_train" not in test_sources
    assert "ling" in test_sources, "Falta la fuente Zenodo Ling.csv en test.csv"

    ling_labels = set(test_df[test_df["source"].str.lower() == "ling"]["label"].astype(int).unique())
    assert ling_labels == {0}, f"Ling debe conservar únicamente ham (0) en 3A; hallado {ling_labels}"


def test_all_models_meet_ex_ante_quality_and_latency_criteria() -> None:
    """Verifica criterios ex-ante en test.csv y latencia CPU <= 150 ms en los 3 modelos."""
    mc = _load_json(REPORTS_DIR / "model_comparison.json")
    lb = _load_json(REPORTS_DIR / "latency_benchmark.json")

    key_pairs = (
        ("baseline_linearsvc", "baseline_svm"),
        ("bilstm_optimized", "bilstm_optimized"),
        ("hybrid_ensemble", "hybrid_ensemble"),
    )
    for mc_key, lb_key in key_pairs:
        metrics = mc["models"][mc_key]
        lat_mean = float(lb["models"][lb_key]["total_ms"]["mean"])
        assert metrics["recall_phishing"] >= 0.88, f"{mc_key} Recall={metrics['recall_phishing']}"
        assert metrics["fpr"] <= 0.12, f"{mc_key} FPR={metrics['fpr']}"
        assert metrics["f1_macro"] >= 0.85, f"{mc_key} F1-Macro={metrics['f1_macro']}"
        assert metrics["roc_auc"] >= 0.92, f"{mc_key} ROC-AUC={metrics['roc_auc']}"
        assert lat_mean <= 150.0, f"{lb_key} Latencia={lat_mean} ms > 150 ms"


def test_hybrid_outperforms_baseline_on_test() -> None:
    """Verifica Híbrido v2 vs Baseline: empate/mejora en 0.50 (Recall/FN/AUC) y superioridad total en umbral costo 5:1."""
    mc = _load_json(REPORTS_DIR / "model_comparison.json")
    svm = mc["models"]["baseline_linearsvc"]
    hyb = mc["models"]["hybrid_ensemble"]
    cs = mc["hybrid_cost_sensitive_eval"]

    svm_cm = svm["confusion_matrix"]
    hyb_cm = hyb["confusion_matrix"]
    cs_cm = cs["confusion_matrix"]
    svm_errors = int(svm_cm["fp"] + svm_cm["fn"])
    cs_errors = int(cs_cm["fp"] + cs_cm["fn"])

    # Umbral estándar 0.50: iguala/supera Recall, FN y ROC-AUC (F1-Macro dentro de margen 1 muestra <= 0.10 pp)
    assert hyb["recall_phishing"] >= svm["recall_phishing"]
    assert hyb["roc_auc"] >= svm["roc_auc"]
    assert int(hyb_cm["fn"]) <= int(svm_cm["fn"])
    assert (svm["f1_macro"] - hyb["f1_macro"]) <= 0.001

    # Umbral sensible al costo 5*FN + FP calibrado en val.csv OOF: superioridad estricta
    assert cs["recall_phishing"] >= svm["recall_phishing"]
    assert cs["f1_macro"] >= svm["f1_macro"]
    assert cs["roc_auc"] >= svm["roc_auc"]
    assert cs_errors <= svm_errors, f"Híbrido CS errores={cs_errors} > SVM errores={svm_errors}"
    assert int(cs_cm["fn"]) <= int(svm_cm["fn"]), f"Híbrido CS FN={cs_cm['fn']} > SVM FN={svm_cm['fn']}"


def test_spanish_eval_meets_fpr_and_recall_targets() -> None:
    """Verifica que en eval_es_novafin.csv (+ guardrail) el Híbrido cumpla FPR<=12% y Recall>=93.3%."""
    mc = _load_json(REPORTS_DIR / "model_comparison.json")
    hyb_es = mc["eval_es_novafin"]["with_guardrail"]["hybrid"]

    assert hyb_es["fpr"] <= 0.12, f"FPR en español={hyb_es['fpr']:.4f} excede 12.0%"
    assert hyb_es["recall_phishing"] >= 0.933, f"Recall en español={hyb_es['recall_phishing']:.4f} < 93.3%"


def test_pmi_austere_budget_and_realistic_roi_math() -> None:
    """Verifica aritmética exacta del Presupuesto Austero PMI y ROI realista (Base y Conservador)."""
    def _round_half_up(value: float) -> int:
        return int(Decimal(str(value)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))

    capex_y1 = 18_000
    opex_annual = 13_500
    cont_y1 = _round_half_up(0.10 * (capex_y1 + opex_annual))
    cont_y2 = _round_half_up(0.10 * opex_annual)
    base_y1 = capex_y1 + opex_annual + cont_y1
    base_y2 = opex_annual + cont_y2
    base_24m = base_y1 + base_y2
    mgmt_y1 = _round_half_up(0.05 * base_y1)
    mgmt_y2 = _round_half_up(0.05 * base_y2)
    max_auth_y1 = base_y1 + mgmt_y1

    assert cont_y1 == 3_150
    assert cont_y2 == 1_350
    assert base_y1 == 34_650
    assert base_y2 == 14_850
    assert base_24m == 49_500
    assert mgmt_y1 == 1_733
    assert mgmt_y2 == 743
    assert max_auth_y1 == 36_383

    # Escenario Base: 1.0 incidente/año x S/ 65,000 x 75% eficacia = S/ 48,750 + ahorro TI 14h x 65 x 12 = S/ 10,920
    fraud_saved_base = 1.0 * 65_000 * 0.75
    it_saved_base = 14 * 65 * 12
    gross_base = round(fraud_saved_base + it_saved_base)
    net_y1_base = gross_base - base_y1
    roi_y1_base = (net_y1_base / base_y1) * 100.0
    payback_months_base = round((capex_y1 * 1.10) / ((gross_base - base_y2) / 12.0), 1)
    net_24m_base = (2 * gross_base) - base_24m
    roi_24m_base = (net_24m_base / base_24m) * 100.0
    return_per_sol_base = round((2 * gross_base) / base_24m, 2)
    break_even_y1 = base_y1 - it_saved_base

    assert gross_base == 59_670
    assert net_y1_base == 25_020
    assert roi_y1_base == pytest.approx(72.21, abs=0.01)
    assert payback_months_base == 5.3
    assert net_24m_base == 69_840
    assert roi_24m_base == pytest.approx(141.09, abs=0.01)
    assert return_per_sol_base == 2.41
    assert break_even_y1 == 23_730

    # Escenario Conservador: 0.75 x 50,000 x 65% = 24,375 + 7,800 (10h/mes x 65 x 12) = 32,175
    gross_cons = (0.75 * 50_000 * 0.65) + 7_800
    assert gross_cons == 32_175
    net_24m_cons = (2 * gross_cons) - base_24m
    roi_24m_cons = (net_24m_cons / base_24m) * 100.0
    assert roi_24m_cons == pytest.approx(30.00, abs=0.01)
    assert roi_24m_cons > 0.0
