#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Auditor Automático de Calidad del Informe Final UTP (FO-10).

Verifica mediante PyPDF sobre el PDF objetivo:
  1. Ausencia de cifras/términos obsoletos (37,118; 19,874; 17,243; "metabólico";
     "se entrenarán"; "Linh et al. (2026)" duplicado; doble numeración "2.5.3.").
  2. Presencia de los 12 capítulos obligatorios (CAPÍTULO I a CAPÍTULO XII).
  3. Presencia de Tabla 2.1, tabla Baseline / Modelo avanzado / Modelo optimizado,
     Análisis de Errores, latencia p50/p95, Cap. IX (Matriz RACI, Ley N° 29733,
     monitoreo, reentrenamiento), 5 conclusiones en Cap. X y Apéndice.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import pypdf

DEFAULT_PDF_NAME = "APF2-sistema_inteligente_de_deteccion_de_phishing-utp.pdf"
ROMAN_CHAPTERS: Tuple[str, ...] = (
    "I", "II", "III", "IV", "V", "VI",
    "VII", "VIII", "IX", "X", "XI", "XII",
)


def parse_arguments() -> argparse.Namespace:
    """Configura los argumentos CLI del auditor de PDF."""
    parser = argparse.ArgumentParser(
        description="Auditoría automática de calidad y completitud del PDF final UTP.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--pdf",
        type=str,
        default=DEFAULT_PDF_NAME,
        help="Ruta al archivo PDF del informe a auditar.",
    )
    return parser.parse_args()


def resolve_pdf_path(pdf_arg: str) -> Path:
    """Resuelve la ruta del PDF relativo al CWD o a la raíz del proyecto IA."""
    candidate = Path(pdf_arg)
    if candidate.is_file():
        return candidate.resolve()
    project_root = Path(__file__).resolve().parent.parent
    alt_candidate = project_root / pdf_arg
    if alt_candidate.is_file():
        return alt_candidate.resolve()
    raise FileNotFoundError(f"No se encontró el archivo PDF para auditar: {pdf_arg}")


def extract_normalized_pdf_text(pdf_path: Path) -> Tuple[str, int]:
    """Extrae y normaliza el texto completo de todas las páginas del PDF."""
    reader = pypdf.PdfReader(str(pdf_path))
    raw_pages = [page.extract_text() or "" for page in reader.pages]
    raw_joined = "\n".join(raw_pages)
    normalized = re.sub(r"\s+", " ", raw_joined).strip()
    return normalized, len(reader.pages)


def _record_check(
    results: List[Tuple[str, bool, str]],
    name: str,
    passed: bool,
    detail: str,
) -> None:
    """Registra e imprime un resultado individual de auditoría."""
    status = "PASS" if passed else "FAIL"
    print(f"[{status}] {name}: {detail}")
    results.append((name, passed, detail))


