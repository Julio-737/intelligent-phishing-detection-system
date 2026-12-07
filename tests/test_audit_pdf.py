#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Suite Pytest: Verificación unitaria e integrada de scripts/audit_pdf.py.
Valida que la auditoría de Capítulos IX y X ignore encabezados previos en
el índice (ÍNDICE) y evalúe únicamente el cuerpo real del documento.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import List, Tuple

import pytest

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.audit_pdf import (  # noqa: E402
    _check_chapter_ix_and_x,
    _extract_last_chapter_segment,
    audit_pdf_document,
)


def _build_synthetic_report_text(
    include_full_cap_ix: bool = True,
    conclusions_count: int = 5,
    include_obsolete_count: bool = False,
) -> str:
    """Construye texto normalizado sintético con ÍNDICE inicial y cuerpo I..XII.

    Args:
        include_full_cap_ix: Si es True, incluye los 4 elementos de gobernanza en Cap. IX.
        conclusions_count: Número de conclusiones (1..5) a emitir en Cap. X.
        include_obsolete_count: Si es True, inyecta la cifra obsoleta ``37,118``.

    Returns:
        Cadena normalizada de un informe completo para pruebas unitarias.
    """
    toc = (
        "ÍNDICE GENERAL "
        "CAPÍTULO I. PLANTEAMIENTO 5 "
        "CAPÍTULO II. ESTADO DEL ARTE 10 "
        "CAPÍTULO III. FUNDAMENTOS 15 "
        "CAPÍTULO IV. DATOS 20 "
        "CAPÍTULO V. DISEÑO 25 "
        "CAPÍTULO VI. MODELOS 30 "
        "CAPÍTULO VII. EVALUACIÓN 35 "
        "CAPÍTULO VIII. MVP 40 "
        "CAPÍTULO IX. ÉTICA Y GOBERNANZA DE IA 44 "
        "CAPÍTULO X. CONCLUSIONES 48 "
        "CAPÍTULO XI. RECOMENDACIONES 51 "
        "CAPÍTULO XII. REFERENCIAS BIBLIOGRÁFICAS 53 "
        "APÉNDICE A 56 "
    )

    cap_ix_body = (
        "CAPÍTULO IX. ÉTICA Y GOBERNANZA DE IA "
        "Cumplimiento de la Ley N° 29733 de protección de datos personales. "
        "Protocolo de monitoreo mensual de deriva de datos. "
    )
    if include_full_cap_ix:
        cap_ix_body += (
            "Se define la Matriz RACI operativa y el ciclo de reentrenamiento semestral. "
        )

    conclusion_items = [
        f"{idx}. Conclusión {idx} (vinculada a OE{idx}): Evidencia empírica verificada."
        for idx in range(1, conclusions_count + 1)
    ]
    cap_x_body = "CAPÍTULO X. CONCLUSIONES " + " ".join(conclusion_items) + " "

    obsolete_chunk = " Registro previo 37,118 correos. " if include_obsolete_count else " "

    body = (
        "CAPÍTULO I. PLANTEAMIENTO DEL PROBLEMA Contexto NovaFin. "
        "CAPÍTULO II. ESTADO DEL ARTE Tabla 2.1 Comparativa científica "
        "y referencia anticipada a CAPÍTULO XI para continuidad. "
        "CAPÍTULO III. FUNDAMENTOS TF-IDF y BiLSTM. "
        "CAPÍTULO IV. DATOS Y PREPROCESAMIENTO Corpus 24,407 correos limpios."
        + obsolete_chunk
        + "CAPÍTULO V. DISEÑO DE LA SOLUCIÓN Triaje ADR-002. "
        "CAPÍTULO VI. DESARROLLO DE MODELOS Baseline, Modelo avanzado y Modelo optimizado. "
        "CAPÍTULO VII. RESULTADOS Y EVALUACIÓN Análisis de Errores y latencia p50 p95. "
        "CAPÍTULO VIII. APLICACIÓN MVP Streamlit local. "
        + cap_ix_body
        + cap_x_body
        + "CAPÍTULO XI. RECOMENDACIONES Ampliación de corpus local. "
        "CAPÍTULO XII. REFERENCIAS BIBLIOGRÁFICAS Linh et al. (2026) "
        "APÉNDICE A. ANEXOS TÉCNICOS."
    )
    return toc + body


