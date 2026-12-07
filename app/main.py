#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
========================================================================================
TRABAJO FINAL: INTELIGENCIA ARTIFICIAL (38350) · UTP SJL · CICLO 2026-2
PROYECTO: SENTINELPHISH · NOVAFIN SOLUCIONES FINANCIERAS S.A.C.
MÓDULO: APLICACIÓN WEB INTERACTIVA Y MOTOR DE TRIAJE EN TIEMPO REAL (FASE 4)
========================================================================================

DESCRIPCIÓN:
    Aplicación interactiva Streamlit 1.28+ para la detección, inferencia en tiempo real
    y triaje automatizado en 3 niveles de severidad de correos electrónicos corporativos.
    Diseñado para el entorno operativo de NovaFin Soluciones Financieras S.A.C. (Fintech
    de microcréditos y factoring digital, 45 colaboradores).

ARQUITECTURA DE INFERENCIA:
    - Motor Predeterminado: Ensamble Híbrido Anti-Sesgo 8f (models/hybrid_ensemble.joblib)
      combinando LinearSVC Calibrado + BiLSTM Optimizado + 6 señales estructurales limpias
    - Motores Seleccionables: Ensamble Híbrido 8f, Baseline LinearSVC, PyTorch BiLSTM
    - Capa de triaje probabilístico post-inferencia (ADR-002):
        * P(phishing) < 0.35          -> Riesgo BAJO (Tránsito operativo normal)
        * 0.35 <= P(phishing) < 0.75  -> Riesgo MEDIO (Cuarentena y confirmación telefónica)
        * P(phishing) >= 0.75         -> Riesgo ALTO (Bloqueo inmediato y alerta SOC/TI)
    - Motor de explicabilidad heurística (XAI) y guardrail contextual en app/triage_engine.py

AUTORES (EQUIPO UTP):
    - Oré, Flavio · Líder Técnico & Arquitectura IA
    - Huaman, Julio · Ingeniería de Datos & Evaluación
    - Zumaeta, Javier · Integración MVP & Gobernanza

DOCENTE:
    - Prof. Jimmy Ramos
