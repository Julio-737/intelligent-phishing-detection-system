#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Suite Pytest / RDD: Verificación del Gateway IMAP SSL y Heurísticas Multilingües.
SentinelPhish — NovaFin Soluciones Financieras S.A.C.
"""

from __future__ import annotations

import sys
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Any, Dict, List

import pytest

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.email_gateway import (  # noqa: E402
    fetch_inbox_emails,
    parse_rfc822_message,
)
from app.main import load_model_bundle  # noqa: E402
from app.triage_engine import (  # noqa: E402
    MULTILINGUAL_URGENCY_LEXICON,
    TRUSTED_DOMAINS,
    apply_contextual_guardrail,
    classify_triage_risk,
    extract_heuristics,
    predict_engine_probability,
)


MULTILINGUAL_CASES: List[Dict[str, Any]] = [
    {
        "lang": "ES",
        "type": "Legitimate",
        "text": (
            "Estimado profesor Jimmy Ramos, confirmamos la entrega final del proyecto "
            "SentinelPhish para el curso de Inteligencia Artificial."
        ),
        "expected_level": "BAJO",
        "expected_keywords": [],
    },
    {
        "lang": "ES",
        "type": "Phishing",
        "text": (
            "URGENTE: Su cuenta bancaria tiene un bloqueo inmediato. Ingrese su "
            "contraseña y valide sus credenciales en http://banco-alerta.xyz/login"
        ),
        "expected_level": "ALTO",
        "expected_keywords": ["urgente", "bloqueo", "inmediato", "contraseña", "credenciales"],
    },
    {
        "lang": "EN",
        "type": "Legitimate",
        "text": (
            "Hello team, please find attached the meeting notes and project roadmap "
            "for our quarterly business review."
        ),
        "expected_level": "BAJO",
        "expected_keywords": [],
    },
    {
        "lang": "EN",
        "type": "Phishing",
        "text": (
            "Immediate security alert: Your account password has expired. Please verify "
            "your credentials immediately at http://192.168.1.1/login"
        ),
        "expected_level": "ALTO",
        "expected_keywords": ["immediate", "security", "alert", "password", "verify", "credentials", "immediately"],
    },
    {
        "lang": "PT",
        "type": "Legitimate",
        "text": (
            "Bom dia prezada equipe, segue a ata da reunião referente ao planejamento "
            "do novo trimestre corporativo."
        ),
        "expected_level": "BAJO",
        "expected_keywords": [],
    },
    {
        "lang": "PT",
        "type": "Phishing",
        "text": (
            "Aviso de segurança: Bloqueio de conta confirmado. Por favor atualize sua "
            "senha com urgência imediato."
        ),
        "expected_level": "ALTO",
        "expected_keywords": ["segurança", "bloqueio", "senha", "imediato"],
    },
    {
        "lang": "FR",
        "type": "Legitimate",
        "text": (
            "Bonjour chers collègues, veuillez trouver ci-joint les documents et la "
            "synthèse de notre réunion de travail de ce matin."
        ),
        "expected_level": "BAJO",
        "expected_keywords": [],
    },
    {
        "lang": "FR",
        "type": "Phishing",
        "text": (
            "Alerte de sécurité critique: Votre compte est suspendu. Veuillez vérifier "
            "votre mot de passe immédiatement."
        ),
        "expected_level": "ALTO",
        "expected_keywords": ["alerte", "sécurité", "compte", "suspendu", "vérifier", "mot de passe"],
    },
    {
        "lang": "DE",
        "type": "Legitimate",
        "text": (
            "Guten Tag, anbei finden Sie das Protokoll unserer heutigen Teambesprechung "
            "für das laufende Semester."
        ),
        "expected_level": "BAJO",
        "expected_keywords": [],
    },
    {
        "lang": "DE",
        "type": "Phishing",
        "text": (
            "Dringend! Sicherheitswarnung: Ihr Bankkonto ist gesperrt. Sofort Passwort "
            "überprüfen unter http://bank-update.site/login"
        ),
        "expected_level": "ALTO",
        "expected_keywords": ["dringend", "sicherheitswarnung", "gesperrt", "sofort", "passwort", "überprüfen"],
    },
]


@pytest.fixture(scope="module")
def model_bundle() -> Dict[str, Any]:
    """Carga los 3 modelos reales entrenados para pruebas multilingües."""
    bundle = load_model_bundle()
    assert bundle["available_engines"]["hybrid"], "Ensamble híbrido no disponible."
    return bundle


def test_email_gateway_validation() -> None:
    """Valida parámetros fail-fast del gateway IMAP SSL."""
    ok_host, err_host, _ = fetch_inbox_emails(host="", port=993, username="user", password="pwd")
    assert not ok_host and "host" in err_host.lower()

    ok_port, err_port, _ = fetch_inbox_emails(host="koxour.com", port=0, username="user", password="pwd")
    assert not ok_port and "puerto" in err_port.lower()

    ok_user, err_user, _ = fetch_inbox_emails(host="koxour.com", port=993, username="", password="pwd")
    assert not ok_user and "usuario" in err_user.lower()

    ok_pass, err_pass, _ = fetch_inbox_emails(host="koxour.com", port=993, username="user", password="")
    assert not ok_pass and "contraseña" in err_pass.lower()


def test_rfc822_parsing() -> None:
    """Valida decodificación RFC 2047, HTML preservando URLs y extracción de adjuntos."""
    msg_plain = MIMEText("Estimado cliente, favor revisar su liquidación operativa mensual.", "plain", "utf-8")
    msg_plain["Subject"] = "=?UTF-8?B?Tm90aWZpY2FjacOzbiBVcmdlbnRlIGRlIFBhZ28=?="
    msg_plain["From"] = "soporte@novafin.com.pe"
    msg_plain["To"] = "ventas@koxour.com"
    msg_plain["Date"] = "Mon, 12 Oct 2026 14:00:00 -0500"

    parsed_plain = parse_rfc822_message(msg_plain.as_bytes(), msg_id="101")
    assert "Notificación Urgente de Pago" in parsed_plain["subject"]
    assert parsed_plain["from"] == "soporte@novafin.com.pe"
    assert "liquidación operativa mensual" in parsed_plain["cleaned_text"]
    assert parsed_plain["attachments"] == []

    msg_multi = MIMEMultipart("mixed")
    msg_multi["Subject"] = "Factura de Factoring #4829 y comprobante"
    msg_multi["From"] = "facturacion@empresa.com"
    msg_multi["To"] = "ventas@koxour.com"
    msg_multi["Date"] = "Mon, 12 Oct 2026 15:30:00 -0500"

    html_content = """
    <html>
        <body>
            <p>Estimado equipo,</p>
            <p>Adjuntamos el comprobante fiscal y reporte de factoring.</p>
            <div>Para consultar el estado visite <a href="https://cavali.com.pe/consultas">CAVALI</a></div>
        </body>
    </html>
    """
    msg_multi.attach(MIMEText(html_content, "html", "utf-8"))

    attachment = MIMEBase("application", "octet-stream")
    attachment.set_payload(b"Dummy attachment content")
    attachment.add_header("Content-Disposition", "attachment", filename="liquidacion_4829.pdf")
    msg_multi.attach(attachment)

    parsed_multi = parse_rfc822_message(msg_multi.as_bytes(), msg_id="102")
    assert parsed_multi["subject"] == "Factura de Factoring #4829 y comprobante"
    assert "liquidacion_4829.pdf" in parsed_multi["attachments"]
    assert "comprobante fiscal y reporte" in parsed_multi["cleaned_text"]
    assert "https://cavali.com.pe/consultas" in parsed_multi["cleaned_text"]
    assert "<html" not in parsed_multi["cleaned_text"]


def test_trusted_domains_and_lexicon() -> None:
    """Verifica presencia de dominios institucionales y léxico multilingüe en triage_engine."""
    assert "utp.edu.pe" in TRUSTED_DOMAINS
    assert "canvas.utp.edu.pe" in TRUSTED_DOMAINS
    assert "koxour.com" in TRUSTED_DOMAINS
    assert "cavali.com.pe" in TRUSTED_DOMAINS
    assert len(MULTILINGUAL_URGENCY_LEXICON) >= 40


@pytest.mark.parametrize("engine_key", ["hybrid", "svm", "bilstm"])
@pytest.mark.parametrize("case", MULTILINGUAL_CASES, ids=lambda entry: f"{entry['lang']}-{entry['type']}")
def test_multilingual_heuristics_and_triage(
    model_bundle: Dict[str, Any],
    engine_key: str,
    case: Dict[str, Any],
) -> None:
    """Verifica detección léxica multilingüe y triaje final en ES/EN/PT/FR/DE para los 3 modelos."""
    text = case["text"]
    heuristics = extract_heuristics(text)
    detected_kws = heuristics["urgency_keywords"]

    for expected_kw in case["expected_keywords"]:
        assert expected_kw.lower() in detected_kws

    p_raw, _ = predict_engine_probability(text, engine_key, model_bundle)
    p_eff, _, _ = apply_contextual_guardrail(
        p_phishing_raw=p_raw,
        heuristics=heuristics,
        threshold_high=0.75,
        threshold_low=0.35,
    )
    triage = classify_triage_risk(p_eff, threshold_low=0.35, threshold_high=0.75)
    assert triage["level"] == case["expected_level"]


def main() -> None:
    """Ejecución directa vía CLI del módulo de pruebas."""
    raise SystemExit(pytest.main([__file__, "-v"]))


if __name__ == "__main__":
    main()
