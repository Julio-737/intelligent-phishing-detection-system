#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Motor puro de heurísticas IoC, guardrail contextual y triaje ADR-002 (sin Streamlit)."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Sequence, Tuple
from urllib.parse import urlparse

import numpy as np

from app.email_gateway import strip_html_tags

MAX_SUBJECT_CHARS = 500
MAX_BODY_CHARS = 50_000
MIN_COMBINED_CHARS = 10
RAW_HTML_TAG_PATTERN = re.compile(r"<[a-zA-Z][^>]*>")

TRUSTED_DOMAINS: Tuple[str, ...] = (
    "cavali.com.pe",
    "sunat.gob.pe",
    "novafin.com.pe",
    "bcp.com.pe",
    "interbank.pe",
    "bbva.pe",
    "scotiabank.com.pe",
    "bancodelanacion.com.pe",
    "utp.edu.pe",
    "canvas.utp.edu.pe",
    "koxour.com",
    "google.com",
    "drive.google.com",
    "microsoft.com",
    "office.com",
    "outlook.com",
    "github.com",
    "linkedin.com",
    "gob.pe",
)

MULTILINGUAL_URGENCY_LEXICON: Tuple[str, ...] = (
    # Español (ES)
    "urgente", "urgencia", "bloqueo", "bloqueo de cuenta", "bloqueada", "bloqueado",
    "cuenta bloqueada", "cuenta suspendida", "cuenta congelada",
    "suspensión", "suspender", "suspendida", "inmediato", "inmediatamente", "verificar",
    "verificación", "validar", "credenciales", "congelada", "expira",
    "desactivación", "penalidad", "penalidades", "multa", "alerta",
    "seguridad", "clave", "contraseña",
    # English (EN)
    "urgent", "immediately", "immediate", "suspend", "suspended", "locked",
    "account locked", "account suspended", "verify", "validate", "credentials",
    "freeze", "expire", "action required", "alert", "security", "password",
    # Português (PT)
    "bloqueio", "suspensão", "imediato", "segurança", "senha",
    # Français (FR)
    "blocage", "bloqué", "suspendu", "immédiat", "vérifier",
    "alerte", "sécurité", "compte", "mot de passe",
    # Deutsch (DE)
    "dringend", "gesperrt", "sofort", "überprüfen", "passwort",
    "sicherheitswarnung",
)

SUSPICIOUS_TLDS: Tuple[str, ...] = (
    ".xyz",
    ".top",
    ".click",
    ".buzz",
    ".tk",
    ".ml",
    ".cc",
    ".ru",
    ".work",
    ".link",
    ".online",
    ".site",
)

DANGEROUS_FILE_EXTENSIONS: Tuple[str, ...] = (
    ".exe",
    ".scr",
    ".bat",
    ".cmd",
    ".vbs",
    ".js",
    ".hta",
    ".iso",
    ".zip",
    ".rar",
    ".7z",
    ".docm",
    ".xlsm",
    ".pif",
    ".wsf",
)

TYPOSQUATTING_KEYWORDS: Tuple[str, ...] = (
    "novafin",
    "banco",
    "seguridad",
    "login",
    "verify",
    "token",
    "cavali",
)

CLEAN_STRUCTURAL_FEATURE_NAMES: Tuple[str, ...] = (
    "url_count",
    "has_ip_url",
    "has_suspicious_tld",
    "has_typosquatting",
    "has_dangerous_ext",
    "urgency_hit_count",
    "has_bec_signal",
)

