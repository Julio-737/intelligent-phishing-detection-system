#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Suite Pytest / RDD: Verificación del Motor de Triaje y Guardrail Contextual (ADR-002).
Valida los 3 modelos reales (Ensamble Híbrido 8f, LinearSVC Calibrado, BiLSTM Optimizado)
junto con app/triage_engine.py.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, Tuple

import pytest

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.main import PRESET_EMAILS, load_model_bundle  # noqa: E402
from app.triage_engine import (  # noqa: E402
    apply_contextual_guardrail,
    classify_triage_risk,
    extract_heuristics,
    predict_engine_probability,
)


@pytest.fixture(scope="module")
def model_bundle() -> Dict[str, Any]:
    """Carga una sola vez los 3 modelos reales entrenados desde models/."""
    bundle = load_model_bundle()
    assert bundle["available_engines"]["hybrid"], "Faltan artefactos para el ensamble híbrido."
    assert bundle["available_engines"]["svm"], "Falta models/svm_pipeline.joblib."
    assert bundle["available_engines"]["bilstm"], "Falta models/bilstm_classifier.pt."
    return bundle


def _evaluate_text(
    text: str,
    engine_key: str,
    bundle: Dict[str, Any],
) -> Tuple[float, float, bool, bool, str]:
    """Ejecuta inferencia cruda + heurísticas + guardrail + triaje ADR-002."""
    p_raw, _ = predict_engine_probability(text, engine_key, bundle)
    heuristics = extract_heuristics(text)
    p_eff, guardrail_active, has_zero_iocs = apply_contextual_guardrail(
        p_phishing_raw=p_raw,
        heuristics=heuristics,
        threshold_high=0.75,
        threshold_low=0.35,
    )
    triage = classify_triage_risk(p_eff, threshold_low=0.35, threshold_high=0.75)
    return p_raw, p_eff, guardrail_active, has_zero_iocs, triage["level"]


@pytest.mark.parametrize("engine_key", ["hybrid", "svm", "bilstm"])
def test_oov_spanish_without_iocs_is_low_risk(
    model_bundle: Dict[str, Any],
    engine_key: str,
) -> None:
    """Correos legítimos en español OOV sin IoCs deben modularse a BAJO."""
    text = (
        "Noticia Buenos días compañero, El presente correo es para reconfirmar "
        "la elección en el patrón de diseño elejido"
    )
    _, p_eff, _, has_zero_iocs, level = _evaluate_text(text, engine_key, model_bundle)
    assert has_zero_iocs is True
    assert p_eff <= 0.35
    assert level == "BAJO"


@pytest.mark.parametrize("engine_key", ["hybrid", "svm", "bilstm"])
def test_trusted_institutional_url_is_low_risk(
    model_bundle: Dict[str, Any],
    engine_key: str,
) -> None:
    """Flujos con dominio institucional verificado (cavali.com.pe) deben dar BAJO."""
    text = "Favor revisar comprobante en https://cavali.com.pe/factura/492"
    _, p_eff, _, _, level = _evaluate_text(text, engine_key, model_bundle)
    assert p_eff <= 0.35
    assert level == "BAJO"


@pytest.mark.parametrize("engine_key", ["hybrid", "svm", "bilstm"])
def test_direct_ip_and_dangerous_ext_is_high_risk(
    model_bundle: Dict[str, Any],
    engine_key: str,
) -> None:
    """URL con IP numérica directa y ejecutable .exe debe escalar a ALTO (>= 0.85)."""
    text = "Descargar parche http://185.220.101.5/token.exe"
    _, p_eff, guardrail_active, _, level = _evaluate_text(text, engine_key, model_bundle)
    assert guardrail_active is False
    assert p_eff >= 0.85
    assert level == "ALTO"


@pytest.mark.parametrize("engine_key", ["hybrid", "svm", "bilstm"])
def test_preset_1_legitimate_invoice_is_low_risk(
    model_bundle: Dict[str, Any],
    engine_key: str,
) -> None:
    """Preset 1 (Factura legítima NovaFin sin IoCs) debe resultar en BAJO."""
    preset1 = f"{PRESET_EMAILS[1]['subject']} {PRESET_EMAILS[1]['body']}"
    _, p_eff, _, _, level = _evaluate_text(preset1, engine_key, model_bundle)
    assert p_eff < 0.35
    assert level == "BAJO"


@pytest.mark.parametrize("engine_key", ["hybrid", "svm"])
def test_preset_2_suspicious_notification_is_medium_risk(
    model_bundle: Dict[str, Any],
    engine_key: str,
) -> None:
    """Preset 2 (typosquatting sin IoC armado) debe quedar en banda MEDIO en Híbrido y SVM."""
    preset2 = f"{PRESET_EMAILS[2]['subject']} {PRESET_EMAILS[2]['body']}"
    _, p_eff, _, _, level = _evaluate_text(preset2, engine_key, model_bundle)
    assert 0.35 <= p_eff < 0.75
    assert level == "MEDIO"


@pytest.mark.parametrize("engine_key", ["hybrid", "svm", "bilstm"])
def test_preset_3_spear_phishing_is_high_risk(
    model_bundle: Dict[str, Any],
    engine_key: str,
) -> None:
    """Preset 3 (Spear phishing con urgencia, typosquatting y .exe) debe dar ALTO."""
    preset3 = f"{PRESET_EMAILS[3]['subject']} {PRESET_EMAILS[3]['body']}"
    _, p_eff, _, _, level = _evaluate_text(preset3, engine_key, model_bundle)
    assert p_eff >= 0.75
    assert level == "ALTO"


def test_guardrail_rejects_invalid_inputs() -> None:
    """Valida fail-fast de probabilidades y umbrales fuera de rango."""
    with pytest.raises(ValueError):
        apply_contextual_guardrail(-0.1, {})
    with pytest.raises(ValueError):
        apply_contextual_guardrail(0.5, {}, threshold_low=0.8, threshold_high=0.4)


def main() -> None:
    """Ejecución directa vía CLI del módulo de pruebas."""
    raise SystemExit(pytest.main([__file__, "-v"]))


if __name__ == "__main__":
    main()