========================================================================================
"""

import html
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.email_gateway import fetch_inbox_emails
from app.triage_engine import (
    CLEAN_STRUCTURAL_FEATURE_NAMES,
    MULTILINGUAL_URGENCY_LEXICON,
    TRUSTED_DOMAINS,
    apply_contextual_guardrail,
    classify_triage_risk,
    extract_clean_structural_vector,
    extract_heuristics,
    inspect_urls,
    predict_engine_probability,
    prepare_email_for_inference,
)
from scripts.train_bilstm import load_bilstm_checkpoint


# ======================================================================================
# 1. DESIGN SYSTEM CORPORATIVO (ANTI-AI-SLOP)
# ======================================================================================

CUSTOM_CSS = """
<style>
    /* ----------------------------------------------------------------------------------
       DESIGN SYSTEM: SWISS TYPOGRAPHY & EXECUTIVE SLATE TOKENS
       ---------------------------------------------------------------------------------- */
    :root {
        --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
        --font-mono: ui-monospace, "SF Mono", "Geist Mono", "JetBrains Mono", Consolas, monospace;
        --surface-base: #ffffff;
        --surface-raised: #f8fafc;
        --surface-subtle: #f1f5f9;
        --border-hairline: 1px solid rgba(15, 23, 42, 0.08);
        --text-main: #0f172a;
        --text-muted: #64748b;
    }

    /* Global reset */
    html, body, [class*="css"] {
        font-family: var(--font-sans);
        color: var(--text-main);
    }

    .block-container {
        padding-top: 1.8rem;
        padding-bottom: 2.5rem;
        max-width: 1240px;
    }

    /* App Header */
    .app-header {
        margin-bottom: 1.25rem;
        padding-bottom: 0.85rem;
        border-bottom: 1px solid #e2e8f0;
    }
    .app-header-title {
        font-size: 1.65rem;
        font-weight: 700;
        color: #0f172a;
        letter-spacing: -0.025em;
        line-height: 1.25;
        display: flex;
        align-items: center;
        gap: 0.6rem;
    }
    .app-header-subtitle {
        font-size: 0.92rem;
        font-weight: 400;
        color: #64748b;
        margin-top: 0.25rem;
    }

    /* Executive Triage Card */
    .triage-card {
        border-radius: 8px;
        padding: 1.25rem 1.4rem;
        margin-top: 1.2rem;
        margin-bottom: 1.2rem;
        border: 1px solid;
        border-left-width: 4px;
        box-shadow: 0 1px 3px 0 rgba(15, 23, 42, 0.03);
    }
    .triage-low {
        background-color: #f0fdf4;
        border-color: #bbf7d0;
        border-left-color: #16a34a;
        color: #166534;
    }
    .triage-medium {
        background-color: #fffbeb;
        border-color: #fde68a;
        border-left-color: #d97706;
        color: #92400e;
    }
    .triage-high {
        background-color: #fef2f2;
        border-color: #fecaca;
        border-left-color: #dc2626;
        color: #991b1b;
    }

    .triage-header-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 0.75rem;
        margin-bottom: 0.85rem;
    }

    .triage-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        padding: 0.25rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.82rem;
        font-weight: 700;
        letter-spacing: 0.04em;
    }
    .triage-pill-low {
        background-color: #dcfce7;
        color: #166534;
        border: 1px solid #86efac;
    }
    .triage-pill-medium {
        background-color: #fef3c7;
        color: #92400e;
        border: 1px solid #fcd34d;
    }
    .triage-pill-high {
        background-color: #fee2e2;
        color: #991b1b;
        border: 1px solid #fca5a5;
    }

    .triage-telemetry-mono {
        font-family: var(--font-mono);
        font-size: 0.84rem;
        color: #475569;
        display: inline-flex;
        align-items: center;
        gap: 0.6rem;
    }

    .triage-action-text {
        font-size: 1.05rem;
        font-weight: 600;
        line-height: 1.45;
        margin-bottom: 0.45rem;
    }

    .triage-status-line {
        font-size: 0.88rem;
        opacity: 0.9;
    }

    .triage-guardrail-inline {
        margin-top: 0.85rem;
        padding-top: 0.75rem;
        border-top: 1px dashed rgba(22, 101, 52, 0.25);
        display: flex;
        align-items: center;
        gap: 0.5rem;
        font-size: 0.84rem;
        font-weight: 600;
    }

    /* Telemetry & Clean Bar */
    .telemetry-clean-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 0.75rem 1rem;
        margin: 0.75rem 0;
        font-size: 0.85rem;
        color: #475569;
    }
    .telemetry-items-group {
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    .telemetry-item strong {
        color: #0f172a;
        font-family: var(--font-mono);
    }
    .telemetry-clean-badge {
        background: #f0fdf4;
        border: 1px solid #bbf7d0;
        color: #166534;
        font-size: 0.75rem;
        font-weight: 600;
        padding: 0.2rem 0.6rem;
        border-radius: 9999px;
    }

    /* Threat Indicator Badges (IOCs) */
    .ioc-badge {
        display: inline-block;
        padding: 0.2rem 0.55rem;
        border-radius: 4px;
        font-family: var(--font-mono);
        font-size: 0.8rem;
        font-weight: 600;
        margin-right: 0.35rem;
        margin-bottom: 0.35rem;
    }
    .ioc-badge-keyword {
        background-color: #fee2e2;
        color: #991b1b;
        border: 1px solid #fca5a5;
    }
    .ioc-badge-url {
        background-color: #e0f2fe;
        color: #0369a1;
        border: 1px solid #bae6fd;
    }
    .ioc-badge-ext {
        background-color: #ffedd5;
        color: #9a3412;
        border: 1px solid #fed7aa;
    }
    .ioc-badge-clean {
        background-color: #f0fdf4;
        color: #166534;
        border: 1px solid #bbf7d0;
    }

    /* Streamlit Metric Overrides */
    [data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 0.85rem 1rem;
        box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.03);
    }
    [data-testid="stMetricValue"] {
        font-family: var(--font-mono);
        font-size: 1.35rem;
        font-weight: 600;
        color: #0f172a;
    }
    [data-testid="stMetricLabel"] {
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.03em;
        color: #64748b;
    }

    /* Sidebar Executive Card */
    .sidebar-brand-card {
        background: #0f172a;
        border: 1px solid #1e293b;
        border-radius: 8px;
        padding: 1rem;
        margin-bottom: 1.2rem;
    }
    .sidebar-brand-title {
        font-size: 0.95rem;
        font-weight: 700;
        color: #f8fafc;
        letter-spacing: -0.01em;
    }
    .sidebar-brand-badge {
        display: inline-block;
        margin-top: 0.35rem;
        padding: 0.15rem 0.5rem;
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-radius: 4px;
        font-size: 0.72rem;
        font-weight: 600;
        color: #cbd5e1;
        letter-spacing: 0.02em;
        text-transform: uppercase;
    }
    .sidebar-brand-desc {
        font-size: 0.78rem;
        color: #94a3b8;
        margin-top: 0.5rem;
        line-height: 1.4;
    }

    /* Sidebar Spec Card */
    .sidebar-spec-card {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 0.85rem;
        font-size: 0.8rem;
        margin-bottom: 1.2rem;
    }
    .sidebar-spec-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.25rem 0;
        border-bottom: 1px solid #f1f5f9;
    }
    .sidebar-spec-row:last-child {
        border-bottom: none;
    }
    .sidebar-spec-label {
        color: #64748b;
    }
    .sidebar-spec-val {
        font-family: var(--font-mono);
        font-weight: 600;
        color: #0f172a;
    }

    /* Streamlit Button Styling */
    .stButton button[kind="primary"] {
        background-color: #0f172a;
        color: #ffffff;
        border: 1px solid #0f172a;
        border-radius: 6px;
        font-weight: 600;
        letter-spacing: -0.01em;
        transition: all 0.15s ease-in-out;
    }
    .stButton button[kind="primary"]:hover {
        background-color: #1e293b;
        border-color: #1e293b;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    .stButton button[kind="secondary"] {
        background-color: #ffffff;
        color: #0f172a;
        border: 1px solid #e2e8f0;
        border-radius: 6px;
        font-weight: 500;
        transition: all 0.15s ease-in-out;
    }
    .stButton button[kind="secondary"]:hover {
        background-color: #f8fafc;
        border-color: #cbd5e1;
    }

    /* Segmented Navigation Control & Fallback */
    div[data-testid="stSegmentedControl"] {
        margin-bottom: 1.2rem;
    }
    div[data-testid="stSegmentedControl"] > div {
        background: #f1f5f9 !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 8px !important;
        padding: 0.25rem !important;
        gap: 0.35rem !important;
        display: inline-flex !important;
        width: fit-content !important;
    }
    div[data-testid="stSegmentedControl"] button {
        background: transparent !important;
        color: #64748b !important;
        font-weight: 500 !important;
        font-size: 0.88rem !important;
        border: 1px solid transparent !important;
        border-radius: 6px !important;
        padding: 0.45rem 1.15rem !important;
        transition: all 0.15s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: none !important;
    }
    div[data-testid="stSegmentedControl"] button:hover {
        color: #0f172a !important;
        background: rgba(255, 255, 255, 0.6) !important;
    }
    div[data-testid="stSegmentedControl"] button[aria-checked="true"],
    div[data-testid="stSegmentedControl"] button[data-selected="true"],
    div[data-testid="stSegmentedControl"] button[aria-pressed="true"],
    div[data-testid="stSegmentedControl"] [aria-checked="true"] {
        background: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.08) !important;
        color: #0f172a !important;
        font-weight: 600 !important;
    }

    div[data-testid="stRadio"] > div[role="radiogroup"] {
        display: flex;
        gap: 0.35rem;
        background: #f1f5f9;
        padding: 0.25rem;
        border-radius: 8px;
        border: 1px solid #e2e8f0;
        width: fit-content;
        margin-bottom: 1.2rem;
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] > label {
        background: transparent;
        padding: 0.45rem 1.15rem;
        border-radius: 6px;
        border: 1px solid transparent;
        margin: 0;
        cursor: pointer;
        transition: all 0.15s cubic-bezier(0.4, 0, 0.2, 1);
        font-size: 0.88rem;
        font-weight: 500;
        color: #64748b;
        display: inline-flex;
        align-items: center;
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] > label:hover {
        color: #0f172a;
        background: rgba(255, 255, 255, 0.6);
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] > label:has(input:checked) {
        background: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        color: #0f172a !important;
        font-weight: 600 !important;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.08) !important;
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] label div[data-testid="stMarkdownContainer"] {
        color: inherit !important;
        font-weight: inherit !important;
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] label div:first-child:not([data-testid="stMarkdownContainer"]) {
        display: none !important;
    }