URL_PATTERN = re.compile(r'https?://[^\s<>"]+|www\.[^\s<>"]+', re.IGNORECASE)
IPV4_PATTERN = re.compile(r"^\d{1,3}(?:\.\d{1,3}){3}$")
URGENCY_PATTERN = re.compile(
    r"\b(?:" + "|".join(re.escape(keyword) for keyword in MULTILINGUAL_URGENCY_LEXICON) + r")\b",
    re.IGNORECASE,
)
DANGEROUS_EXT_PATTERN = re.compile(
    r"(?:" + "|".join(re.escape(extension) for extension in DANGEROUS_FILE_EXTENSIONS) + r")\b",
    re.IGNORECASE,
)
BEC_SIGNAL_PATTERN = re.compile(
    r"\b(?:"
    r"correo\s+alterno|alternate\s+email|personal\s+email|"
    r"buz[oó]n\s+principal(?:\s+\w+){0,3}\s+mantenimiento|"
    r"reenv[ií]a\s+a\s+esta\s+direcci[oó]n|"
    r"solicitud\s+reservada|apoyo\s+discreto|sin\s+copiar\s+al\s+comit[eé]|"
    r"sin\s+copiar\s+al|directo\s+contigo|confidential\s+transfer|"
    r"cambio\s+de\s+cuenta|nueva\s+cuenta\s+(?:corriente|recaudadora|bancaria)|"
    r"actualizaci[oó]n\s+de\s+datos\s+bancarios|actualicen\s+el\s+destino\s+de\s+pago|"
    r"cerr[oó]\s+la\s+cuenta\s+anterior|cesi[oó]n\s+de\s+pago|"
    r"change\s+(?:of\s+)?bank\s+account|new\s+bank\s+account|updated\s+banking\s+details|"
    r"planillas?\s+y\s+boletas|planillas?\s+de\s+sueldos|sueldos\s+netos|cuentas?\s+sueldo|"
    r"consolidado[^.]{0,40}\bdni\b|carta\s+de\s+instrucci[oó]n|cci\s+\d{3}"
    r")\b",
    re.IGNORECASE,
)


def is_direct_ip(hostname: str) -> bool:
    """Verifica si el hostname corresponde a una dirección IPv4 numérica válida."""
    if not hostname or not IPV4_PATTERN.match(hostname):
        return False
    return all(0 <= int(octet) <= 255 for octet in hostname.split("."))


def is_trusted_host(hostname: str) -> bool:
    """Verifica si el hostname pertenece a los dominios institucionales autorizados."""
    if not hostname:
        return False
    normalized_host = hostname.lower()
    return any(
        normalized_host == domain or normalized_host.endswith(f".{domain}")
        for domain in TRUSTED_DOMAINS
    )


def _extract_url_signals(raw_url: str) -> Dict[str, Any]:
    """Evalúa banderas individuales de riesgo para una URL normalizada."""
    normalized_url = raw_url if "://" in raw_url else f"http://{raw_url}"
    parsed = urlparse(normalized_url)
    hostname = (parsed.hostname or "").lower()
    path_lower = (parsed.path or "").lower()
    full_lower = raw_url.lower()

    has_ip = is_direct_ip(hostname)
    matched_tld = next((tld for tld in SUSPICIOUS_TLDS if hostname.endswith(tld)), "")
    matched_ext = next(
        (
            ext
            for ext in DANGEROUS_FILE_EXTENSIONS
            if path_lower.endswith(ext) or ext in path_lower or full_lower.endswith(ext)
        ),
        "",
    )
    is_trusted = is_trusted_host(hostname)
    matched_typo = ""
    if hostname and not is_trusted:
        matched_typo = next(
            (keyword for keyword in TYPOSQUATTING_KEYWORDS if keyword in hostname),
            "",
        )

    return {
        "hostname": hostname,
        "is_ip": has_ip,
        "is_trusted": is_trusted,
        "has_suspicious_tld": bool(matched_tld),
        "has_dangerous_ext": bool(matched_ext),
        "has_typosquatting": bool(matched_typo),
        "reason": _build_url_reason(has_ip, matched_tld, matched_ext, matched_typo),
    }


def _build_url_reason(
    has_ip: bool,
    matched_tld: str,
    matched_ext: str,
    matched_typo: str,
) -> str:
    """Construye la descripción de alerta prioritaria para una URL sospechosa."""
    if has_ip:
        return "IP Directa detectada"
    if matched_tld:
        return f"TLD Sospechoso ({matched_tld})"
    if matched_ext:
        return f"Extensión Peligrosa ({matched_ext})"
    if matched_typo:
        return f"Typosquatting / Suplantación ('{matched_typo}')"
    return ""


def check_suspicious_url(hostname: str, path: str, full_url: str) -> Tuple[bool, str]:
    """Evalúa si la URL presenta IP directa, TLD de riesgo, extensión o typosquatting."""
    host_lower = (hostname or "").lower()
    path_lower = (path or "").lower()
    full_lower = (full_url or "").lower()

    has_ip = is_direct_ip(host_lower)
    matched_tld = next((tld for tld in SUSPICIOUS_TLDS if host_lower.endswith(tld)), "")
    matched_ext = next(
        (
            ext
            for ext in DANGEROUS_FILE_EXTENSIONS
            if path_lower.endswith(ext) or ext in path_lower or full_lower.endswith(ext)
        ),
        "",
    )
    matched_typo = ""
    if host_lower and not is_trusted_host(host_lower):
        matched_typo = next(
            (keyword for keyword in TYPOSQUATTING_KEYWORDS if keyword in host_lower),
            "",
        )

    reason = _build_url_reason(has_ip, matched_tld, matched_ext, matched_typo)
    return bool(reason), reason


