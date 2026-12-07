#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
========================================================================================
TRABAJO FINAL: INTELIGENCIA ARTIFICIAL (38350) — UTP SJL — CICLO 2026-2
PROYECTO: SENTINELPHISH — NOVAFIN SOLUCIONES FINANCIERAS S.A.C.
MÓDULO: GATEWAY DE CORREO EN TIEMPO REAL VÍA IMAP SSL (FASE 4)
========================================================================================

DESCRIPCIÓN:
    Módulo de conectividad y extracción de correos entrantes mediante IMAP sobre SSL
    (puerto 993). Procesa mensajes en tiempo real desde la bandeja corporativa
    (ej. ventas@koxour.com), decodificando cabeceras RFC 822 (multilingües y multipart),
    extrayendo cuerpos plain-text y HTML saneado, e inspeccionando adjuntos.

SEGURIDAD (AppSec):
    - Aislamiento total de credenciales: cero almacenamiento permanente de contraseñas.
    - Soporte de timeouts estrictos para prevenir denegación de servicio por red.
    - Manejo seguro de excepciones sin volcar tokens ni contraseñas en logs.

AUTORES:
    - Oré, Flavio — Líder Técnico & Arquitectura IA
    - Huaman, Julio — Ingeniería de Datos & Evaluación
    - Zumaeta, Javier — Integración MVP & Gobernanza