</style>
"""


# ======================================================================================
# 2. CATÁLOGO DE MOTORES, TELEMETRÍA REAL Y CARGA EN CACHÉ (@st.cache_resource)
# ======================================================================================

ENGINE_SPECS: Dict[str, Dict[str, str]] = {
    "hybrid": {
        "selector_label": "Ensamble Híbrido v2 (Predeterminado)",
        "short_name": "Ensamble Híbrido v2",
        "comparison_key": "hybrid_ensemble",
        "latency_key": "hybrid_ensemble",
        "calibration_note": "Meta-Clasificador Stacking (10f)",
        "artifact_relpath": "models/hybrid_ensemble.joblib",
    },
    "svm": {
        "selector_label": "Baseline (LinearSVC Calibrado)",
        "short_name": "LinearSVC Calibrado",
        "comparison_key": "baseline_linearsvc",
        "latency_key": "baseline_svm",
        "calibration_note": "Calibración Isotónica (5-fold)",
        "artifact_relpath": "models/svm_pipeline.joblib",
    },
    "bilstm": {
        "selector_label": "BiLSTM Optimizado (PyTorch)",
        "short_name": "PyTorch BiLSTM",
        "comparison_key": "bilstm_optimized",
        "latency_key": "bilstm_optimized",
        "calibration_note": "Early Stopping + Class Weights",
        "artifact_relpath": "models/bilstm_classifier.pt",
    },
}


def resolve_project_path(relative_path: str) -> Path:
    """Resuelve rutas de modelos o reportes respecto a la raíz del proyecto IA."""
    candidates = [
        PROJECT_ROOT / relative_path,
        Path.cwd() / relative_path,
        Path.cwd() / "coursework" / "2026-2-final-term" / "ia" / relative_path,
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return candidates[0]


def resolve_model_path() -> Path:
    """Retorna la ruta al modelo baseline SVM para compatibilidad con utilidades."""
    return resolve_project_path("models/svm_pipeline.joblib")


def _load_json_safe(relative_path: str) -> Dict[str, Any]:
    """Lee un archivo JSON de reportes si existe y es válido; de lo contrario retorna {}."""
    json_path = resolve_project_path(relative_path)
    if not json_path.is_file():
        return {}
    try:
        with open(json_path, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except Exception:
        return {}


@st.cache_data(show_spinner=False)
def load_benchmark_telemetry() -> Dict[str, Any]:
    """Carga dinámicamente las métricas reales y latencias desde reports/*.json."""
    return {
        "model_comparison": _load_json_safe("reports/model_comparison.json"),
        "latency_benchmark": _load_json_safe("reports/latency_benchmark.json"),
        "dataset_audit": _load_json_safe("reports/dataset_audit.json"),
    }


@st.cache_resource(show_spinner=False)
def load_model_bundle() -> Dict[str, Any]:
    """Carga en memoria los 3 modelos entrenados (SVM, BiLSTM y Ensamble Híbrido 8f)."""
    bundle: Dict[str, Any] = {
        "svm_pipeline": None,
        "bilstm_model": None,
        "bilstm_vocab": None,
        "bilstm_max_seq_len": None,
        "hybrid_artifact": None,
        "errors": {},
        "paths": {
            "svm": resolve_project_path("models/svm_pipeline.joblib"),
            "bilstm": resolve_project_path("models/bilstm_classifier.pt"),
            "hybrid": resolve_project_path("models/hybrid_ensemble.joblib"),
        },
    }

    svm_path = bundle["paths"]["svm"]
    if svm_path.is_file():
        try:
            bundle["svm_pipeline"] = joblib.load(svm_path)
        except Exception as exc:
            bundle["errors"]["svm"] = str(exc)

    bilstm_path = bundle["paths"]["bilstm"]
    if bilstm_path.is_file():
        try:
            bilstm_model, bilstm_vocab, bilstm_max_seq_len, _ = load_bilstm_checkpoint(bilstm_path)
            bundle["bilstm_model"] = bilstm_model
            bundle["bilstm_vocab"] = bilstm_vocab
            bundle["bilstm_max_seq_len"] = bilstm_max_seq_len
        except Exception as exc:
            bundle["errors"]["bilstm"] = str(exc)

    hybrid_path = bundle["paths"]["hybrid"]
    if hybrid_path.is_file():
        try:
            bundle["hybrid_artifact"] = joblib.load(hybrid_path)
        except Exception as exc:
            bundle["errors"]["hybrid"] = str(exc)

    has_svm = bundle["svm_pipeline"] is not None
    has_bilstm = bundle["bilstm_model"] is not None
    has_hybrid = bundle["hybrid_artifact"] is not None
    bundle["available_engines"] = {
        "svm": has_svm,
        "bilstm": has_bilstm,
        "hybrid": has_svm and has_bilstm and has_hybrid,
    }
    return bundle


# ======================================================================================
# 3-4. MOTOR DE HEURÍSTICAS, GUARDRAIL Y TRIAJE IMPORTADO DESDE app/triage_engine.py
# ======================================================================================


# ======================================================================================
# 5. CASOS DE PRUEBA PREDEFINIDOS (CORPORATIVOS NOVAFIN)
# ======================================================================================

PRESET_EMAILS = {
    1: {
        "name": "Factura de microcrédito legítima",
        "badge": "Esperado: Riesgo Bajo",
        "subject": "Factura de microcrédito y liquidación de factoring - Operaciones NovaFin #4892",
        "body": (
            "Estimado equipo de operaciones de NovaFin Soluciones Financieras,\n\n"
            "Se adjunta la constancia de liquidación y transferencia de la factura negociable "
            "F001-492 a CAVALI correspondiente a la cartera de microcréditos de clientes pyme.\n"
            "Thanks and regards, attached please find the signed settlement agreement and payment "
            "confirmation doc. Please let me know if you have any questions or require additional "
            "contract details.\n\n"
            "Atentamente,\n"
            "Área de Operaciones y Factoring Digital - NovaFin S.A.C."
        )
    },
    2: {
        "name": "Notificación sospechosa con enlace externo",
        "badge": "Esperado: Riesgo Medio",
        "subject": "Notificación de actualización y revisión de saldo operativo",
        "body": (
            "Estimado cliente de NovaFin Soluciones Financieras,\n\n"
            "Please review our updated operational settlement terms and policy statements. "
            "Attached please find the summary document. We kindly ask you to verify your registered "
            "contact info or visit http://portal-servicios-novafin.net/terminos-2026. "
            "If you have questions please call your advisor.\n\n"
            "Thanks, Customer Service Team."
        )
    },
    3: {
        "name": "Spear phishing crítico de suplantación bancaria y urgencia",
        "badge": "Esperado: Riesgo Alto",
        "subject": "URGENTE: Bloqueo inmediato de cuenta y token digital NovaFin",
        "body": (
            "ALERTA DE SEGURIDAD CRÍTICA: Su cuenta corporativa en NovaFin Soluciones Financieras "
            "será suspendida en 15 minutos debido a accesos no autorizados desde una ubicación anómala.\n\n"
            "Ingrese de inmediato a http://portal-novafin-seguridad-alerta.com/login-verificar "
            "y descargue la actualización urgente token_patch.exe para verificar su identidad "
            "y evitar el bloqueo definitivo de sus fondos corporativos y líneas de microcrédito."
        )
    }
}


def load_preset_callback(preset_id: int):
    """Callback para transferir el ejemplo seleccionado al session_state y cambiar al simulador."""
    preset = PRESET_EMAILS[preset_id]
    st.session_state["email_subject"] = preset["subject"]
    st.session_state["email_body"] = preset["body"]
    st.session_state["manual_email_subject"] = preset["subject"]
    st.session_state["manual_email_body"] = preset["body"]
    st.session_state["main_view_mode"] = "Simulador de Correo"
    st.session_state["main_view_selector"] = "Simulador de Correo"


def clear_form_callback():
    """Callback para reiniciar los campos de entrada."""
    st.session_state["email_subject"] = ""
    st.session_state["email_body"] = ""
    st.session_state["manual_email_subject"] = ""
    st.session_state["manual_email_body"] = ""
    st.session_state["main_view_mode"] = "Simulador de Correo"
    st.session_state["main_view_selector"] = "Simulador de Correo"


# ======================================================================================
# 6. RENDERIZADO DE COMPONENTES VISUALES Y TRIAJE INTERACTIVO
# ======================================================================================

def _get_engine_telemetry(
    engine_key: str,
    telemetry: Dict[str, Any],
) -> Dict[str, Any]:
    """Extrae métricas reales y latencias CPU desde reports/*.json para el motor activo."""
    spec = ENGINE_SPECS[engine_key]
    comp_models = telemetry.get("model_comparison", {}).get("models", {})
    lat_models = telemetry.get("latency_benchmark", {}).get("models", {})
    comp_entry = comp_models.get(spec["comparison_key"], {})
    lat_entry = lat_models.get(spec["latency_key"], {}).get("total_ms", {})
    return {"comparison": comp_entry, "latency": lat_entry}


def _format_pct(value: Optional[float]) -> str:
    """Formatea una proporción [0, 1] como porcentaje o N/D si falta."""
    return f"{value * 100:.2f}%" if isinstance(value, (int, float)) else "N/D"


def _format_ms(value: Optional[float]) -> str:
    """Formatea una latencia en milisegundos o N/D si falta."""
    return f"{value:.2f} ms" if isinstance(value, (int, float)) else "N/D"


def _build_sidebar_spec_html(engine_key: str, telemetry: Dict[str, Any]) -> str:
    """Construye la tarjeta HTML del sidebar con métricas dinámicas desde reports/*.json."""
    spec = ENGINE_SPECS[engine_key]
    stats = _get_engine_telemetry(engine_key, telemetry)
    comp = stats["comparison"]
    lat = stats["latency"]

    accuracy_str = _format_pct(comp.get("accuracy"))
    f1_str = _format_pct(comp.get("f1_macro"))
    recall_str = _format_pct(comp.get("recall_phishing"))
    fpr_str = _format_pct(comp.get("fpr"))
    roc_val = comp.get("roc_auc")
    roc_str = f"{roc_val:.4f}" if isinstance(roc_val, (int, float)) else "N/D"
    p50_val = lat.get("p50", comp.get("latency_p50_ms"))
    mean_val = lat.get("mean", comp.get("latency_mean_ms"))
    lat_str = f"{_format_ms(p50_val)} / {_format_ms(mean_val)}"

    return f"""
        <div class="sidebar-spec-card">
            <div class="sidebar-spec-row">
                <span class="sidebar-spec-label">Motor Activo</span>
                <span class="sidebar-spec-val">{html.escape(spec['short_name'])}</span>
            </div>
            <div class="sidebar-spec-row">
                <span class="sidebar-spec-label">Exactitud (Test)</span>
                <span class="sidebar-spec-val">{accuracy_str}</span>
            </div>
            <div class="sidebar-spec-row">
                <span class="sidebar-spec-label">F1-Score Macro</span>
                <span class="sidebar-spec-val">{f1_str}</span>
            </div>
            <div class="sidebar-spec-row">
                <span class="sidebar-spec-label">Recall Phishing</span>
                <span class="sidebar-spec-val">{recall_str}</span>
            </div>
            <div class="sidebar-spec-row">
                <span class="sidebar-spec-label">Latencia p50 / Media</span>
                <span class="sidebar-spec-val">{lat_str}</span>
            </div>
            <div class="sidebar-spec-row">
                <span class="sidebar-spec-label">ROC-AUC</span>
                <span class="sidebar-spec-val">{roc_str}</span>
            </div>
            <div class="sidebar-spec-row">
                <span class="sidebar-spec-label">Tasa Falsos Pos.</span>
                <span class="sidebar-spec-val">{fpr_str}</span>
            </div>
        </div>
    """


def _render_triage_summary_card(
    triage: Dict[str, Any],
    p_phishing: float,
    confidence_pct: float,
    latency_ms: float,
    guardrail_active: bool,
    engine_key: str,
) -> None:
    """Renderiza la tarjeta ejecutiva unificada y los 3 KPIs de inferencia."""
    safe_action = html.escape(triage["action"])
    safe_status = html.escape(triage["operational_status"])
    level_lower = triage["level"].lower()
    spec = ENGINE_SPECS[engine_key]

    guardrail_inline_html = ""
    if guardrail_active:
        guardrail_inline_html = (
            '<div class="triage-guardrail-inline">'
            '<span>Guardrail Anti-Sesgo Activo: Flujo verificado institucionalmente o sin IoCs '
            'en corpus multilingüe. Modulación aplicada.</span>'
            '</div>'
        )

    st.markdown(
        f"""
        <div class="triage-card {triage['css_class']}">
            <div class="triage-header-row">
                <span class="triage-pill triage-pill-{level_lower}">
                    <span>{triage['icon']}</span> RIESGO {triage['level']}
                </span>
                <span class="triage-telemetry-mono">
                    <span>Motor: <strong>{html.escape(spec['short_name'])}</strong></span>
                    <span>·</span>
                    <span>P(Phishing): <strong>{p_phishing * 100:.2f}%</strong></span>
                    <span>·</span>
                    <span>Confianza: <strong>{confidence_pct:.2f}%</strong></span>
                    <span>·</span>
                    <span>Latencia: <strong>{latency_ms:.2f} ms</strong></span>
                </span>
            </div>
            <div class="triage-action-text">{safe_action}</div>
            <div class="triage-status-line">
                <strong>Gateway NovaFin:</strong> {safe_status}
            </div>
            {guardrail_inline_html}
        </div>
        """,
        unsafe_allow_html=True,
    )

    m_col1, m_col2, m_col3 = st.columns(3)
    delta_label = (
        "Modulado por Guardrail"
        if guardrail_active
        else f"{'+' if p_phishing >= 0.5 else ''}{(p_phishing - 0.5) * 100:.1f}% vs base"
    )
    m_col1.metric(
        label="Probabilidad de Phishing",
        value=f"{p_phishing * 100:.2f}%",
        delta=delta_label,
        delta_color="off" if guardrail_active else "inverse",
    )
    m_col2.metric(
        label="Confianza del Modelo",
        value=f"{confidence_pct:.2f}%",
        delta=spec["calibration_note"],
        delta_color="off",
    )
    m_col3.metric(
        label="Latencia de Inferencia",
        value=f"{latency_ms:.2f} ms",
        delta="Tiempo real en CPU local",
        delta_color="off",
    )


def _render_xai_indicators(heuristics: Dict[str, Any]) -> None:
    """Renderiza el panel de explicabilidad XAI (URLs, urgencia multilingüe y extensiones)."""
    st.markdown("#### Indicadores de Amenaza y Telemetría")
    has_threats = (
        heuristics["num_urls"] > 0
        or len(heuristics["urgency_keywords"]) > 0
        or len(heuristics["dangerous_extensions"]) > 0
        or len(heuristics.get("bec_signals", [])) > 0
    )

    if not has_threats:
        st.markdown(
            """
            <div class="telemetry-clean-bar">
                <div class="telemetry-items-group">
                    <span class="telemetry-item"><strong>0</strong> Enlaces sospechosos</span>
                    <span>·</span>
                    <span class="telemetry-item"><strong>0</strong> Patrones de urgencia</span>
                    <span>·</span>
                    <span class="telemetry-item"><strong>0</strong> Extensiones riesgosas</span>
                </div>
                <span class="telemetry-clean-badge">Zero IoCs Detectados</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    h_col1, h_col2, h_col3 = st.columns(3)
    with h_col1:
        _render_url_column(heuristics)
    with h_col2:
        _render_urgency_column(heuristics)
    with h_col3:
        _render_extensions_column(heuristics)


def _render_url_column(heuristics: Dict[str, Any]) -> None:
    """Renderiza la columna XAI de URLs detectadas."""
    st.markdown("**Enlaces y Destinos Web**")
    if heuristics["num_urls"] == 0:
        st.markdown('<span class="ioc-badge ioc-badge-clean">0 Enlaces detectados</span>', unsafe_allow_html=True)
        return
    for item in heuristics["url_details"]:
        st.code(item["url"], language="text")
        if item["category"] == "suspicious":
            badge_cls = "ioc-badge-keyword"
        elif item["category"] == "trusted":
            badge_cls = "ioc-badge-clean"
        else:
            badge_cls = "ioc-badge-url"
        st.markdown(
            f'<span class="ioc-badge {badge_cls}">{html.escape(item["badge_label"])}</span>',
            unsafe_allow_html=True,
        )


def _render_urgency_column(heuristics: Dict[str, Any]) -> None:
    """Renderiza la columna XAI de léxico coercitivo multilingüe y señales BEC."""
    st.markdown("**Patrones de Urgencia y BEC**")
    keywords = heuristics["urgency_keywords"]
    bec_signals = heuristics.get("bec_signals", [])
    if not keywords and not bec_signals:
        st.markdown('<span class="ioc-badge ioc-badge-clean">0 Patrones coercitivos/BEC</span>', unsafe_allow_html=True)
        return
    if keywords:
        st.caption(f"{len(keywords)} términos críticos:")
        badges_html = " ".join(
            f'<span class="ioc-badge ioc-badge-keyword">{html.escape(keyword)}</span>'
            for keyword in keywords
        )
        st.markdown(badges_html, unsafe_allow_html=True)
    if bec_signals:
        st.caption(f"{len(bec_signals)} señales BEC sutil:")
        bec_html = " ".join(
            f'<span class="ioc-badge ioc-badge-keyword">{html.escape(sig)}</span>'
            for sig in bec_signals
        )
        st.markdown(bec_html, unsafe_allow_html=True)


def _render_extensions_column(heuristics: Dict[str, Any]) -> None:
    """Renderiza la columna XAI de extensiones de archivo peligrosas."""
    st.markdown("**Archivos y Extensiones Riesgosas**")
    extensions = heuristics["dangerous_extensions"]
    if not extensions:
        st.markdown('<span class="ioc-badge ioc-badge-clean">0 Extensiones sospechosas</span>', unsafe_allow_html=True)
        return
    st.caption("Extensiones encontradas:")
    ext_html = " ".join(
        f'<span class="ioc-badge ioc-badge-ext">{html.escape(extension)}</span>'
        for extension in extensions
    )
    st.markdown(ext_html, unsafe_allow_html=True)


def _render_technical_expander(
    combined_text: str,
    heuristics: Dict[str, Any],
    engine_key: str,
    component_probs: Dict[str, float],
    telemetry: Dict[str, Any],
    html_sanitized: bool,
) -> None:
    """Renderiza inspección técnica con texto saneado, vector estructural y métricas reales."""
    spec = ENGINE_SPECS[engine_key]
    splits = telemetry.get("dataset_audit", {}).get("splits", {})
    train_total = splits.get("train", {}).get("total")
    val_total = splits.get("val", {}).get("total")
    test_total = splits.get("test", {}).get("total")
    structural_vec = extract_clean_structural_vector(combined_text)

    with st.expander("Inspección Técnica de Pipeline y Texto Normalizado", expanded=False):
        c_p1, c_p2 = st.columns([2, 1])
        with c_p1:
            sanitized_note = " | HTML saneado" if html_sanitized else ""
            st.caption(
                f"Longitud: {heuristics['char_count']} caracteres "
                f"({heuristics['word_count']} palabras){sanitized_note}."
            )
            st.text_area(
                "Texto limpio ingresado al motor de inferencia:",
                value=combined_text,
                height=120,
                disabled=True,
                key=f"tech_text_{engine_key}_{len(combined_text)}",
            )
        with c_p2:
            probs_lines = "\n".join(
                f"- `{name}`: `{val * 100:.2f}%`"
                for name, val in component_probs.items()
            )
            struct_lines = ", ".join(
                f"{name}={int(val)}"
                for name, val in zip(CLEAN_STRUCTURAL_FEATURE_NAMES, structural_vec)
            )
            train_str = f"{train_total:,}" if isinstance(train_total, int) else "N/D"
            val_str = f"{val_total:,}" if isinstance(val_total, int) else "N/D"
            test_str = f"{test_total:,}" if isinstance(test_total, int) else "N/D"
            st.markdown(
                f"""
                **Especificaciones del Motor ({spec['short_name']}):**
                - `Artefacto`: `{spec['artifact_relpath']}`
                - `Splits Corpus`: Train `{train_str}` · Val `{val_str}` · Test `{test_str}`
                - `Señales Limpias (7f)`: `{struct_lines}`

                **Probabilidades Crudas:**
                {probs_lines}
                """
            )


def render_triage_dashboard(
    email_subject: str,
    email_body: str,
    model_bundle: Dict[str, Any],
    engine_key: str,
    telemetry: Dict[str, Any],
    th_low: float,
    th_high: float,
    source_label: str = "",
) -> None:
    """
    Valida/sanea entrada, ejecuta inferencia real con el motor seleccionado,
    aplica heurísticas XAI + guardrail contextual y renderiza el triaje ADR-002.
    """
    is_valid, combined_text, error_msg, html_sanitized = prepare_email_for_inference(
        email_subject, email_body
    )
    if not is_valid:
        st.warning(error_msg)
        return

    if not model_bundle.get("available_engines", {}).get(engine_key, False):
        spec = ENGINE_SPECS[engine_key]
        st.error(
            f"El motor seleccionado ({spec['short_name']}) no está disponible en disco "
            f"(`{spec['artifact_relpath']}`)."
        )
        return

    if html_sanitized:
        st.info("Se detectó marcado HTML crudo y fue saneado de forma segura preservando los enlaces.")

    t_start = time.perf_counter()
    p_phishing_raw, component_probs = predict_engine_probability(
        combined_text, engine_key, model_bundle
    )
    t_latency_ms = (time.perf_counter() - t_start) * 1000.0

    heuristics = extract_heuristics(combined_text)
    p_phishing, guardrail_active, _ = apply_contextual_guardrail(
        p_phishing_raw=p_phishing_raw,
        heuristics=heuristics,
        threshold_high=th_high,
        threshold_low=th_low,
    )
    confidence_pct = max(p_phishing, 1.0 - p_phishing) * 100.0
    triage = classify_triage_risk(p_phishing, threshold_low=th_low, threshold_high=th_high)

    st.markdown("---")
    header_title = (
        f"### Diagnóstico Operativo y Triaje ({source_label})"
        if source_label
        else "### Diagnóstico Operativo y Triaje"
    )
    st.markdown(header_title)

    _render_triage_summary_card(
        triage=triage,
        p_phishing=p_phishing,
        confidence_pct=confidence_pct,
        latency_ms=t_latency_ms,
        guardrail_active=guardrail_active,
        engine_key=engine_key,
    )
    _render_xai_indicators(heuristics)
    _render_technical_expander(
        combined_text=combined_text,
        heuristics=heuristics,
        engine_key=engine_key,
        component_probs=component_probs,
        telemetry=telemetry,
        html_sanitized=html_sanitized,
    )


def render_live_gateway_tab(
    model_bundle: Dict[str, Any],
    engine_key: str,
    telemetry: Dict[str, Any],
    th_low: float,
    th_high: float,
) -> None:
    """Renderiza el Gateway IMAP SSL en tiempo real con lectura pasiva BODY.PEEK[]."""
    st.markdown("### Bandeja de Entrada en Vivo (IMAP SSL)")
    st.caption("Monitoreo e inferencia de correos entrantes en tiempo real desde la bandeja corporativa.")

    with st.expander("Configuración de Enlace IMAP SSL", expanded=False):
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            imap_host = st.text_input("Servidor Host IMAP:", value="koxour.com", key="gw_host")
            imap_user = st.text_input("Cuenta de Correo:", value="ventas@koxour.com", key="gw_user")
        with col_c2:
            imap_port = st.number_input("Puerto IMAP (SSL):", value=993, min_value=1, max_value=65535, key="gw_port")
            default_pass = os.environ.get("IMAP_PASSWORD", "")
            imap_pass = st.text_input(
                "Contraseña de Acceso IMAP:",
                value=st.session_state.get("imap_password", default_pass),
                type="password",
                key="imap_password",
                help="Zero-Secret Isolation: Ingrese la contraseña en memoria. Jamás se guardará en disco.",
            )

    col_btn, col_info = st.columns([1, 2])
    with col_btn:
        fetch_clicked = st.button(
            "Sincronizar Bandeja",
            type="primary",
            use_container_width=True,
            key="btn_fetch_gateway",
        )
    with col_info:
        st.caption("Conexión cifrada IMAP4_SSL sobre TLS (BODY.PEEK[]). Los mensajes no se marcan como leídos.")

    if fetch_clicked:
        if not imap_pass:
            st.warning("Ingrese la contraseña de acceso IMAP para consultar la bandeja.")
        else:
            with st.spinner(f"Conectando a {imap_host}:{imap_port} vía SSL..."):
                ok, msg, emails = fetch_inbox_emails(
                    host=imap_host,
                    port=int(imap_port),
                    username=imap_user,
                    password=imap_pass,
                    limit=10,
                    mark_read=False,
                )
            st.session_state["gw_last_fetch_ok"] = ok
            st.session_state["gw_last_fetch_msg"] = msg
            st.session_state["gw_emails"] = emails if ok else []

    if "gw_last_fetch_msg" in st.session_state:
        if st.session_state.get("gw_last_fetch_ok", False):
            st.success(st.session_state["gw_last_fetch_msg"])
        else:
            st.error(st.session_state["gw_last_fetch_msg"])

    fetched_emails: List[Dict[str, Any]] = st.session_state.get("gw_emails", [])
    if not fetched_emails:
        st.info("Presione 'Sincronizar Bandeja' para recuperar correos entrantes de la bandeja.")
        return

    st.markdown("---")
    st.markdown("#### Mensajes Recientes en Bandeja")

    email_labels = [
        f"#{idx + 1} | [{em.get('from', 'Desconocido')[:35]}] · {em.get('subject', '(Sin asunto)')[:45]} ({em.get('date', '')[:22]})"
        for idx, em in enumerate(fetched_emails)
    ]
    selected_idx = st.selectbox(
        "Correo seleccionado:",
        options=range(len(email_labels)),
        format_func=lambda idx: email_labels[idx],
        key="gw_email_selector",
    )
    selected_email = fetched_emails[selected_idx]
    st.session_state["email_subject"] = selected_email["subject"]
    st.session_state["email_body"] = selected_email["cleaned_text"]

    with st.expander("Encabezados y Metadatos del Mensaje", expanded=False):
        c_m1, c_m2 = st.columns(2)
        with c_m1:
            st.markdown(f"**De (From):** `{selected_email.get('from', '')}`")
            st.markdown(f"**Para (To):** `{selected_email.get('to', '')}`")
        with c_m2:
            st.markdown(f"**Fecha (Date):** `{selected_email.get('date', '')}`")
            st.markdown(f"**Asunto (Subject):** `{selected_email.get('subject', '')}`")
        if selected_email.get("attachments"):
            st.markdown(
                f"**Archivos Adjuntos ({len(selected_email['attachments'])}):** "
                f"`{', '.join(selected_email['attachments'])}`"
            )

    render_triage_dashboard(
        email_subject=selected_email["subject"],
        email_body=selected_email["cleaned_text"],
        model_bundle=model_bundle,
        engine_key=engine_key,
        telemetry=telemetry,
        th_low=th_low,
        th_high=th_high,
        source_label=f"Gateway IMAP: {selected_email.get('from', '')}",
    )


def render_manual_tab(
    model_bundle: Dict[str, Any],
    engine_key: str,
    telemetry: Dict[str, Any],
    th_low: float,
    th_high: float,
) -> None:
    """Renderiza el simulador de entrada manual y casos de prueba."""
    st.markdown("### Simulador de Correo / Entrada Manual")
    st.caption(
        "Ingrese asunto y cuerpo manualmente (texto plano o HTML), o cargue ejemplos corporativos desde la barra lateral."
    )

    col_input1, col_input2 = st.columns([3, 1])
    with col_input1:
        subject_input = st.text_input(
            "Asunto del Correo (Subject):",
            key="manual_email_subject",
            placeholder="Ej: Notificación de factura negociable / Actualización de credenciales...",
        )
    with col_input2:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        st.caption("Límites: asunto <= 500 chars, cuerpo <= 50,000 chars, mínimo combinado 10 chars.")

    body_input = st.text_area(
        "Cuerpo del Correo (Body):",
        key="manual_email_body",
        height=160,
        placeholder="Pegue aquí el contenido completo del correo recibido (soporta texto plano o HTML)...",
    )

    col_action1, _ = st.columns([1, 3])
    with col_action1:
        analyze_clicked = st.button(
            "Analizar Correo",
            type="primary",
            use_container_width=True,
            key="manual_analyze_btn",
        )

    if analyze_clicked or (subject_input.strip() and body_input.strip()):
        render_triage_dashboard(
            email_subject=subject_input,
            email_body=body_input,
            model_bundle=model_bundle,
            engine_key=engine_key,
            telemetry=telemetry,
            th_low=th_low,
            th_high=th_high,
            source_label="Simulador Manual",
        )


# ======================================================================================
# 7. FUNCIÓN PRINCIPAL DE LA APLICACIÓN STREAMLIT
# ======================================================================================

def _init_session_state() -> None:
    """Inicializa claves requeridas en st.session_state sin sobreescribir valores activos."""
    defaults = {
        "email_subject": "",
        "email_body": "",
        "manual_email_subject": "",
        "manual_email_body": "",
        "main_view_mode": "Simulador de Correo",
        "main_view_selector": "Simulador de Correo",
        "selected_engine_key": "hybrid",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _render_sidebar(
    model_bundle: Dict[str, Any],
    telemetry: Dict[str, Any],
) -> tuple[str, float, float]:
    """Renderiza el sidebar con selector de motor, métricas dinámicas, ADR-002 y presets."""
    with st.sidebar:
        st.markdown(
            """
            <div class="sidebar-brand-card">
                <div class="sidebar-brand-title">NovaFin Soluciones Financieras</div>
                <span class="sidebar-brand-badge">Gateway de Ciberseguridad</span>
                <div class="sidebar-brand-desc">
                    Fintech de microcréditos y factoring digital para micro y pequeñas empresas.
                    Sede Lima / SJL (45 colaboradores).
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.caption("MOTOR DE INFERENCIA ACTIVO")
        engine_key = st.selectbox(
            "Seleccione el modelo de detección:",
            options=["hybrid", "svm", "bilstm"],
            format_func=lambda key: ENGINE_SPECS[key]["selector_label"],
            key="selected_engine_key",
        )

        if model_bundle.get("available_engines", {}).get(engine_key, False):
            st.markdown(_build_sidebar_spec_html(engine_key, telemetry), unsafe_allow_html=True)
        else:
            st.warning(
                f"Artefacto de `{ENGINE_SPECS[engine_key]['short_name']}` no disponible en "
                f"`{ENGINE_SPECS[engine_key]['artifact_relpath']}`."
            )

        with st.expander("Umbrales de Decisión (ADR-002)", expanded=False):
            st.caption("Ajuste los límites de severidad probabilística:")
            th_low = st.slider(
                "Límite Riesgo Bajo (< P)",
                min_value=0.10,
                max_value=0.50,
                value=0.35,
                step=0.05,
                help="Correos con probabilidad menor a este umbral son catalogados como RIESGO BAJO.",
            )
            th_high = st.slider(
                "Límite Riesgo Alto (>= P)",
                min_value=0.50,
                max_value=0.95,
                value=0.75,
                step=0.05,
                help="Correos con probabilidad mayor o igual a este umbral son catalogados como RIESGO ALTO.",
            )

        st.caption("CASOS DE PRUEBA PREDEFINIDOS")
        st.button("Caso 1: Factura Legítima", use_container_width=True, on_click=load_preset_callback, args=(1,))
        st.button("Caso 2: Notificación Sospechosa", use_container_width=True, on_click=load_preset_callback, args=(2,))
        st.button("Caso 3: Spear Phishing Crítico", use_container_width=True, on_click=load_preset_callback, args=(3,))
        st.button("Restablecer Entrada", use_container_width=True, on_click=clear_form_callback)

        st.markdown("---")
        st.markdown(
            """
            <div style="font-size: 0.75rem; color: #94a3b8; line-height: 1.45;">
                <strong>UTP · Inteligencia Artificial (38350)</strong><br>
                Docente: Prof. Jimmy Johan Ramos Ruelas<br>
                Flavio Oré · Julio Huaman · Javier Zumaeta<br>
                Ciclo 2026-2 · Sede SJL
            </div>
            """,
            unsafe_allow_html=True,
        )
    return engine_key, th_low, th_high


def main() -> None:
    """Punto de entrada principal de la aplicación web SentinelPhish."""
    st.set_page_config(
        page_title="SentinelPhish · NovaFin Soluciones Financieras",
        page_icon="🛡",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    _init_session_state()

    model_bundle = load_model_bundle()
    telemetry = load_benchmark_telemetry()
    engine_key, th_low, th_high = _render_sidebar(model_bundle, telemetry)

    st.markdown(
        """
        <div class="app-header">
            <div class="app-header-title">SentinelPhish <span style="font-size: 1.1rem; font-weight: 400; color: #64748b;">/ NovaFin Soluciones Financieras</span></div>
            <div class="app-header-subtitle">Plataforma de Detección y Triaje de Phishing (UTP 2026-2)</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not any(model_bundle.get("available_engines", {}).values()):
        st.error(
            "**Ningún artefacto de modelo se encuentra disponible.**\n\n"
            "Ejecute los scripts de entrenamiento (`train_baseline.py`, `train_bilstm.py`, `train_hybrid.py`) "
            "para compilar los modelos en `models/`."
        )
        st.stop()

    def on_view_mode_change() -> None:
        val = st.session_state.get("main_view_selector")
        if not val:
            st.session_state["main_view_selector"] = st.session_state.get("main_view_mode", "Simulador de Correo")
        else:
            st.session_state["main_view_mode"] = val

    view_options = ["Simulador de Correo", "Bandeja en Vivo (IMAP SSL)"]
    if st.session_state.get("main_view_selector") not in view_options:
        st.session_state["main_view_selector"] = "Simulador de Correo"

    if hasattr(st, "segmented_control"):
        selected_view = st.segmented_control(
            "Modo de Operación:",
            options=view_options,
            key="main_view_selector",
            on_change=on_view_mode_change,
            label_visibility="collapsed",
        )
    else:
        selected_view = st.radio(
            "Modo de Operación:",
            options=view_options,
            horizontal=True,
            key="main_view_selector",
            on_change=on_view_mode_change,
            label_visibility="collapsed",
        )

    if not selected_view:
        selected_view = st.session_state.get("main_view_mode", "Simulador de Correo")
    st.session_state["main_view_mode"] = selected_view

    if selected_view == "Simulador de Correo":
        render_manual_tab(model_bundle, engine_key, telemetry, th_low, th_high)
    else:
        render_live_gateway_tab(model_bundle, engine_key, telemetry, th_low, th_high)


# ======================================================================================
# PUNTO DE ENTRADA CLI / STREAMLIT
# ======================================================================================

if __name__ == "__main__":
    main()