def inspect_urls(urls_found: Sequence[str]) -> Dict[str, Any]:
    """Categoriza URLs en ip, trusted, suspicious y neutral con banderas booleanas."""
    ip_urls: List[str] = []
    trusted_urls: List[str] = []
    suspicious_urls: List[str] = []
    neutral_urls: List[str] = []
    url_details: List[Dict[str, str]] = []

    has_suspicious_tld = False
    has_typosquatting = False
    has_dangerous_url_ext = False

    for raw_url in urls_found:
        signals = _extract_url_signals(raw_url)
        has_suspicious_tld = has_suspicious_tld or signals["has_suspicious_tld"]
        has_typosquatting = has_typosquatting or signals["has_typosquatting"]
        has_dangerous_url_ext = has_dangerous_url_ext or signals["has_dangerous_ext"]

        if signals["is_ip"]:
            ip_urls.append(raw_url)

        if signals["reason"]:
            if raw_url not in suspicious_urls:
                suspicious_urls.append(raw_url)
            url_details.append({
                "url": raw_url,
                "category": "suspicious",
                "badge_label": f"Alerta de URL: {signals['reason']}",
                "badge_class": "ioc-badge-keyword",
            })
        elif signals["is_trusted"]:
            trusted_urls.append(raw_url)
            url_details.append({
                "url": raw_url,
                "category": "trusted",
                "badge_label": f"Dominio Verificado: {signals['hostname']}",
                "badge_class": "ioc-badge-clean",
            })
        else:
            neutral_urls.append(raw_url)
            url_details.append({
                "url": raw_url,
                "category": "neutral",
                "badge_label": "Enlace Web Estándar",
                "badge_class": "ioc-badge-url",
            })

    total_urls = len(urls_found)
    return {
        "urls_found": list(urls_found),
        "num_urls": total_urls,
        "ip_urls": ip_urls,
        "trusted_urls": trusted_urls,
        "suspicious_urls": suspicious_urls,
        "neutral_urls": neutral_urls,
        "url_details": url_details,
        "has_malicious_url": bool(suspicious_urls or ip_urls),
        "has_trusted_url_only": total_urls > 0 and len(trusted_urls) == total_urls,
        "has_ip_url": bool(ip_urls),
        "has_suspicious_tld": has_suspicious_tld,
        "has_typosquatting": has_typosquatting,
        "has_dangerous_url_ext": has_dangerous_url_ext,
    }


def _dedupe_lower_matches(matches: Sequence[str]) -> List[str]:
    """Preserva orden de aparición eliminando duplicados sin distinguir mayúsculas."""
    seen = set()
    unique_items: List[str] = []
    for item in matches:
        normalized = item.lower()
        if normalized not in seen:
            seen.add(normalized)
            unique_items.append(normalized)
    return unique_items


def extract_bec_signals(text: str) -> List[str]:
    """Detecta señales de ingeniería social BEC sutil en español e inglés."""
    safe_text = "" if text is None else str(text)
    return _dedupe_lower_matches(BEC_SIGNAL_PATTERN.findall(safe_text))


def extract_heuristics(text: str) -> Dict[str, Any]:
    """Extrae señales IoC deterministas (URLs, urgencia multilingüe, extensiones y BEC)."""
    safe_text = "" if text is None else str(text)
    raw_urls = URL_PATTERN.findall(safe_text)
    urls_found = [
        cleaned
        for match in raw_urls
        if (cleaned := match.rstrip(".,;:!?)>]}\"'"))
    ]
    url_analysis = inspect_urls(urls_found)

    detected_urgency = _dedupe_lower_matches(URGENCY_PATTERN.findall(safe_text))
    detected_extensions = _dedupe_lower_matches(DANGEROUS_EXT_PATTERN.findall(safe_text))
    bec_signals = extract_bec_signals(safe_text)
    has_dangerous_ext = bool(detected_extensions or url_analysis["has_dangerous_url_ext"])

    return {
        "urls": urls_found,
        "num_urls": url_analysis["num_urls"],
        "ip_urls": url_analysis["ip_urls"],
        "trusted_urls": url_analysis["trusted_urls"],
        "suspicious_urls": url_analysis["suspicious_urls"],
        "neutral_urls": url_analysis["neutral_urls"],
        "url_details": url_analysis["url_details"],
        "has_malicious_url": url_analysis["has_malicious_url"],
        "has_trusted_url_only": url_analysis["has_trusted_url_only"],
        "has_ip_url": url_analysis["has_ip_url"],
        "has_suspicious_tld": url_analysis["has_suspicious_tld"],
        "has_typosquatting": url_analysis["has_typosquatting"],
        "has_dangerous_ext": has_dangerous_ext,
        "urgency_keywords": detected_urgency,
        "dangerous_extensions": detected_extensions,
        "bec_signals": bec_signals,
        "has_bec_signal": bool(bec_signals),
        "char_count": len(safe_text),
        "word_count": len(safe_text.split()),
    }