def _check_obsolete_items(
    norm_text: str,
    results: List[Tuple[str, bool, str]],
) -> None:
    """Verifica ausencia de cifras obsoletas, errores léxicos y duplicados."""
    forbidden_patterns: Sequence[Tuple[str, str]] = (
        ("Sin cifra obsoleta 37,118", r"\b37[,.]?118\b"),
        ("Sin cifra obsoleta 19,874", r"\b19[,.]?874\b"),
        ("Sin cifra obsoleta 17,243", r"\b17[,.]?243\b"),
        ("Sin término 'metabólico'", r"metab[oó]lic[oa]s?"),
        ("Sin futuro 'se entrenarán'", r"se\s+entrenar[aá]n"),
    )
    for label, pattern in forbidden_patterns:
        matches = re.findall(pattern, norm_text, flags=re.IGNORECASE)
        _record_check(
            results,
            label,
            len(matches) == 0,
            f"{len(matches)} coincidencia(s)" if matches else "0 coincidencias",
        )

    linh_matches = re.findall(r"Linh\s+et\s+al\.?\s*\(?2026\)?", norm_text, flags=re.IGNORECASE)
    bib_match = re.search(
        r"(?:CAP[IÍ]TULO\s+XI\b|REFERENCIAS|BIBLIOGRAF[IÍ]A)(.*?)(?:AP[EÉ]NDICE|$)",
        norm_text,
        flags=re.IGNORECASE,
    )
    bib_segment = bib_match.group(1) if bib_match else ""
    linh_in_bib = re.findall(r"Linh\s+et\s+al\.?\s*\(?2026\)?", bib_segment, flags=re.IGNORECASE)
    linh_duplicated = len(linh_in_bib) > 1 or (not bib_segment and len(linh_matches) > 1)
    _record_check(
        results,
        "Sin 'Linh et al. (2026)' duplicado",
        not linh_duplicated,
        f"total={len(linh_matches)}, en_bibliografía={len(linh_in_bib)}",
    )

    dup_253_matches = re.findall(r"\b2\.5\.3\.\s+([^\d]{3,40})", norm_text)
    distinct_titles = {re.sub(r"\s+", " ", item.strip().lower())[:25] for item in dup_253_matches}
    has_dup_253 = len(distinct_titles) > 1 or len(dup_253_matches) > 2
    _record_check(
        results,
        "Sin doble numeración '2.5.3.'",
        not has_dup_253,
        f"apariciones={len(dup_253_matches)}, títulos_distintos={len(distinct_titles)}",
    )


def _check_chapters_and_structure(
    norm_text: str,
    results: List[Tuple[str, bool, str]],
) -> None:
    """Verifica presencia de CAPÍTULO I..XII, tablas, latencia, Cap IX, Cap X y Apéndice."""
    missing_chapters = [
        roman
        for roman in ROMAN_CHAPTERS
        if not re.search(rf"\bCAP[IÍ]TULO\s+{roman}\b", norm_text, flags=re.IGNORECASE)
    ]
    _record_check(
        results,
        "Presencia de 12 capítulos (CAPÍTULO I a CAPÍTULO XII)",
        len(missing_chapters) == 0,
        "Todos presentes (12/12)" if not missing_chapters else f"Faltan: {', '.join(missing_chapters)}",
    )

    required_tokens: Sequence[Tuple[str, str]] = (
        ("Tabla 2.1 presente", r"\bTabla\s+2\.1\b"),
        ("Tabla rol: Baseline", r"\bBaseline\b"),
        ("Tabla rol: Modelo avanzado", r"Modelo\s+avanzado"),
        ("Tabla rol: Modelo optimizado", r"Modelo\s+optimizado"),
        ("Sección Análisis de Errores", r"An[aá]lisis\s+de\s+Errores"),
        ("Métrica de latencia p50", r"\bp50\b"),
        ("Métrica de latencia p95", r"\bp95\b"),
        ("Apéndice presente", r"\bAp[eé]ndice\b"),
    )
    for label, pattern in required_tokens:
        found = bool(re.search(pattern, norm_text, flags=re.IGNORECASE))
        _record_check(results, label, found, "Presente" if found else "Ausente")


def _extract_last_chapter_segment(
    norm_text: str,
    chapter_roman: str,
    next_chapter_roman: str,
) -> str:
    """Extrae el cuerpo del capítulo desde su última aparición en el texto.

    Evita falsos positivos sobre índices o tablas de contenido iniciales donde
    ``CAPÍTULO <roman>`` aparece antes del desarrollo real, localizando la
    última aparición del capítulo objetivo y recortando hasta la siguiente
    ocurrencia de ``CAPÍTULO <next_chapter_roman>`` posterior a ella.

    Args:
        norm_text: Texto completo normalizado extraído del documento PDF.
        chapter_roman: Numeral romano del capítulo objetivo (p. ej. ``"IX"``).
        next_chapter_roman: Numeral romano del capítulo siguiente (p. ej. ``"X"``).
            Si está vacío, recorta hasta el final del documento.

    Returns:
        Subcadena correspondiente al contenido del capítulo objetivo, o cadena
        vacía si ``norm_text`` está vacío o no contiene el capítulo.
    """
    if not norm_text or not chapter_roman.strip():
        return ""

    chapter_pattern = rf"\bCAP[IÍ]TULO\s+{re.escape(chapter_roman.strip())}\b"
    chapter_matches = list(re.finditer(chapter_pattern, norm_text, flags=re.IGNORECASE))
    if not chapter_matches:
        return ""

    start_pos = chapter_matches[-1].end()
    if not next_chapter_roman.strip():
        return norm_text[start_pos:]

    next_pattern = rf"\bCAP[IÍ]TULO\s+{re.escape(next_chapter_roman.strip())}\b"
    next_match = re.search(next_pattern, norm_text[start_pos:], flags=re.IGNORECASE)
    end_pos = start_pos + next_match.start() if next_match else len(norm_text)
    return norm_text[start_pos:end_pos]