def test_extract_last_chapter_segment_ignores_leading_toc() -> None:
    """Verifica que el recorte tome la última aparición y ignore el ÍNDICE inicial."""
    norm_text = _build_synthetic_report_text()

    cap_ix = _extract_last_chapter_segment(norm_text, "IX", "X")
    assert "44" not in cap_ix
    assert "Matriz RACI" in cap_ix
    assert "Ley N° 29733" in cap_ix
    assert "Conclusión 1" not in cap_ix

    cap_x = _extract_last_chapter_segment(norm_text, "X", "XI")
    assert "48" not in cap_x
    assert "Conclusión 1" in cap_x
    assert "Conclusión 5" in cap_x
    assert "Ampliación de corpus local" not in cap_x


def test_extract_last_chapter_segment_edge_cases() -> None:
    """Valida comportamiento fail-fast con entradas vacías o capítulo siguiente ausente."""
    assert _extract_last_chapter_segment("", "IX", "X") == ""
    assert _extract_last_chapter_segment("CAPÍTULO IX contenido", "", "X") == ""
    assert _extract_last_chapter_segment("Texto sin capítulos", "IX", "X") == ""

    tail_only = _extract_last_chapter_segment(
        "ÍNDICE CAPÍTULO IX 10 ... CAPÍTULO IX. Cuerpo final completo.",
        "IX",
        "X",
    )
    assert tail_only == ". Cuerpo final completo."

    no_next = _extract_last_chapter_segment("CAPÍTULO X. Final del documento.", "X", "")
    assert no_next == ". Final del documento."


def test_check_chapter_ix_and_x_passes_with_toc_and_complete_body() -> None:
    """Los 5 checks de Cap. IX y X deben pasar aunque exista un ÍNDICE previo."""
    norm_text = _build_synthetic_report_text(include_full_cap_ix=True, conclusions_count=5)
    results: List[Tuple[str, bool, str]] = []

    _check_chapter_ix_and_x(norm_text, results)

    assert len(results) == 5
    assert all(passed for _, passed, _ in results), f"Fallos inesperados: {results}"


def test_check_chapter_ix_and_x_detects_missing_body_items_despite_toc() -> None:
    """Debe fallar selectivamente si faltan requisitos reales en el cuerpo tras el ÍNDICE."""
    norm_text = _build_synthetic_report_text(include_full_cap_ix=False, conclusions_count=3)
    results: List[Tuple[str, bool, str]] = []

    _check_chapter_ix_and_x(norm_text, results)
    status_by_label = {label: passed for label, passed, _ in results}

    assert status_by_label["Cap. IX: Matriz RACI"] is False
    assert status_by_label["Cap. IX: Reentrenamiento"] is False
    assert status_by_label["Cap. IX: Ley N° 29733"] is True
    assert status_by_label["Cap. IX: Monitoreo"] is True
    assert status_by_label["Cap. X: 5 conclusiones"] is False


def test_check_chapter_ix_and_x_handles_missing_chapter_x() -> None:
    """Debe registrar fallo explícito cuando CAPÍTULO X no existe en el texto."""
    norm_text = "CAPÍTULO IX. Matriz RACI, Ley N° 29733, monitoreo y reentrenamiento."
    results: List[Tuple[str, bool, str]] = []

    _check_chapter_ix_and_x(norm_text, results)
    status_by_label = {label: (passed, detail) for label, passed, detail in results}

    assert status_by_label["Cap. IX: Matriz RACI"][0] is True
    assert status_by_label["Cap. X: 5 conclusiones"] == (False, "Falta CAPÍTULO X")


def test_audit_pdf_document_full_pass_and_obsolete_detection(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Valida audit_pdf_document completo (21/21 PASS) y rechazo ante cifras obsoletas."""
    fake_pdf = tmp_path / "informe_utp.pdf"
    fake_pdf.write_bytes(b"%PDF-1.4")

    valid_text = _build_synthetic_report_text()
    monkeypatch.setattr(
        "scripts.audit_pdf.extract_normalized_pdf_text",
        lambda _path: (valid_text, 57),
    )

    all_passed, summary = audit_pdf_document(fake_pdf)
    assert all_passed is True
    assert summary == {"total": 21, "passed": 21, "failed": 0, "pages": 57}

    obsolete_text = _build_synthetic_report_text(include_obsolete_count=True)
    monkeypatch.setattr(
        "scripts.audit_pdf.extract_normalized_pdf_text",
        lambda _path: (obsolete_text, 57),
    )

    all_passed_obs, summary_obs = audit_pdf_document(fake_pdf)
    assert all_passed_obs is False
    assert summary_obs["failed"] == 1
    assert summary_obs["passed"] == 20


def main() -> None:
    """Ejecución directa vía CLI del módulo de pruebas de audit_pdf."""
    raise SystemExit(pytest.main([__file__, "-v"]))


if __name__ == "__main__":
    main()