def extract_clean_structural_vector(text: str) -> List[float]:
    """Retorna el vector limpio anti-sesgo de 7 señales estructurales deterministas."""
    heuristics = extract_heuristics(text)
    return [
        float(heuristics["num_urls"]),
        1.0 if heuristics["has_ip_url"] else 0.0,
        1.0 if heuristics["has_suspicious_tld"] else 0.0,
        1.0 if heuristics["has_typosquatting"] else 0.0,
        1.0 if heuristics["has_dangerous_ext"] else 0.0,
        float(len(heuristics["urgency_keywords"])),
        1.0 if heuristics["has_bec_signal"] else 0.0,
    ]


def _sanitize_html_if_present(raw_text: str) -> Tuple[str, bool]:
    """Limpia marcado HTML crudo con strip_html_tags preservando enlaces <a href>."""
    if not raw_text:
        return "", False
    if RAW_HTML_TAG_PATTERN.search(raw_text):
        return strip_html_tags(raw_text).strip(), True
    return raw_text.strip(), False


def prepare_email_for_inference(
    subject: str,
    body: str,
    max_subject_chars: int = MAX_SUBJECT_CHARS,
    max_body_chars: int = MAX_BODY_CHARS,
    min_combined_chars: int = MIN_COMBINED_CHARS,
) -> Tuple[bool, str, str, bool]:
    """
    Valida límites de longitud de entrada y sanea HTML crudo antes de inferencia.

    Args:
        subject: Asunto del correo electrónico.
        body: Cuerpo del correo electrónico (texto plano o HTML crudo).
        max_subject_chars: Longitud máxima permitida para el asunto.
        max_body_chars: Longitud máxima permitida para el cuerpo.
        min_combined_chars: Longitud mínima combinada requerida para inferencia.

    Returns:
        Tupla (es_valido, texto_combinado_o_error, mensaje_error, html_saneado).
    """
    raw_subject = "" if subject is None else str(subject)
    raw_body = "" if body is None else str(body)

    if len(raw_subject) > max_subject_chars:
        return (
            False,
            "",
            f"El asunto excede el máximo permitido de {max_subject_chars} caracteres "
            f"(actual: {len(raw_subject)}).",
            False,
        )
    if len(raw_body) > max_body_chars:
        return (
            False,
            "",
            f"El cuerpo del correo excede el máximo permitido de {max_body_chars:,} caracteres "
            f"(actual: {len(raw_body):,}).",
            False,
        )

    clean_subject, subj_had_html = _sanitize_html_if_present(raw_subject)
    clean_body, body_had_html = _sanitize_html_if_present(raw_body)
    combined_text = f"{clean_subject} {clean_body}".strip()

    if len(combined_text) < min_combined_chars:
        return (
            False,
            "",
            f"El contenido combinado (asunto + cuerpo) debe tener al menos {min_combined_chars} "
            f"caracteres tras la limpieza (actual: {len(combined_text)}).",
            subj_had_html or body_had_html,
        )

    return True, combined_text, "", (subj_had_html or body_had_html)


def _has_any_risk_flag(flags: Tuple[bool, ...]) -> bool:
    """Retorna True si alguna bandera booleana de riesgo está activa."""
    return any(flags)


def _compute_trusted_workflow(heuristics: Dict[str, Any]) -> bool:
    """Retorna True cuando las URLs son exclusivamente de dominios confiables sin IoCs."""
    has_trusted_only = bool(heuristics.get("has_trusted_url_only", False))
    risk_signals = (
        bool(heuristics.get("has_malicious_url", False)),
        bool(heuristics.get("has_dangerous_ext", False)),
        bool(heuristics.get("dangerous_extensions")),
        bool(heuristics.get("ip_urls")),
        bool(heuristics.get("has_bec_signal", False)),
    )
    return has_trusted_only and not any(risk_signals)