def _check_chapter_ix_and_x(
    norm_text: str,
    results: List[Tuple[str, bool, str]],
) -> None:
    """Verifica contenido obligatorio de Cap. IX (Gobernanza) y Cap. X (5 conclusiones).

    Ignora ocurrencias previas en el índice (``ÍNDICE``) delegando el recorte
    de cada sección a ``_extract_last_chapter_segment``.

    Args:
        norm_text: Texto completo normalizado del documento PDF.
        results: Lista acumuladora donde se registran tuplas ``(nombre, paso, detalle)``.
    """
    cap_ix_text = _extract_last_chapter_segment(norm_text, "IX", "X")
    cap_ix_checks: Sequence[Tuple[str, str]] = (
        ("Cap. IX: Matriz RACI", r"Matriz\s+RACI"),
        ("Cap. IX: Ley N° 29733", r"Ley\s+N\.?\s*°?\s*29733"),
        ("Cap. IX: Monitoreo", r"\bmonitoreo\b"),
        ("Cap. IX: Reentrenamiento", r"\breentrenamiento\b"),
    )
    for label, pattern in cap_ix_checks:
        found = bool(cap_ix_text and re.search(pattern, cap_ix_text, flags=re.IGNORECASE))
        _record_check(
            results,
            label,
            found,
            "Presente en Cap. IX" if found else "Ausente en Cap. IX (o falta Cap. IX)",
        )

    cap_x_text = _extract_last_chapter_segment(norm_text, "X", "XI")
    conclusion_markers = re.findall(
        r"(?:Conclusi[oó]n\s*[1-5]\b|(?:^|\s)[1-5]\.\s+[A-ZÁÉÍÓÚÑ])",
        cap_x_text,
        flags=re.IGNORECASE,
    )
    has_five_conclusions = bool(cap_x_text) and len(conclusion_markers) >= 5
    _record_check(
        results,
        "Cap. X: 5 conclusiones",
        has_five_conclusions,
        f"marcadores_detectados={len(conclusion_markers)}" if cap_x_text else "Falta CAPÍTULO X",
    )


def audit_pdf_document(pdf_path: Path) -> Tuple[bool, Dict[str, int]]:
    """Ejecuta la auditoría completa sobre el PDF y retorna (todo_ok, resumen)."""
    norm_text, page_count = extract_normalized_pdf_text(pdf_path)
    print(f"\n=== AUDITORÍA DE PDF: {pdf_path.name} ({page_count} páginas) ===\n")

    results: List[Tuple[str, bool, str]] = []
    _check_obsolete_items(norm_text, results)
    _check_chapters_and_structure(norm_text, results)
    _check_chapter_ix_and_x(norm_text, results)

    passed_count = sum(1 for _, passed, _ in results if passed)
    failed_count = len(results) - passed_count
    print(f"\nRESUMEN AUDITORÍA: {passed_count}/{len(results)} checks PASS | {failed_count} FAIL\n")
    return failed_count == 0, {
        "total": len(results),
        "passed": passed_count,
        "failed": failed_count,
        "pages": page_count,
    }


def main() -> None:
    """Punto de entrada CLI del auditor de PDF."""
    args = parse_arguments()
    pdf_path = resolve_pdf_path(args.pdf)
    all_passed, _ = audit_pdf_document(pdf_path)
    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