========================================================================================
"""

import email
import email.header
import email.message
import html
import imaplib
import re
import socket
import ssl
from typing import Any, Dict, List, Optional, Tuple


# Regex compilada para remoción limpia de etiquetas HTML preservando espacios
_HTML_TAG_RE = re.compile(r"<[^>]+>")
_WHITESPACE_RE = re.compile(r"\s+")


def strip_html_tags(html_content: str) -> str:
    """
    Convierte contenido HTML a texto plano limpio mediante eliminación de etiquetas,
    reemplazo de saltos estructurales y resolución de entidades HTML.

    Args:
        html_content: Cadena con marcado HTML.

    Returns:
        Texto plano normalizado.
    """
    if not html_content:
        return ""

    text = html_content
    # Preservar URLs de destino en etiquetas <a> para no destruir enlaces sospechosos
    text = re.sub(
        r'<a\s+[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>',
        r' \2 \1 ',
        text,
        flags=re.IGNORECASE | re.DOTALL
    )
    # Reemplazo de saltos y párrafos por espacios/nuevas líneas
    text = re.sub(r"<(?:br|br/|p|/p|div|/div|tr|/tr)>", "\n", text, flags=re.IGNORECASE)
    # Remoción de scripts y estilos
    text = re.sub(r"<style.*?>.*?</style>", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<script.*?>.*?</script>", "", text, flags=re.DOTALL | re.IGNORECASE)
    # Eliminación de etiquetas remanentes
    text = _HTML_TAG_RE.sub(" ", text)
    # Decodificación de entidades (&nbsp;, &aacute;, etc.)
    text = html.unescape(text)
    # Compactación de espacios horizontales manteniendo estructura básica
    lines = [line.strip() for line in text.splitlines()]
    clean_lines = [line for line in lines if line]
    return "\n".join(clean_lines)


def decode_mime_header(raw_header: Optional[str]) -> str:
    """
    Decodifica cabeceras MIME RFC 2047 codificadas en UTF-8, ISO-8859-1, ASCII o Base64.

    Args:
        raw_header: Cadena cruda de la cabecera (Subject, From, etc.).

    Returns:
        Cadena decodificada en UTF-8 estándar.
    """
    if not raw_header:
        return ""

    decoded_fragments: List[str] = []
    try:
        parts = email.header.decode_header(raw_header)
        for fragment, encoding in parts:
            if isinstance(fragment, bytes):
                enc = encoding or "utf-8"
                try:
                    decoded_fragments.append(fragment.decode(enc, errors="replace"))
                except (LookupError, UnicodeDecodeError):
                    decoded_fragments.append(fragment.decode("latin-1", errors="replace"))
            else:
                decoded_fragments.append(str(fragment))
    except Exception:
        return str(raw_header)

    return " ".join(decoded_fragments).strip()


def _decode_part_payload(part: email.message.Message) -> str:
    """
    Extrae y decodifica el payload de texto de una parte MIME individual.

    Args:
        part: Objeto Message de la parte MIME.

    Returns:
        Texto decodificado.
    """
    payload = part.get_payload(decode=True)
    if not payload or not isinstance(payload, bytes):
        return ""

    charset = part.get_content_charset() or "utf-8"
    try:
        return payload.decode(charset, errors="replace")
    except (LookupError, UnicodeDecodeError):
        return payload.decode("latin-1", errors="replace")


def extract_email_payload(msg: email.message.Message) -> Tuple[str, str, List[str]]:
    """
    Recorre iterativamente las partes MIME del correo extrayendo texto plano, HTML y adjuntos.

    Args:
        msg: Objeto email.message.Message parseado.

    Returns:
        Tupla con (cuerpo_plain, cuerpo_html, lista_nombres_adjuntos).
    """
    plain_parts: List[str] = []
    html_parts: List[str] = []
    attachments: List[str] = []

    if msg.is_multipart():
        for part in msg.walk():
            content_disposition = str(part.get("Content-Disposition", ""))
            content_type = part.get_content_type()
            filename = part.get_filename()

            if filename:
                decoded_filename = decode_mime_header(filename)
                attachments.append(decoded_filename)
                continue

            if "attachment" in content_disposition.lower():
                continue

            if content_type == "text/plain":
                plain_parts.append(_decode_part_payload(part))
            elif content_type == "text/html":
                html_parts.append(_decode_part_payload(part))
    else:
        content_type = msg.get_content_type()
        text_content = _decode_part_payload(msg)
        if content_type == "text/html":
            html_parts.append(text_content)
        else:
            plain_parts.append(text_content)

    body_plain = "\n".join(filter(None, plain_parts)).strip()
    body_html = "\n".join(filter(None, html_parts)).strip()
    return body_plain, body_html, attachments


def parse_rfc822_message(raw_bytes: bytes, msg_id: str = "") -> Dict[str, Any]:
    """
    Parsea los bytes crudos de un mensaje RFC 822 y construye una estructura unificada
    adecuada para el motor de inferencia y la interfaz visual.

    Args:
        raw_bytes: Contenido binario del mensaje de correo.
        msg_id: Identificador del mensaje en el servidor IMAP.

    Returns:
        Diccionario con metadatos, textos decodificados y adjuntos.
    """
    msg = email.message_from_bytes(raw_bytes)

    subject = decode_mime_header(msg.get("Subject", "(Sin Asunto)"))
    sender = decode_mime_header(msg.get("From", "(Remitente Desconocido)"))
    recipient = decode_mime_header(msg.get("To", ""))
    date_str = decode_mime_header(msg.get("Date", ""))

    body_plain, body_html, attachments = extract_email_payload(msg)

    clean_html = strip_html_tags(body_html) if body_html else ""
    if not body_plain and clean_html:
        clean_text = clean_html
    elif body_plain and clean_html and len(body_plain.strip()) < 30 and len(clean_html.strip()) > len(body_plain.strip()):
        clean_text = clean_html
    else:
        clean_text = body_plain if body_plain else clean_html

    return {
        "id": msg_id,
        "subject": subject,
        "from": sender,
        "to": recipient,
        "date": date_str,
        "body_plain": body_plain,
        "body_html": body_html,
        "cleaned_text": clean_text,
        "attachments": attachments,
    }


def _fetch_single_email(
    client: imaplib.IMAP4_SSL,
    msg_id_bytes: bytes,
    mark_read: bool
) -> Optional[Dict[str, Any]]:
    """
    Descarga y parsea un correo individual por su ID de mensaje IMAP.

    Args:
        client: Cliente IMAP conectado y autenticado.
        msg_id_bytes: Identificador numérico del mensaje.
        mark_read: Si es False, usa BODY.PEEK[] para lectura pasiva sin marcar \\Seen.

    Returns:
        Diccionario con datos del correo o None si ocurre un fallo.
    """
    fetch_cmd = "(RFC822)" if mark_read else "(BODY.PEEK[])"
    fetch_status, fetch_data = client.fetch(msg_id_bytes, fetch_cmd)
    if fetch_status != "OK" or not fetch_data:
        return None

    raw_bytes = b""
    for response_part in fetch_data:
        if isinstance(response_part, tuple) and len(response_part) > 1:
            raw_bytes = response_part[1]
            break

    if not raw_bytes:
        return None

    msg_id_str = msg_id_bytes.decode("ascii", errors="ignore")
    return parse_rfc822_message(raw_bytes, msg_id=msg_id_str)


def _validate_fetch_args(host: str, port: int, username: str, password: str, limit: int) -> Optional[str]:
    """Valida los parámetros requeridos para la conexión IMAP."""
    if not host or not host.strip():
        return "Error de validación: El host IMAP no puede estar vacío."
    if port <= 0 or port > 65535:
        return f"Error de validación: Puerto IMAP inválido ({port}). Debe estar entre 1 y 65535."
    if not username or not username.strip():
        return "Error de validación: El usuario IMAP no puede estar vacío."
    if not password:
        return "Error de validación: La contraseña no fue proporcionada."
    if limit <= 0:
        return "Error de validación: El límite de correos debe ser mayor a 0."
    return None


def fetch_inbox_emails(
    host: str,
    port: int,
    username: str,
    password: str,
    limit: int = 10,
    mark_read: bool = False,
    timeout_sec: float = 15.0
) -> Tuple[bool, str, List[Dict[str, Any]]]:
    """
    Se conecta al servidor IMAP vía SSL (puerto 993), autentica con credenciales seguras,
    consulta la bandeja INBOX y descarga los mensajes más recientes.

    Args:
        host: Nombre de host del servidor IMAP (ej. 'koxour.com').
        port: Puerto IMAP SSL (típicamente 993).
        username: Usuario o cuenta de correo (ej. 'ventas@koxour.com').
        password: Clave de acceso provista de forma segura en memoria.
        limit: Cantidad máxima de correos recientes a recuperar.
        mark_read: Si es True, marca los correos como leídos al descargar.
        timeout_sec: Tiempo límite de espera para socket/conexión.

    Returns:
        Tupla (éxito, mensaje_de_estado, lista_de_correos).
    """
    # Fail-fast validation
    val_err = _validate_fetch_args(host, port, username, password, limit)
    if val_err:
        return False, val_err, []

    client: Optional[imaplib.IMAP4_SSL] = None
    try:
        # Contexto SSL seguro
        ssl_ctx = ssl.create_default_context()
        socket.setdefaulttimeout(timeout_sec)

        client = imaplib.IMAP4_SSL(host.strip(), port, ssl_context=ssl_ctx)
        client.login(username.strip(), password)

        select_status, _ = client.select("INBOX", readonly=not mark_read)
        if select_status != "OK":
            return False, f"No se pudo acceder a la carpeta INBOX (Estado: {select_status}).", []

        search_status, search_data = client.search(None, "ALL")
        if search_status != "OK" or not search_data:
            return False, f"Fallo al buscar mensajes en INBOX (Estado: {search_status}).", []

        id_tokens = search_data[0].split()
        if not id_tokens:
            return True, "Bandeja de entrada vacía. Cero correos encontrados.", []

        # Obtener los últimos N mensajes (más recientes al final de la lista de IDs)
        selected_ids = id_tokens[-limit:]
        selected_ids.reverse()  # Orden descendente (más nuevo primero)

        emails: List[Dict[str, Any]] = []
        for msg_id_bytes in selected_ids:
            item = _fetch_single_email(client, msg_id_bytes, mark_read=mark_read)
            if item:
                emails.append(item)

        msg_count = len(emails)
        status_msg = f"Se recuperaron exitosamente {msg_count} correo(s) reciente(s) desde {username}."
        return True, status_msg, emails

    except imaplib.IMAP4.error as imap_err:
        return False, f"Error de autenticación o protocolo IMAP: {imap_err}", []
    except (socket.timeout, TimeoutError):
        return False, f"Tiempo de espera agotado ({timeout_sec}s) al contactar {host}:{port}.", []
    except ssl.SSLError as ssl_err:
        return False, f"Error de negociación SSL/TLS con {host}: {ssl_err}", []
    except (ConnectionRefusedError, OSError) as net_err:
        return False, f"Error de conexión de red hacia {host}:{port}: {net_err}", []
    except Exception as exc:
        return False, f"Error inesperado al consultar bandeja IMAP: {type(exc).__name__}: {exc}", []
    finally:
        if client is not None:
            try:
                client.close()
            except Exception:
                pass
            try:
                client.logout()
            except Exception:
                pass