def _evaluate_context_flags(heuristics: Dict[str, Any]) -> Tuple[bool, bool, bool]:
    """Evalúa banderas contextuales de cero-IoCs, flujo verificado y riesgo alto."""
    has_trusted_only = bool(heuristics.get("has_trusted_url_only", False))
    url_clean = int(heuristics.get("num_urls", 0)) == 0 or has_trusted_only
    urgency_count = len(heuristics.get("urgency_keywords", []))
    has_ext = _has_any_risk_flag((
        bool(heuristics.get("has_dangerous_ext", False)),
        bool(heuristics.get("dangerous_extensions")),
    ))
    has_malicious = bool(heuristics.get("has_malicious_url", False))
    has_bec = bool(heuristics.get("has_bec_signal", False))

    has_zero_iocs = all((url_clean, urgency_count == 0, not has_ext, not has_malicious, not has_bec))
    has_trusted_workflow = _compute_trusted_workflow(heuristics)
    high_risk_signals = (
        has_ext,
        len(heuristics.get("ip_urls", [])) > 0,
        has_malicious and urgency_count >= 2,
        urgency_count >= 3 and not has_trusted_workflow,
    )
    return has_zero_iocs, has_trusted_workflow, any(high_risk_signals)


def apply_contextual_guardrail(
    p_phishing_raw: float,
    heuristics: Dict[str, Any],
    threshold_high: float = 0.75,
    threshold_low: float = 0.35,
) -> Tuple[float, bool, bool]:
    """
    Aplica modulación probabilística contextual consistente sobre la probabilidad cruda:
      1. Contexto limpio/institucional (has_zero_iocs o has_trusted_workflow) -> P <= 0.05 (BAJO).
      2. IoCs armados o coerción no verificada (extensión peligrosa, IP directa,
         URL maliciosa + >=2 urgencias, o >=3 urgencias sin dominio confiable) -> max(P, 0.85) (ALTO).
      3. Señal BEC sutil sin dominio confiable -> garantiza al menos banda MEDIO (>= 0.45).
      4. URL maliciosa aislada (typosquatting o TLD de riesgo, sin escalamiento ALTO) ->
         eleva al menos a threshold_low + 0.07 (banda MEDIO) si el modelo base dio menor score.
    """
    if not (0.0 <= p_phishing_raw <= 1.0):
        raise ValueError(f"p_phishing_raw debe estar en [0, 1]; recibido {p_phishing_raw}")
    if not (0.0 <= threshold_low <= threshold_high <= 1.0):
        raise ValueError(f"Umbrales inválidos: low={threshold_low}, high={threshold_high}")

    has_zero_iocs, has_trusted_workflow, has_high_risk_iocs = _evaluate_context_flags(heuristics)
    has_malicious_url = bool(heuristics.get("has_malicious_url", False))
    has_bec_signal = bool(heuristics.get("has_bec_signal", False))

    if has_zero_iocs or has_trusted_workflow:
        reduced = min(p_phishing_raw, 0.05) if p_phishing_raw >= threshold_low else p_phishing_raw
        return reduced, p_phishing_raw >= threshold_low, has_zero_iocs

    if has_high_risk_iocs:
        return max(p_phishing_raw, 0.85), False, has_zero_iocs

    upper_cap = max(threshold_low, threshold_high - 0.01)
    if has_bec_signal:
        bec_floor = min(max(threshold_low + 0.10, 0.45), upper_cap)
        return max(p_phishing_raw, bec_floor), False, has_zero_iocs

    if has_malicious_url:
        medium_floor = min(threshold_low + 0.07, upper_cap)
        return max(p_phishing_raw, medium_floor), False, has_zero_iocs

    return p_phishing_raw, False, has_zero_iocs


def _assemble_hybrid_meta_row(
    prob_svm: float,
    prob_char: float | None,
    prob_bilstm: float,
    structural_vec: Sequence[float],
    feature_names: Sequence[str],
) -> List[float]:
    """Construye la fila de meta-características alineada con el artefacto híbrido cargado."""
    if prob_char is not None and "prob_char" in feature_names:
        return [prob_svm, prob_char, prob_bilstm, *structural_vec]
    return [prob_svm, prob_bilstm, *structural_vec[:6]]


