#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Suite Pytest Smoke & Integración MVP (FO-07):
  1. Inferencia conjunta real de SVM, BiLSTM y Ensamble Híbrido 8f (0 <= p <= 1).
  2. Lectura pasiva IMAP SSL con BODY.PEEK[] verificada mediante mock de IMAP4_SSL.
  3. Validación fail-fast de longitudes límite y sanitización HTML.
  4. Smoke test headless de app/main.py vía streamlit.testing.v1.AppTest y telemetría real.
"""

from __future__ import annotations

import json
import sys
from email.mime.text import MIMEText
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.email_gateway import fetch_inbox_emails  # noqa: E402
from app.main import (  # noqa: E402
    _build_sidebar_spec_html,
    load_benchmark_telemetry,
    load_model_bundle,
)
from app.triage_engine import (  # noqa: E402
    extract_clean_structural_vector,
    predict_engine_probability,
    prepare_email_for_inference,
)


def test_joint_inference_all_three_models() -> None:
    """Verifica carga e inferencia real conjunta de SVM, BiLSTM e Híbrido 8f en [0, 1]."""
    bundle = load_model_bundle()
    assert bundle["available_engines"] == {"svm": True, "bilstm": True, "hybrid": True}

    sample_text = (
        "URGENTE: Su cuenta bancaria presenta bloqueo. Valide sus credenciales "
        "en http://portal-novafin-alerta.xyz/login antes de 15 minutos."
    )
    struct_vec = extract_clean_structural_vector(sample_text)
    assert len(struct_vec) == 7

    prob_svm, comp_svm = predict_engine_probability(sample_text, "svm", bundle)
    prob_bilstm, comp_bilstm = predict_engine_probability(sample_text, "bilstm", bundle)
    prob_hybrid, comp_hybrid = predict_engine_probability(sample_text, "hybrid", bundle)

    assert 0.0 <= prob_svm <= 1.0
    assert 0.0 <= prob_bilstm <= 1.0
    assert 0.0 <= prob_hybrid <= 1.0
    assert comp_svm["prob_svm"] == pytest.approx(prob_svm)
    assert comp_bilstm["prob_bilstm"] == pytest.approx(prob_bilstm)
    assert {"prob_svm", "prob_bilstm", "prob_hybrid"} <= set(comp_hybrid.keys())
    assert comp_hybrid["prob_svm"] == pytest.approx(prob_svm)
    assert comp_hybrid["prob_bilstm"] == pytest.approx(prob_bilstm)


def test_imap_fetch_uses_body_peek_when_passive() -> None:
    """Verifica que mark_read=False envía (BODY.PEEK[]) exacto a client.fetch sin store()."""
    mime_msg = MIMEText("Confirmación de liquidación CAVALI F001-492.", "plain", "utf-8")
    mime_msg["Subject"] = "Liquidación CAVALI"
    mime_msg["From"] = "operaciones@novafin.com.pe"
    mime_msg["To"] = "ventas@koxour.com"
    raw_rfc822 = mime_msg.as_bytes()

    mock_client = MagicMock()
    mock_client.select.return_value = ("OK", [b"1"])
    mock_client.search.return_value = ("OK", [b"42"])
    mock_client.fetch.return_value = ("OK", [(b"42 (BODY.PEEK[] {120})", raw_rfc822)])

    with patch("imaplib.IMAP4_SSL", return_value=mock_client) as mock_imap_cls:
        ok, status_msg, emails = fetch_inbox_emails(
            host="koxour.com",
            port=993,
            username="ventas@koxour.com",
            password="placeholder_test_only",
            limit=5,
            mark_read=False,
        )

    assert ok is True
    assert "1 correo(s)" in status_msg
    assert len(emails) == 1
    assert emails[0]["subject"] == "Liquidación CAVALI"
    mock_imap_cls.assert_called_once()
    mock_client.select.assert_called_once_with("INBOX", readonly=True)
    mock_client.fetch.assert_called_once_with(b"42", "(BODY.PEEK[])")
    mock_client.store.assert_not_called()


def test_imap_fetch_uses_rfc822_when_mark_read_true() -> None:
    """Verifica que mark_read=True selecciona INBOX en lectura/escritura y usa (RFC822)."""
    mime_msg = MIMEText("Cuerpo de prueba estándar.", "plain", "utf-8")
    mime_msg["Subject"] = "Prueba"
    mime_msg["From"] = "tester@koxour.com"
    raw_rfc822 = mime_msg.as_bytes()

    mock_client = MagicMock()
    mock_client.select.return_value = ("OK", [b"1"])
    mock_client.search.return_value = ("OK", [b"7"])
    mock_client.fetch.return_value = ("OK", [(b"7 (RFC822 {90})", raw_rfc822)])

    with patch("imaplib.IMAP4_SSL", return_value=mock_client):
        ok, _, emails = fetch_inbox_emails(
            host="koxour.com",
            port=993,
            username="ventas@koxour.com",
            password="placeholder_test_only",
            limit=5,
            mark_read=True,
        )

    assert ok is True
    assert len(emails) == 1
    mock_client.select.assert_called_once_with("INBOX", readonly=False)
    mock_client.fetch.assert_called_once_with(b"7", "(RFC822)")


def test_input_validation_and_html_sanitization() -> None:
    """Verifica límites (subject<=500, body<=50000, total>=10) y saneamiento HTML."""
    ok_subj, _, err_subj, _ = prepare_email_for_inference("A" * 501, "Cuerpo válido de prueba")
    assert ok_subj is False
    assert "500" in err_subj

    ok_body, _, err_body, _ = prepare_email_for_inference("Asunto", "B" * 50_001)
    assert ok_body is False
    assert "50,000" in err_body

    ok_short, _, err_short, _ = prepare_email_for_inference("Hola", "Ok")
    assert ok_short is False
    assert "10" in err_short

    html_body = (
        "<html><body><p>Su cuenta requiere verificación.</p>"
        '<a href="http://portal-novafin-alerta.xyz/login">Ingresar aquí</a>'
        "<script>alert(1)</script></body></html>"
    )
    ok_html, cleaned, err_html, was_sanitized = prepare_email_for_inference("Aviso", html_body)
    assert ok_html is True
    assert err_html == ""
    assert was_sanitized is True
    assert "<html>" not in cleaned and "<script>" not in cleaned
    assert "http://portal-novafin-alerta.xyz/login" in cleaned


def test_sidebar_telemetry_matches_json_reports() -> None:
    """Verifica que el sidebar carga dinámicamente métricas reales sin cifras obsoletas."""
    telemetry = load_benchmark_telemetry()
    comp_path = ROOT_DIR / "reports" / "model_comparison.json"
    with open(comp_path, "r", encoding="utf-8") as handle:
        comp_json = json.load(handle)

    hybrid_html = _build_sidebar_spec_html("hybrid", telemetry)
    expected_acc = f"{comp_json['models']['hybrid_ensemble']['accuracy'] * 100:.2f}%"
    expected_auc = f"{comp_json['models']['hybrid_ensemble']['roc_auc']:.4f}"
    assert expected_acc in hybrid_html
    assert expected_auc in hybrid_html
    assert "98.83%" not in hybrid_html
    assert "0.33 ms" not in hybrid_html


def test_streamlit_apptest_headless_smoke() -> None:
    """Ejecuta renderizado headless real de app/main.py con streamlit.testing.v1.AppTest."""
    from streamlit.testing.v1 import AppTest

    app_path = ROOT_DIR / "app" / "main.py"
    at = AppTest.from_file(str(app_path), default_timeout=30)
    at.run()

    assert not at.exception, f"Excepción al renderizar app/main.py: {at.exception}"
    assert at.session_state["selected_engine_key"] == "hybrid"

    # Simular análisis manual con correo HTML sospechoso
    at.text_input(key="manual_email_subject").set_value("Actualización de seguridad")
    at.text_area(key="manual_email_body").set_value(
        "<p>Verifique su cuenta en <a href='http://portal-servicios-novafin.net/auth'>enlace</a></p>"
    )
    at.button(key="manual_analyze_btn").click()
    at.run()

    assert not at.exception, f"Excepción tras inferencia en AppTest: {at.exception}"
    assert len(at.metric) >= 3


def main() -> None:
    """Ejecución directa vía CLI del módulo smoke."""
    raise SystemExit(pytest.main([__file__, "-v"]))


if __name__ == "__main__":
    main()