def predict_engine_probability(
    text: str,
    engine_key: str,
    model_bundle: Dict[str, Any],
) -> Tuple[float, Dict[str, float]]:
    """
    Ejecuta inferencia en tiempo real sobre el motor seleccionado ('hybrid', 'svm', 'bilstm').

    Args:
        text: Texto combinado limpio del correo.
        engine_key: Identificador del motor ('hybrid', 'svm', 'bilstm').
        model_bundle: Diccionario con artefactos cargados en memoria.

    Returns:
        Tupla (probabilidad_phishing_cruda, desglose_probabilidades_componentes).
    """
    if not text or not str(text).strip():
        raise ValueError("El texto de entrada para inferencia no puede estar vacío.")
    if engine_key not in ("hybrid", "svm", "bilstm"):
        raise ValueError(f"Motor no soportado: {engine_key}")

    if engine_key == "svm":
        svm_pipeline = model_bundle["svm_pipeline"]
        prob_svm = float(svm_pipeline.predict_proba([text])[0, 1])
        return prob_svm, {"prob_svm": prob_svm}

    from scripts.train_bilstm import predict_bilstm_probabilities

    bilstm_model = model_bundle["bilstm_model"]
    bilstm_vocab = model_bundle["bilstm_vocab"]
    bilstm_max_seq_len = int(model_bundle["bilstm_max_seq_len"])
    prob_bilstm = float(
        predict_bilstm_probabilities(
            model=bilstm_model,
            texts=[text],
            vocab=bilstm_vocab,
            max_seq_len=bilstm_max_seq_len,
        )[0]
    )

    if engine_key == "bilstm":
        return prob_bilstm, {"prob_bilstm": prob_bilstm}

    svm_pipeline = model_bundle["svm_pipeline"]
    hybrid_artifact = model_bundle["hybrid_artifact"]
    prob_svm = float(svm_pipeline.predict_proba([text])[0, 1])

    char_pipeline = hybrid_artifact.get("char_pipeline")
    prob_char = float(char_pipeline.predict_proba([text])[0, 1]) if char_pipeline is not None else None

    structural_vec = extract_clean_structural_vector(text)
    feature_names = tuple(hybrid_artifact.get("feature_names", ()))
    meta_values = _assemble_hybrid_meta_row(
        prob_svm=prob_svm,
        prob_char=prob_char,
        prob_bilstm=prob_bilstm,
        structural_vec=structural_vec,
        feature_names=feature_names,
    )
    meta_row = np.asarray([meta_values], dtype=np.float64)
    prob_hybrid = float(hybrid_artifact["model"].predict_proba(meta_row)[0, 1])
    components: Dict[str, float] = {"prob_svm": prob_svm}
    if prob_char is not None:
        components["prob_char"] = prob_char
    components["prob_bilstm"] = prob_bilstm
    components["prob_hybrid"] = prob_hybrid
    return prob_hybrid, components


def classify_triage_risk(
    prob_phishing: float,
    threshold_low: float = 0.35,
    threshold_high: float = 0.75,
) -> Dict[str, Any]:
    """Convierte P(phishing) en la banda operativa ADR-002 (BAJO, MEDIO, ALTO)."""
    if prob_phishing < threshold_low:
        return {
            "level": "BAJO",
            "icon": "●",
            "css_class": "triage-low",
            "color": "#166534",
            "title": "Nivel de Riesgo: BAJO",
            "action": "El correo presenta patrones legítimos de facturación/crédito. Tránsito operativo normal.",
            "operational_status": "Aprobado para recepción y despacho estándar.",
        }
    if prob_phishing < threshold_high:
        return {
            "level": "MEDIO",
            "icon": "●",
            "css_class": "triage-medium",
            "color": "#92400e",
            "title": "Nivel de Riesgo: MEDIO",
            "action": "Correo sospechoso. Poner en cuarentena preventiva y solicitar confirmación telefónica al proveedor/cliente.",
            "operational_status": "En cuarentena preventiva. Requiere validación por analista de operaciones.",
        }
    return {
        "level": "ALTO",
        "icon": "●",
        "css_class": "triage-high",
        "color": "#991b1b",
        "title": "Nivel de Riesgo: ALTO",
        "action": "AMENAZA CRÍTICA DETECTADA. Bloqueo inmediato del mensaje y alerta automática al equipo de Seguridad TI.",
        "operational_status": "Bloqueado en el gateway de correo. Notificación de incidente enviada al SOC.",
    }
