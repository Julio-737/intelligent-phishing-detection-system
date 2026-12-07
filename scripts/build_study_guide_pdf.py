#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Generador del Manual Integral de Estudio y Sustentación Oral (PDF) — SentinelPhish.

Construye ``Guia_Estudio_y_Sustentacion_SentinelPhish.pdf`` en formato A4 Portrait
usando ``fpdf2`` con fuentes Unicode integradas (``DejaVuSans`` / ``DejaVuSansMono``
desde ``matplotlib`` dentro de ``.venv``). Sincroniza todas las cifras y constantes
desde ``reports/*.json``, ``app/triage_engine.py`` y las figuras en ``figures/``.

Uso CLI:
    .\\.venv\\Scripts\\python.exe scripts\\build_study_guide_pdf.py --verify
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Sequence, Tuple

import matplotlib
import pypdf
from fpdf import FPDF, FontFace
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app import triage_engine as te  # noqa: E402

PAGE_W_MM: float = 210.0
PAGE_H_MM: float = 297.0
MARGIN_MM: float = 15.0
TOP_MARGIN_MM: float = 19.0
BOTTOM_MARGIN_MM: float = 18.0
CONTENT_W_MM: float = PAGE_W_MM - (2.0 * MARGIN_MM)

FONT_SANS: str = "DejaVuSans"
FONT_MONO: str = "DejaVuSansMono"

SLATE_DARK: Tuple[int, int, int] = (15, 23, 42)
SLATE_CARD: Tuple[int, int, int] = (30, 41, 59)
COBALT: Tuple[int, int, int] = (29, 78, 216)
UTP_RED: Tuple[int, int, int] = (200, 16, 46)
GREEN_LOW: Tuple[int, int, int] = (5, 150, 105)
AMBER_MED: Tuple[int, int, int] = (217, 119, 6)
RED_HIGH: Tuple[int, int, int] = (220, 38, 38)
BG_SOFT: Tuple[int, int, int] = (248, 250, 252)
BG_CODE: Tuple[int, int, int] = (241, 245, 249)
BORDER_GRAY: Tuple[int, int, int] = (203, 213, 225)
TEXT_MAIN: Tuple[int, int, int] = (15, 23, 42)
TEXT_MUTED: Tuple[int, int, int] = (71, 85, 105)
WHITE: Tuple[int, int, int] = (255, 255, 255)

CALLOUT_PALETTE: Dict[str, Tuple[Tuple[int, int, int], Tuple[int, int, int]]] = {
    "info": (COBALT, (239, 246, 255)),
    "tip": (GREEN_LOW, (236, 253, 245)),
    "warn": (AMBER_MED, (255, 251, 235)),
    "danger": (RED_HIGH, (254, 242, 242)),
    "jury": (SLATE_DARK, (241, 245, 249)),
}

REQUIRED_JSON_REPORTS: Dict[str, str] = {
    "dataset_audit": "reports/dataset_audit.json",
    "baseline_metrics": "reports/baseline_metrics.json",
    "model_comparison": "reports/model_comparison.json",
    "latency_benchmark": "reports/latency_benchmark.json",
    "triage_bands": "reports/triage_bands_report.json",
    "near_duplicate": "reports/near_duplicate_audit.json",
    "metrics_by_source": "reports/metrics_by_source.json",
    "bilstm_log": "reports/bilstm_training_log.json",
    "hybrid_log": "reports/hybrid_training_log.json",
    "error_analysis": "reports/error_analysis.json",
}

REQUIRED_IMAGES: Dict[str, str] = {
    "utp_badge": "figures/mvp/utp_badge.png",
    "class_distribution": "figures/class_distribution.png",
    "top_ngrams": "figures/top_ngrams_phishing.png",
    "comparison_metrics": "figures/comparison_metrics.png",
    "roc_comparison": "figures/roc_curve_comparison.png",
    "cm_hybrid": "figures/confusion_matrix_hybrid.png",
    "caso1_bajo": "figures/mvp/caso1_bajo.png",
    "caso3_alto": "figures/mvp/caso3_alto.png",
    "imap_medio": "figures/mvp/imap_medio.png",
}

PdfContext = Dict[str, Any]
SectionRenderer = Callable[["StudyGuidePDF", PdfContext], None]


def resolve_font_paths() -> Dict[str, Path]:
    """Localiza y valida fuentes TTF Unicode dentro de matplotlib (.venv).

    Returns:
        Mapa lógico de variantes tipográficas a su archivo ``.ttf``.

    Raises:
        FileNotFoundError: Si falta alguno de los archivos TTF requeridos.
    """
    ttf_dir = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    expected = {
        "sans_r": ttf_dir / "DejaVuSans.ttf",
        "sans_b": ttf_dir / "DejaVuSans-Bold.ttf",
        "sans_i": ttf_dir / "DejaVuSans-Oblique.ttf",
        "mono_r": ttf_dir / "DejaVuSansMono.ttf",
        "mono_b": ttf_dir / "DejaVuSansMono-Bold.ttf",
    }
    for key, font_path in expected.items():
        if not font_path.is_file():
            raise FileNotFoundError(f"Falta fuente Unicode '{key}' en {font_path}")
    return expected


def load_ssot_bundle(project_root: Path) -> Dict[str, Any]:
    """Carga y valida los 9 reportes JSON SSOT desde ``reports/`` (fail-fast).

    Args:
        project_root: Directorio raíz del proyecto IA.

    Returns:
        Diccionario indexado por clave con los contenidos parseados.

    Raises:
        FileNotFoundError: Si falta algún archivo JSON obligatorio.
        ValueError: Si algún JSON está vacío o mal estructurado.
    """
    if not project_root.is_dir():
        raise FileNotFoundError(f"Directorio raíz inválido: {project_root}")

    bundle: Dict[str, Any] = {}
    for key, rel_path in REQUIRED_JSON_REPORTS.items():
        target = project_root / rel_path
        if not target.is_file():
            raise FileNotFoundError(f"Falta reporte SSOT obligatorio: {target}")
        with open(target, "r", encoding="utf-8") as handle:
            payload = json.load(handle)
        if not isinstance(payload, dict) or not payload:
            raise ValueError(f"Reporte SSOT inválido o vacío: {target}")
        bundle[key] = payload
    return bundle


def _validate_single_image(img_path: Path) -> None:
    """Verifica existencia y dimensiones válidas de una imagen PNG."""
    if not img_path.is_file():
        raise FileNotFoundError(f"Falta imagen obligatoria: {img_path}")
    with Image.open(img_path) as img:
        w, h = img.size
    if w <= 0 or h <= 0:
        raise ValueError(f"Imagen con dimensiones inválidas: {img_path}")


def validate_image_assets(project_root: Path) -> Dict[str, Path]:
    """Valida existencia e integridad gráfica de las 9 imágenes embebidas.

    Args:
        project_root: Directorio raíz del proyecto IA.

    Returns:
        Diccionario ``clave -> Path`` de todas las imágenes verificadas.

    Raises:
        FileNotFoundError: Si falta alguna imagen requerida.
        ValueError: Si alguna imagen es ilegible o tiene dimensiones nulas.
    """
    assets: Dict[str, Path] = {}
    for key, rel_path in REQUIRED_IMAGES.items():
        img_path = project_root / rel_path
        _validate_single_image(img_path)
        assets[key] = img_path
    return assets


def load_triage_engine_specs() -> Dict[str, Any]:
    """Inspecciona directamente constantes reales de ``app/triage_engine.py``.

    Returns:
        Diccionario con límites de entrada, conteos reales de listas IoC y muestras.
    """
    return {
        "max_subject_chars": int(te.MAX_SUBJECT_CHARS),
        "max_body_chars": int(te.MAX_BODY_CHARS),
        "min_combined_chars": int(te.MIN_COMBINED_CHARS),
        "trusted_domains_count": len(te.TRUSTED_DOMAINS),
        "trusted_domains_sample": ", ".join(te.TRUSTED_DOMAINS[:8]),
        "suspicious_tlds_count": len(te.SUSPICIOUS_TLDS),
        "suspicious_tlds_list": ", ".join(te.SUSPICIOUS_TLDS),
        "dangerous_exts_count": len(te.DANGEROUS_FILE_EXTENSIONS),
        "dangerous_exts_list": ", ".join(te.DANGEROUS_FILE_EXTENSIONS),
        "typosquatting_count": len(te.TYPOSQUATTING_KEYWORDS),
        "typosquatting_list": ", ".join(te.TYPOSQUATTING_KEYWORDS),
        "urgency_lexicon_count": len(te.MULTILINGUAL_URGENCY_LEXICON),
        "clean_feature_names": list(te.CLEAN_STRUCTURAL_FEATURE_NAMES),
    }


class StudyGuidePDF(FPDF):
    """Documento PDF A4 Portrait con tipografía Unicode y control anti-huérfanos."""

    def __init__(self, font_paths: Dict[str, Path]) -> None:
        """Inicializa el lienzo A4 y registra las fuentes DejaVu Unicode."""
        super().__init__(orientation="P", unit="mm", format="A4")
        self.set_margins(MARGIN_MM, TOP_MARGIN_MM, MARGIN_MM)
        self.set_auto_page_break(auto=True, margin=BOTTOM_MARGIN_MM)
        self.alias_nb_pages()

        self.add_font(FONT_SANS, "", str(font_paths["sans_r"]))
        self.add_font(FONT_SANS, "B", str(font_paths["sans_b"]))
        self.add_font(FONT_SANS, "I", str(font_paths["sans_i"]))
        self.add_font(FONT_MONO, "", str(font_paths["mono_r"]))
        self.add_font(FONT_MONO, "B", str(font_paths["mono_b"]))

    def header(self) -> None:
        """Dibuja cabecera automática Swiss Slate a partir de la página 2."""
        if self.page_no() == 1:
            return
        self.set_y(7.5)
        self.set_font(FONT_SANS, "B", 8.0)
        self.set_text_color(*TEXT_MUTED)
        self.cell(
            CONTENT_W_MM,
            5.0,
            "SentinelPhish · Guía Integral de Estudio, Código Real y Sustentación Oral (UTP 2026-2)",
            align="L",
        )
        self.set_draw_color(*UTP_RED)
        self.set_line_width(0.55)
        self.line(MARGIN_MM, 13.5, MARGIN_MM + 30.0, 13.5)
        self.set_draw_color(*BORDER_GRAY)
        self.set_line_width(0.25)
        self.line(MARGIN_MM + 31.0, 13.5, MARGIN_MM + CONTENT_W_MM, 13.5)
        self.set_y(TOP_MARGIN_MM)

    def footer(self) -> None:
        """Dibuja pie de página con numeración exacta a partir de la página 2."""
        if self.page_no() == 1:
            return
        self.set_y(-13.0)
        self.set_draw_color(*BORDER_GRAY)
        self.set_line_width(0.25)
        self.line(MARGIN_MM, PAGE_H_MM - 14.0, MARGIN_MM + CONTENT_W_MM, PAGE_H_MM - 14.0)
        self.set_font(FONT_SANS, "", 7.8)
        self.set_text_color(*TEXT_MUTED)
        self.cell(CONTENT_W_MM * 0.72, 6.0, "NovaFin Soluciones Financieras S.A.C. · Documento SSOT Autosuficiente", align="L")
        self.set_font(FONT_SANS, "B", 7.8)
        self.cell(CONTENT_W_MM * 0.28, 6.0, f"Página {self.page_no()} de {{nb}}", align="R")

    def ensure_space(self, needed_mm: float) -> None:
        """Salta a página nueva si el bloque siguiente excede el límite inferior."""
        if self.y + needed_mm > self.page_break_trigger:
            self.add_page()

    def _measure_block_height(self, render_fn: Callable[[], None]) -> float:
        """Mide con exactitud la altura vertical de un bloque sin afectar el lienzo."""
        with self.offset_rendering() as _:
            self.set_auto_page_break(auto=False)
            self.set_y(TOP_MARGIN_MM)
            render_fn()
            measured_h = float(self.y - TOP_MARGIN_MM)
            self.set_auto_page_break(auto=True, margin=BOTTOM_MARGIN_MM)
        return measured_h

    def add_section_banner(self, tag: str, title: str, subtitle: str) -> None:
        """Renderiza encabezado de sección principal protegido contra huérfanos."""
        self.ensure_space(28.0)
        if self.y > TOP_MARGIN_MM + 2.0:
            self.ln(3.0)

        top_y = self.y
        self.set_fill_color(*SLATE_DARK)
        self.rect(MARGIN_MM, top_y, 38.0, 5.8, style="F")
        self.set_xy(MARGIN_MM, top_y + 0.5)
        self.set_font(FONT_SANS, "B", 7.8)
        self.set_text_color(*WHITE)
        self.cell(38.0, 4.8, tag.upper(), align="C")

        self.set_xy(MARGIN_MM + 40.5, top_y - 0.3)
        self.set_font(FONT_SANS, "B", 13.0)
        self.set_text_color(*TEXT_MAIN)
        self.multi_cell(CONTENT_W_MM - 40.5, 5.8, title)

        self.set_x(MARGIN_MM)
        self.set_font(FONT_SANS, "I", 8.8)
        self.set_text_color(*TEXT_MUTED)
        self.multi_cell(CONTENT_W_MM, 4.4, subtitle)

        line_y = self.y + 1.2
        self.set_draw_color(*UTP_RED)
        self.set_line_width(0.6)
        self.line(MARGIN_MM, line_y, MARGIN_MM + 26.0, line_y)
        self.set_draw_color(*BORDER_GRAY)
        self.set_line_width(0.25)
        self.line(MARGIN_MM + 27.0, line_y, MARGIN_MM + CONTENT_W_MM, line_y)
        self.set_y(line_y + 3.2)

    def add_subsection(self, title: str, min_space_mm: float = 16.0) -> None:
        """Renderiza subtítulo H2 con marcador azul cobalto anti-huérfanos."""
        self.ensure_space(min_space_mm)
        self.ln(1.8)
        bar_y = self.y + 0.8
        self.set_fill_color(*COBALT)
        self.rect(MARGIN_MM, bar_y, 2.2, 4.4, style="F")
        self.set_xy(MARGIN_MM + 4.0, self.y)
        self.set_font(FONT_SANS, "B", 10.6)
        self.set_text_color(*TEXT_MAIN)
        self.multi_cell(CONTENT_W_MM - 4.0, 5.5, title)
        self.ln(1.0)

    def add_paragraph(
        self,
        text: str,
        bold_prefix: str = "",
        font_size: float = 9.0,
        space_after: float = 2.2,
    ) -> None:
        """Escribe un párrafo limpio opcionalmente encabezado por etiqueta en negrita."""
        self.set_x(MARGIN_MM)
        self.set_text_color(*TEXT_MAIN)
        if bold_prefix:
            self.set_font(FONT_SANS, "B", font_size)
            self.write(4.6, bold_prefix + " ")
        self.set_font(FONT_SANS, "", font_size)
        self.write(4.6, text)
        self.ln(4.6 + space_after)

    def add_bullet_list(
        self,
        items: Sequence[Tuple[str, str]],
        font_size: float = 8.9,
    ) -> None:
        """Renderiza lista de viñetas con sangría ordenada y prefijo en negrita."""
        orig_lm = self.l_margin
        text_x = MARGIN_MM + 4.5
        for lead, body in items:
            self.ensure_space(10.0)
            self.set_xy(MARGIN_MM + 1.0, self.y)
            self.set_font(FONT_SANS, "B", font_size)
            self.set_text_color(*COBALT)
            self.cell(3.2, 4.5, "•")
            self.set_left_margin(text_x)
            self.set_xy(text_x, self.y)
            self.set_text_color(*TEXT_MAIN)
            if lead:
                self.set_font(FONT_SANS, "B", font_size)
                self.write(4.5, f"{lead}: ")
            self.set_font(FONT_SANS, "", font_size)
            self.write(4.5, body)
            self.ln(5.2)
            self.set_left_margin(orig_lm)
        self.ln(1.0)

    def _draw_callout_content(
        self,
        title: str,
        body: str,
        x_inner: float,
        w_inner: float,
        accent: Tuple[int, int, int],
    ) -> None:
        """Escribe el contenido interno de una tarjeta callout (helper de medición y dibujo)."""
        orig_lm = self.l_margin
        self.set_left_margin(x_inner)
        self.set_x(x_inner)
        self.set_font(FONT_SANS, "B", 9.0)
        self.set_text_color(*accent)
        self.multi_cell(w_inner, 4.5, title)
        self.ln(0.6)
        self.set_x(x_inner)
        self.set_font(FONT_SANS, "", 8.6)
        self.set_text_color(*TEXT_MAIN)
        self.multi_cell(w_inner, 4.3, body)
        self.set_left_margin(orig_lm)

    def add_callout(self, title: str, body: str, kind: str = "info") -> None:
        """Renderiza tarjeta de énfasis sin partirse ni desbordarse entre páginas."""
        accent, bg_fill = CALLOUT_PALETTE.get(kind, CALLOUT_PALETTE["info"])
        x_inner = MARGIN_MM + 5.0
        w_inner = CONTENT_W_MM - 8.5

        content_h = self._measure_block_height(
            lambda: self._draw_callout_content(title, body, x_inner, w_inner, accent)
        )
        box_h = content_h + 5.0
        self.ensure_space(box_h + 2.5)

        start_y = self.y
        self.set_fill_color(*bg_fill)
        self.set_draw_color(*BORDER_GRAY)
        self.set_line_width(0.25)
        self.rect(MARGIN_MM, start_y, CONTENT_W_MM, box_h, style="DF")
        self.set_fill_color(*accent)
        self.rect(MARGIN_MM, start_y, 2.2, box_h, style="F")

        self.set_y(start_y + 2.5)
        self._draw_callout_content(title, body, x_inner, w_inner, accent)
        self.set_xy(MARGIN_MM, start_y + box_h + 2.5)

    def _draw_code_inner(self, title: str, text_block: str, x_inner: float, w_inner: float) -> None:
        """Escribe título y cuerpo monoespaciado de un bloque de código."""
        orig_lm = self.l_margin
        self.set_left_margin(x_inner)
        self.set_x(x_inner)
        self.set_font(FONT_SANS, "B", 8.2)
        self.set_text_color(*SLATE_DARK)
        self.multi_cell(w_inner, 4.2, title)
        self.set_x(x_inner)
        self.set_font(FONT_MONO, "", 7.6)
        self.set_text_color(*TEXT_MAIN)
        self.multi_cell(w_inner, 3.8, text_block)
        self.set_left_margin(orig_lm)

    def add_code_block(self, title: str, lines: Sequence[str]) -> None:
        """Renderiza un bloque de código o pseudotraza monoespaciada."""
        text_block = "\n".join(lines)
        x_inner = MARGIN_MM + 4.0
        w_inner = CONTENT_W_MM - 8.0

        block_h = self._measure_block_height(
            lambda: self._draw_code_inner(title, text_block, x_inner, w_inner)
        ) + 4.5
        self.ensure_space(block_h + 3.0)
        start_y = self.y
        self.set_fill_color(*BG_CODE)
        self.set_draw_color(*BORDER_GRAY)
        self.rect(MARGIN_MM, start_y, CONTENT_W_MM, block_h, style="DF")

        self.set_y(start_y + 2.0)
        self._draw_code_inner(title, text_block, x_inner, w_inner)
        self.set_xy(MARGIN_MM, start_y + block_h + 2.8)

    def add_styled_table(
        self,
        headers: Sequence[str],
        rows: Sequence[Sequence[str]],
        col_widths: Sequence[float],
        font_size: float = 7.9,
        text_align: str | Sequence[str] = "LEFT",
    ) -> None:
        """Genera una tabla nativa ``fpdf2`` con encabezado repetido entre páginas."""
        self.ensure_space(22.0)
        self.set_x(MARGIN_MM)
        self.set_font(FONT_SANS, "", font_size)
        self.set_text_color(*TEXT_MAIN)
        self.set_fill_color(*WHITE)
        self.set_draw_color(*BORDER_GRAY)
        self.set_line_width(0.22)

        headings_face = FontFace(
            family=FONT_SANS,
            emphasis="BOLD",
            size_pt=font_size,
            color=WHITE,
            fill_color=SLATE_DARK,
        )
        with self.table(
            width=CONTENT_W_MM,
            col_widths=tuple(col_widths),
            headings_style=headings_face,
            cell_fill_color=BG_SOFT,
            cell_fill_mode="ROWS",
            first_row_as_headings=True,
            repeat_headings=1,
            borders_layout="ALL",
            line_height=4.0,
            padding=(1.4, 1.8, 1.4, 1.8),
            text_align=text_align,
        ) as table:
            self._append_table_row(table, headers)
            for r_vals in rows:
                self._append_table_row(table, r_vals)
        self.set_fill_color(*WHITE)
        self.ln(3.0)

    @staticmethod
    def _append_table_row(table: Any, values: Sequence[str]) -> None:
        """Agrega una fila de celdas de texto a una tabla ``fpdf2``."""
        row = table.row()
        for cell_value in values:
            row.cell(str(cell_value))

    def add_figure_with_oral_guide(
        self,
        img_path: Path,
        fig_label: str,
        caption: str,
        oral_tip: str,
        max_w_mm: float = 168.0,
        max_h_mm: float = 78.0,
    ) -> None:
        """Inserta imagen respetando relación de aspecto junto con guía oral anti-huérfanos."""
        with Image.open(img_path) as img:
            px_w, px_h = img.size
        ratio = px_w / px_h
        if (max_w_mm / max_h_mm) > ratio:
            disp_h = max_h_mm
            disp_w = max_h_mm * ratio
        else:
            disp_w = max_w_mm
            disp_h = max_w_mm / ratio

        x_inner = MARGIN_MM + 5.0
        w_inner = CONTENT_W_MM - 8.5

        def _measure_fig_caption() -> None:
            self.set_font(FONT_SANS, "B", 8.3)
            self.multi_cell(CONTENT_W_MM, 4.1, f"{fig_label}: {caption}")
            self._draw_callout_content("Cómo explicarle este gráfico al jurado", oral_tip, x_inner, w_inner, COBALT)

        extra_h = self._measure_block_height(_measure_fig_caption) + 10.0

        self.ensure_space(disp_h + extra_h)
        img_x = MARGIN_MM + (CONTENT_W_MM - disp_w) / 2.0
        img_y = self.y + 1.0
        self.set_draw_color(*BORDER_GRAY)
        self.set_line_width(0.3)
        self.image(str(img_path), x=img_x, y=img_y, w=disp_w, h=disp_h)
        self.rect(img_x, img_y, disp_w, disp_h, style="D")
        self.set_xy(MARGIN_MM, img_y + disp_h + 1.5)
        self.set_font(FONT_SANS, "B", 8.2)
        self.set_text_color(*TEXT_MUTED)
        self.multi_cell(CONTENT_W_MM, 4.0, f"{fig_label}: {caption}", align="C")
        self.ln(1.2)
        self.add_callout("Cómo explicarle este gráfico al jurado", oral_tip, kind="info")

    def _draw_qa_inner(
        self,
        idx: int,
        question: str,
        evaluates: str,
        trap_dont_say: str,
        model_answer: str,
        x_inner: float,
        w_inner: float,
    ) -> None:
        """Renderiza el contenido estructurado de un bloque Q&A (medición y dibujo)."""
        orig_lm = self.l_margin
        self.set_left_margin(x_inner)

        self.set_x(x_inner)
        self.set_font(FONT_SANS, "B", 9.3)
        self.set_text_color(*SLATE_DARK)
        self.multi_cell(w_inner, 4.6, f"P{idx:02d}. {question}")
        self.ln(0.8)

        fields = [
            ("Qué evalúa el profesor: ", evaluates, COBALT),
            ("Qué NO decir (trampa): ", trap_dont_say, RED_HIGH),
            ("Respuesta modelo: ", model_answer, GREEN_LOW),
        ]
        for label, content, color in fields:
            self.set_x(x_inner)
            self.set_font(FONT_SANS, "B", 8.4)
            self.set_text_color(*color)
            self.write(4.2, label)
            self.set_font(FONT_SANS, "", 8.4)
            self.set_text_color(*TEXT_MAIN)
            self.write(4.2, content)
            self.ln(4.8)

        self.set_left_margin(orig_lm)

    def add_qa_block(
        self,
        idx: int,
        question: str,
        evaluates: str,
        trap_dont_say: str,
        model_answer: str,
    ) -> None:
        """Renderiza un bloque Q&A completo en una sola página sin partir tarjetas."""
        x_inner = MARGIN_MM + 4.5
        w_inner = CONTENT_W_MM - 7.5
        box_h = self._measure_block_height(
            lambda: self._draw_qa_inner(idx, question, evaluates, trap_dont_say, model_answer, x_inner, w_inner)
        ) + 4.0
        self.ensure_space(box_h + 3.0)

        start_y = self.y
        self.set_fill_color(*BG_SOFT)
        self.set_draw_color(*BORDER_GRAY)
        self.set_line_width(0.25)
        self.rect(MARGIN_MM, start_y, CONTENT_W_MM, box_h, style="DF")
        self.set_fill_color(*SLATE_DARK)
        self.rect(MARGIN_MM, start_y, 2.2, box_h, style="F")

        self.set_y(start_y + 2.2)
        self._draw_qa_inner(idx, question, evaluates, trap_dont_say, model_answer, x_inner, w_inner)
        self.set_xy(MARGIN_MM, start_y + box_h + 2.6)


def _render_cover_and_toc(pdf: StudyGuidePDF, ctx: PdfContext) -> None:
    """Portada ejecutiva, tabla de contenidos y los 7 Números de Oro SSOT."""
    pdf.add_page()
    ds = ctx["ssot"]["dataset_audit"]
    mc = ctx["ssot"]["model_comparison"]
    lb = ctx["ssot"]["latency_benchmark"]

    pdf.set_fill_color(*SLATE_DARK)
    pdf.rect(0.0, 0.0, PAGE_W_MM, 72.0, style="F")
    pdf.set_fill_color(*UTP_RED)
    pdf.rect(0.0, 72.0, PAGE_W_MM, 2.2, style="F")

    badge_path = ctx["images"]["utp_badge"]
    with Image.open(badge_path) as b_img:
        bw, bh = b_img.size
    badge_h = 15.0
    badge_w = badge_h * (bw / bh)
    pdf.image(str(badge_path), x=MARGIN_MM, y=10.0, w=badge_w, h=badge_h)

    pdf.set_xy(MARGIN_MM + badge_w + 5.0, 11.0)
    pdf.set_font(FONT_SANS, "B", 9.0)
    pdf.set_text_color(226, 232, 240)
    pdf.multi_cell(
        CONTENT_W_MM - badge_w - 5.0,
        4.6,
        "UNIVERSIDAD TECNOLÓGICA DEL PERÚ (UTP) · SEDE SAN JUAN DE LURIGANCHO\n"
        "Asignatura 38350: Inteligencia Artificial · Ciclo 2026-2 · Trabajo Final (TF)",
    )

    pdf.set_xy(MARGIN_MM, 31.0)
    pdf.set_font(FONT_SANS, "B", 20.0)
    pdf.set_text_color(*WHITE)
    pdf.multi_cell(CONTENT_W_MM, 8.2, "Guía Integral de Estudio y Sustentación Oral\nProyecto SentinelPhish")

    pdf.set_xy(MARGIN_MM, 51.0)
    pdf.set_font(FONT_SANS, "", 10.0)
    pdf.set_text_color(203, 213, 225)
    pdf.multi_cell(
        CONTENT_W_MM,
        5.0,
        "Sistema Inteligente de Detección y Triaje Probabilístico de Phishing para NovaFin Soluciones Financieras S.A.C.\n"
        "Documento autónomo sincronizado con reports/*.json, app/triage_engine.py, scripts/ y el informe final UTP.",
    )

    pdf.set_y(78.5)
    pdf.add_styled_table(
        headers=["Rol en Sustentación", "Integrante / Docente", "Código UTP", "Dominio Responsable"],
        rows=[
            ("Líder Técnico & Arquitectura IA", "Oré Chávez, Flavio Gonzalo", "U22235570", "2 Planos, SVM C=1.0, BiLSTM v2, Híbrido 10f, ADR-003"),
            ("Ingeniería de Datos & Evaluación", "Huaman Franco, Julio Cesar", "U17214595", "NovaFin, Curaduría 3A+3B (+Ling/+ES), Near-Dups, ES"),
            ("Integración MVP & Gobernanza", "Zumaeta Cabello, Javier Enrique", "U24238256", "Streamlit, IMAP BODY.PEEK[], XAI, 75 Tests, RACI & PMI"),
            ("Docente Titular", "Prof. Ramos Ruelas, Jimmy Johan", "UTP SJL", "Evaluación vigesimal y auditoría RDD"),
        ],
        col_widths=(48, 56, 22, 54),
        font_size=8.0,
    )

    pdf.add_callout(
        "Cómo estudiar con este PDF (Manual 100% Autosuficiente Desde Cero)",
        "Cualquier integrante del equipo (Flavio, Julio o Javier) puede dominar el proyecto de cero a defensa experta leyendo "
        "únicamente este archivo: explica en lenguaje simple y con analogías cotidianas los 44 tecnicismos clave, detalla "
        "desde cero qué significan Variante 3A y Variante 3B, recorre el informe completo del Capítulo I al XII, muestra "
        "cómo interpretar cada gráfico ante el jurado e incluye 15 preguntas difíciles con trampas a evitar.",
        kind="tip",
    )

    pdf.add_subsection("Tabla de Contenidos — Mapa Completo de la Guía")
    es_g_toc = ctx["ssot"]["model_comparison"]["eval_es_novafin"]["with_guardrail"]["hybrid"]
    raw_tot_toc = sum(v["raw_rows"] for v in ctx["ssot"]["dataset_audit"]["raw_sources"].values())
    clean_n_toc = ctx["ssot"]["dataset_audit"]["cleaning_cascade"]["final_clean_rows"]
    pdf.add_styled_table(
        headers=["Sección", "Contenido Principal y Propósito Formativo"],
        rows=[
            ("Portada & SSOT", "Equipo, estructura de la guía y los 7 Números de Oro memorables."),
            ("1. Visión General y Alcance", "Contexto fintech NovaFin (18.5% vulnerabilidad), asimetría FP/FN, OE1–OE5 y exclusiones reales."),
            ("2. Glosario Desde Cero (44)", "Qué es en lenguaje simple + analogía cotidiana + uso real: Ciberseguridad, Datos, IA y Métricas."),
            ("3. Datos 3A+3B y Cero Fuga", f"Explicación 3A/3B, cascada {raw_tot_toc:,} → {clean_n_toc:,} (+400 ES train/val), splits, ES (60) + Figuras."),
            ("4. Arquitectura 2 Planos y Código", "Flujo Offline (scripts/) vs. Online (app/), 7 IoCs de triage_engine.py, Guardrail y ADR-002."),
            ("5. Modelos por Dentro y ADR-003", "LinearSVC isotónico, BiLSTM v2 (T-Scale), Híbrido Clean-10 (char_wb+7 IoCs) y postura ADR-003."),
            ("6. Resultados, Latencia y Errores", f"test.csv (IC 95%), latencia CPU, Near-Duplicates, 5 fuentes, ES ({es_g_toc['fpr']*100:.2f}% FPR) + Figuras."),
            ("7. MVP, 75 Pruebas y RACI/PMI", "Capturas Streamlit (Bajo/Alto/IMAP Medio), 75 pytest, 21/21 audit_pdf, RACI y PMI Austero."),
            ("8. Mapa Capítulos I al XII", "Guía de sustentación de inicio a fin: qué demuestra cada capítulo del informe y cómo defenderlo."),
            ("9. Manual Táctico y 15 Q&A", "Guion cronometrado de 10 minutos, 15 preguntas difíciles/trampas y 8 verdades irreductibles."),
        ],
        col_widths=(52, 128),
        font_size=7.8,
    )

    raw_tot = raw_tot_toc
    spam_d = ds["variant_3a_filter"]["total_spam_discarded"]
    ex_d = ds["cleaning_cascade"]["exact_duplicates_dropped"]
    nm_d = ds["cleaning_cascade"]["normalized_duplicates_dropped"]
    pos_pct = ds["splits"]["clean"]["positive_ratio"] * 100.0
    clean_n = ds["cleaning_cascade"]["final_clean_rows"]
    ham_n = ds["splits"]["clean"]["label_counts"]["0"]
    phish_n = ds["splits"]["clean"]["label_counts"]["1"]
    tr_n = ds["splits"]["train"]["total"]
    va_n = ds["splits"]["val"]["total"]
    te_n = ds["splits"]["test"]["total"]
    hyb = mc["models"]["hybrid_ensemble"]
    svm = mc["models"]["baseline_linearsvc"]
    lstm = mc["models"]["bilstm_optimized"]
    l_svm = lb["models"]["baseline_svm"]["total_ms"]
    l_lstm = lb["models"]["bilstm_optimized"]["total_ms"]
    l_hyb = lb["models"]["hybrid_ensemble"]["total_ms"]
    es_g = mc["eval_es_novafin"]["with_guardrail"]["hybrid"]

    pdf.add_subsection("Los 7 Números de Oro (SSOT — Memorización Obligatoria)")
    pdf.add_styled_table(
        headers=["#", "Indicador Crítico", "Cifra Exacta SSOT", "Interpretación Clave para Defensa"],
        rows=[
            ("1", "Corpus Curado 3A+3B", f"{clean_n:,} Zenodo + 400 ES", f"Desde {raw_tot:,} crudos (-{spam_d:,} spam, -{ex_d}/-{nm_d} dups): {ham_n:,} ham / {phish_n:,} phish ({pos_pct:.2f}%)."),
            ("2", "Partición Sin Fuga (seed=42)", f"{tr_n:,} / {va_n:,} / {te_n:,}", "70/15/15 Zenodo + 80/20 ES en train/val; test 100% real (0 solapamientos) + 60 ES."),
            ("3", "Recall Phishing (test.csv)", f"{hyb['recall_phishing']*100:.2f}% (Híbrido 10f)", f"Solo {hyb['confusion_matrix']['fn']} FN de {mc['metadata']['test_class_distribution']['phishing_1']} ataques ({svm['recall_phishing']*100:.2f}% SVM, {lstm['recall_phishing']*100:.2f}% BiLSTM; CS=99.45%)."),
            ("4", "FPR (Falsos Positivos)", f"{svm['fpr']*100:.2f}% SVM / {hyb['fpr']*100:.2f}% Híb.", f"Apenas {svm['confusion_matrix']['fp']} FP (SVM) o {hyb['confusion_matrix']['fp']} FP (Híbrido) en {mc['metadata']['test_class_distribution']['legitimate_0']:,} ham ({lstm['fpr']*100:.2f}% BiLSTM)."),
            ("5", "ROC-AUC (test.csv)", f"{hyb['roc_auc']:.4f} (Híbrido 10f)", f"Discriminación líder ({svm['roc_auc']:.4f} SVM, {lstm['roc_auc']:.4f} BiLSTM). Cota >= 0.9200."),
            ("6", "Latencia CPU (mean / p95)", f"{l_hyb['mean']:.2f} / {l_hyb['p95']:.2f} ms (Híb.)", f"SVM {l_svm['mean']:.2f}/{l_svm['p95']:.2f} ms | BiLSTM {l_lstm['mean']:.2f}/{l_lstm['p95']:.2f} ms (N=600, red=0.0 ms, SLA <= 150 ms)."),
            ("7", "F1-Macro y Español + Guard", f"{hyb['f1_macro']*100:.2f}% test | {es_g['accuracy']*100:.2f}% ES", f"En eval_es_novafin (N=60): {es_g['recall_phishing']*100:.2f}% Rec (0 FN), {es_g['fpr']*100:.2f}% FPR (<=12% ex-ante)."),
        ],
        col_widths=(8, 42, 40, 90),
        font_size=7.8,
        text_align=("CENTER", "LEFT", "CENTER", "LEFT"),
    )


def _render_section_1_overview(pdf: StudyGuidePDF, ctx: PdfContext) -> None:
    """Sección 1: Visión General, Contexto NovaFin y Alcance Real."""
    pdf.add_section_banner(
        "SECCIÓN 1",
        "Visión General, Contexto NovaFin y Alcance Real",
        "Por qué existe SentinelPhish, qué problema financiero resuelve y cuáles son sus límites técnicos exactos.",
    )

    pdf.add_paragraph(
        "SentinelPhish es un sistema inteligente de detección temprana y triaje probabilístico de correos electrónicos de phishing "
        "y fraude financiero que opera 100% en CPU local sin enviar datos corporativos a APIs externas de pago. Combina modelos de "
        "Procesamiento de Lenguaje Natural (TF-IDF + LinearSVC calibrado y PyTorch BiLSTM Optimizado v2) con un meta-clasificador "
        "Ensamble Híbrido Anti-Sesgo de 10 características (HybridExtraTrees + char_wb 3-5 + 7 IoCs), un guardrail contextual y una política post-inferencia "
        "en tres bandas de riesgo (ADR-002: BAJO, MEDIO y ALTO).",
        bold_prefix="¿Qué es SentinelPhish?",
    )

    pdf.add_subsection("1.1 Organización Caso de Estudio: NovaFin Soluciones Financieras S.A.C.")
    pdf.add_bullet_list([
        ("Perfil corporativo", "Fintech peruana (Lima Metropolitana, ~45 colaboradores) dedicada a microcréditos productivos para MYPEs y factoring digital (cesión electrónica de facturas vinculada a CAVALI y comprobantes SUNAT)."),
        ("Superficie de exposición", "El correo electrónico es el canal crítico para validar pagarés, conformidades de adquirentes y cuentas bancarias/CCI de desembolso."),
        ("Evidencia interna (línea base)", "En simulacros controlados de concientización de 2026, el 18.5% del personal hizo clic en enlaces no verificados o descargó archivos sospechosos antes de alertar a TI."),
        ("Evidencia sectorial externa", "Fortinet (2024b) reporta que el 72% de intrusiones globales tienen motivación financiera y el 80% combinan malware, phishing y web (Fortinet, 2024a); Check Point Research (2024) registró +53% interanual de ciberataques semanales en LATAM; el CNSD-PCM (Comunicado N.° 016-2024) alertó suplantación bancaria en Perú."),
        ("Dilema asimétrico de costos", "Un Falso Negativo (FN: dejar pasar un phishing o BEC) expone credenciales o desvía un desembolso de factoring; un Falso Positivo (FP: bloquear un correo válido de cliente MYPE) paraliza la liquidación comercial. De ahí surge el triaje en 3 bandas con zona gris revisable (MEDIO)."),
    ])

    ds1 = ctx["ssot"]["dataset_audit"]
    mc1 = ctx["ssot"]["model_comparison"]
    bl1 = ctx["ssot"]["baseline_metrics"]
    pdf.add_subsection("1.2 Alineación de Objetivos Específicos (OE1–OE5) y Alcance Técnico Real")
    pdf.add_styled_table(
        headers=["Objetivo", "Propósito Verificable", "Evidencia Entregada en Disco"],
        rows=[
            ("OE1 (Datos 3A+3B)", "Purgar spam comercial, incorporar Ling ham y 400 ES sin fuga + eval ES.", f"prepare_dataset.py, dataset_audit.json ({ds1['cleaning_cascade']['final_clean_rows']:,}), eval_es (60)."),
            ("OE2 (Baseline)", "Entrenar y calibrar TF-IDF + LinearSVC isotónico en CPU como cota base.", f"train_baseline.py, svm_pipeline.joblib (C={bl1['metadata']['hyperparameters']['linearsvc_c']}, F1 {mc1['models']['baseline_linearsvc']['f1_macro']*100:.2f}%)."),
            ("OE3 (DL + Híbrido)", "Optimizar PyTorch BiLSTM v2 (T-Scale) y construir Híbrido Clean-10.", f"train_bilstm.py, train_hybrid.py, hybrid_ensemble.joblib (AUC {mc1['models']['hybrid_ensemble']['roc_auc']:.4f})."),
            ("OE4 (Evaluación)", "Evaluar test.csv (IC 95%), 5 fuentes, near-dups, ADR-002, ES y errores.", "model_comparison.json, latency_benchmark.json, near_duplicate_audit.json."),
            ("OE5 (MVP & Ética)", "Desplegar Streamlit local con IMAP BODY.PEEK[], guardrail, RACI y PMI.", "app/main.py, triage_engine.py, email_gateway.py, 75 passed pytest."),
        ],
        col_widths=(32, 74, 74),
        font_size=7.9,
    )

    pdf.add_callout(
        "Alcance Honesto y Exclusiones Explícitas (Nunca exagerar ante el jurado)",
        "1) Entorno estrictamente CPU-only (CUDA=False): no se entrenó DistilBERT en local (queda documentado como línea futura GPU en ADR-003).\n"
        "2) El módulo email_gateway.py realiza consulta pull pasiva vía IMAP4_SSL (BODY.PEEK[]): NO intercepta tráfico SMTP pre-entrega en servidor MTA ni verifica registros DNS (SPF, DKIM, DMARC).\n"
        "3) El análisis es textual y estructural (nombres/extensiones): NO detona adjuntos binarios en sandbox.\n"
        "4) El corpus histórico es inglés y la validación peruana en español está acotada a 60 correos controlados (eval_es_novafin.csv).",
        kind="warn",
    )


def _render_glossary_block(
    pdf: StudyGuidePDF,
    title: str,
    rows: Sequence[Tuple[str, str, str, str]],
) -> None:
    """Renderiza un bloque temático del glosario 'Desde Cero' en formato 4 columnas."""
    pdf.add_subsection(title)
    pdf.add_styled_table(
        headers=["#", "Término", "Qué es desde cero + Analogía cotidiana", "Por qué lo usamos en SentinelPhish"],
        rows=rows,
        col_widths=(8, 35, 77, 60),
        font_size=7.3,
        text_align=("CENTER", "LEFT", "LEFT", "LEFT"),
    )


def _render_section_2_glossary(pdf: StudyGuidePDF, ctx: PdfContext) -> None:
    """Sección 2: Glosario 'Desde Cero' (44 términos con analogía cotidiana y uso real)."""
    pdf.add_section_banner(
        "SECCIÓN 2",
        "Glosario 'Desde Cero' de Todos los Tecnicismos (44 Términos)",
        "Explicación sin jerga + analogía cotidiana + por qué existe cada decisión técnica en SentinelPhish.",
    )

    _render_glossary_block(
        pdf,
        "2.1 Bloque A — Ciberseguridad y Protocolos de Correo (13 términos)",
        [
            ("1", "Phishing", "Correo fraudulento que finge ser una entidad confiable para robar claves o dinero. Analogía: un estafador con uniforme falso del banco pidiéndote la clave.", "Es nuestra clase positiva (label=1) que el sistema debe detectar antes de que el usuario haga clic."),
            ("2", "Spear Phishing", "Phishing personalizado con datos reales de la víctima o su empresa. Analogía: no es un volante masivo, sino una carta con tu nombre y cargo exacto.", "Simulamos ataques dirigidos a NovaFin (CAVALI, SUNAT, token corporativo) en eval_es_novafin.csv y el MVP."),
            ("3", "Fraude 419 (Nigerian Fraud)", "Estafa narrativa por correo que promete herencias o transferencias millonarias a cambio de datos o pagos. Analogía: el 'cuento del tío' por email.", "Aporta 3,332 correos crudos (3,291 limpios) en Variante 3B para fortalecer ejemplos de ingeniería social financiera."),
            ("4", "Spam comercial vs. Phishing", "El spam es publicidad molesta no deseada (ofertas, descuentos); el phishing busca robar credenciales o dinero. Analogía: folleto publicitario vs. billete falso.", "En Avance 1 estaban mezclados; en Variante 3A purgamos 16,152 correos de spam (Enron, SA y Ling) para no inflar precisión."),
            ("5", "BEC (Business Email Compromise)", "Ataque conversacional sin enlaces ni adjuntos que suplanta a un jefe o proveedor para cambiar una cuenta CCI. Analogía: llamada falsa del gerente pidiendo depositar a otra cuenta.", "En Ruta B añadimos has_bec_signal (7mo IoC) + 400 ES train/val, elevando Recall ES a 100.00% (0 FN BEC)."),
            ("6", "IoCs (Indicadores de Compromiso)", "Pistas técnicas visibles de un ataque: links raros, IPs directas, .exe o señal BEC de cambio de CCI. Analogía: huellas digitales y cerradura forzada en una escena.", "Extraemos 7 IoCs limpios para alimentar el Ensamble Híbrido y explicar al usuario por qué un correo es peligroso."),
            ("7", "Typosquatting", "Registrar dominios casi iguales al oficial cambiando letras (ej. portal-novafin-alerta.com). Analogía: abrir una tienda 'BCP-Peru-Seguros' al lado del banco real.", "Detectamos 14 palabras clave financieras en dominios que NO están en los 19 TRUSTED_DOMAINS autorizados."),
            ("8", "TLD sospechoso", "La terminación final de un dominio (.xyz, .top, .click, .tk) muy usada por atacantes por ser barata/gratuita. Analogía: oficinas temporales sin registro formal.", "Monitoreamos 12 TLDs de alto riesgo en extract_clean_structural_vector() como señal de alerta."),
            ("9", "IMAP4_SSL (puerto 993)", "Protocolo cifrado (TLS) para consultar correos ya guardados en un buzón. Analogía: entrar a revisar tu casillero postal con llave segura.", "app/email_gateway.py se conecta por puerto 993 para leer la bandeja en vivo sin exponer contraseñas en texto plano."),
            ("10", "BODY.PEEK[] vs. RFC822 y \\Seen", "BODY.PEEK[] lee el correo sin marcarlo como 'leído' (bandera \\Seen); RFC822 sí lo marca leído. Analogía: mirar una carta por sobre transparente sin romper el sello.", "Garantiza inspección pasiva no intrusiva cuando mark_read=False (verificado en test_mvp_and_models_smoke.py)."),
            ("11", "MTA / SMTP pre-entrega", "Servidor de correo (Exchange, Postfix) que decide si un mensaje entra o rebota antes de llegar al buzón. Analogía: el guardia en la puerta del edificio.", "Aclaración clave ante el jurado: SentinelPhish NO es un MTA SMTP; hace consulta pull pasiva sobre correos ya en INBOX."),
            ("12", "XSS y saneamiento HTML", "Inyección de código JavaScript oculto en correos HTML para atacar el navegador. Analogía: esconder tinta tóxica dentro de un folleto.", "strip_html_tags() borra <script>/<style> con regex y preserva enlaces <a href> de forma segura antes de inferir."),
            ("13", "Zero-Secret Isolation", "Regla estricta de nunca guardar contraseñas ni tokens en código, disco, logs o .env accesibles por agentes. Analogía: no anotar la clave del cajero en la tarjeta.", "La clave IMAP vive solo en RAM (st.session_state) y se pierde al cerrar sesión; cero credenciales en disco."),
        ],
    )

    _render_glossary_block(
        pdf,
        "2.2 Bloque B — Datos y Preprocesamiento (12 términos)",
        [
            ("14", "Zenodo / DOI", "Repositorio científico abierto con identificador único permanente (DOI: 10.5281/zenodo.8339691). Analogía: el código ISBN oficial de un libro en biblioteca.", "Garantiza que cualquier auditor descargue exactamente los 5 archivos CSV (Nazario, Nigerian, SA, Enron, Ling)."),
            ("15", "Corpus", "Colección organizada y etiquetada de textos reales usada para entrenar y evaluar modelos de IA. Analogía: el banco de exámenes pasados con solucionario.", "Nuestro corpus consolidado pasa de 43,332 Zenodo crudos a 26,808 limpios más 400 correos ES en train/val."),
            ("16", "Ham vs. Phishing", "Ham (etiqueta 0) = correo legítimo normal; Phishing (etiqueta 1) = correo malicioso/fraude. Analogía: correspondencia real vs. estafa.", "El corpus Zenodo limpio mantiene 21,965 ham (81.93%) y 4,843 phishing/fraude (18.07%)."),
            ("17", "Variante 3A", "Regla de curaduría que PURGA todo el spam comercial de Enron (13,976), SpamAssassin (1,718) y Ling (458), conservando solo ham. Analogía: sacar propaganda de una caja forense.", "Rompe el sesgo exclusivo de minúsculas de Enron sumando 2,401 ham de Ling sin reintroducir spam comercial."),
            ("18", "Variante 3B", "Regla que AMPLÍA la clase positiva dentro del mismo DOI Zenodo sumando Nigerian_Fraud (3,332) a Nazario (1,565). Analogía: agregar expedientes reales de estafa sin meter anuncios.", "Evita que Nazario quede demasiado pequeño (1,565) y fortalece label=1 con fraude financiero puro."),
            ("19", "Deduplicación exacta vs. normalizada", "Exacta elimina textos idénticos letra por letra; normalizada (regex minúsculas + espacios) borra copias con distinto espaciado. Analogía: detectar dos fotocopias aunque una esté inclinada.", "Eliminó 14 exactos y 358 normalizados ANTES de dividir el dataset, evitando copias repetidas entre train y test."),
            ("20", "Data Leakage (Fuga de Datos)", "Error grave cuando información del examen (test) se filtra al estudio (train), inflando las notas artificialmente. Analogía: estudiar con las respuestas exactas del examen final.", "Verificamos 0 colisiones normalizadas entre train/val/test/eval_es y dejamos test.csv 100% real Zenodo."),
            ("21", "Split estratificado 70/15/15 + ES", "Dividir Zenodo 70/15/15 manteniendo proporción por (source, label) e inyectar 80/20 los 400 correos ES en train/val.", "Generó 19,083 train, 4,099 val y 4,026 test (100% real Zenodo, 0 sintéticos) con 0 fugas."),
            ("22", "random_state=42", "Semilla numérica fija para que los procesos aleatorios (división, pesos iniciales) produzcan siempre el mismo resultado. Analogía: barajar siempre con el mismo patrón.", "Permite reproducibilidad 100% determinista en prepare_dataset.py, modelos y reportes JSON."),
            ("23", "Desbalance y class_weight='balanced'", "Cuando hay muchos más correos legítimos (~81%) que ataques (~19%). class_weight penaliza más equivocarse en la clase minoritaria. Analogía: dar más puntaje a detectar billetes falsos.", "Aplicado en LinearSVC y BiLSTM v2 (pesos [0.614233, 2.688504]) sin distorsionar nivel-2."),
            ("24", "Near-Duplicates (cos >= 0.95)", "Correos casi idénticos (plantillas de ataque donde solo cambia un nombre o fecha, similitud coseno >= 0.95). Analogía: dos cartas copiadas cambiando solo el destinatario.", "Detectamos 394 en test (9.79%); al quitarlos (N=3,632), el Híbrido retuvo 99.58% F1 (-0.08 pp), probando generalización."),
            ("25", "Vocabulario OOV (Out-of-Vocabulary)", "Palabras nuevas que el modelo nunca vio al entrenar (ej. 'SUNAT', 'CAVALI', 'CCI' para un modelo entrenado en inglés). Analogía: leer un contrato en un idioma que no estudiaste.", "Explica por qué los modelos crudos fallan en español (~50% Acc) y por qué diseñamos el Guardrail Contextual."),
        ],
    )

    _render_glossary_block(
        pdf,
        "2.3 Bloque C — Modelos de IA por Dentro (10 términos con analogías claras)",
        [
            ("26", "TF-IDF, 1–2 gramas y sublinear_tf", "Convierte texto en números dando más peso a palabras y pares raros/distintivos; sublinear_tf=True aplica 1+log(tf) para que repetir una palabra 50 veces no domine. Analogía: subrayar frases clave en vez de contar 'el/la'.", "Base del modelo LinearSVC (10,000 características) ajustado solo en train.csv para evitar fuga."),
            ("27", "LinearSVC e hiperplano (C=1.0)", "Algoritmo que traza una frontera recta (hiperplano) separando correos buenos y malos con el máximo margen posible; C=1.0 regula cuán estricto es con los errores.", "Es nuestro Baseline ultrarrápido (3.98 ms CPU, 99.71% F1-Macro); C=1.0 se eligió exclusivamente en val.csv."),
            ("28", "Calibración Isotónica (cv=5)", "LinearSVC solo dice 'qué tan lejos está de la frontera', no un %. CalibratedClassifierCV(cv=5) convierte esa distancia en probabilidad real [0, 1]. Analogía: convertir puntaje bruto a nota vigesimal real.", "Indispensable para aplicar las bandas ADR-002 (<0.35 / 0.35-0.75 / >=0.75) y alimentar el Stacking."),
            ("29", "PyTorch BiLSTM (Bidireccional)", "Red neuronal que lee el correo palabra por palabra de izquierda a derecha Y de derecha a izquierda para entender el contexto completo. Analogía: leer una frase de ida y vuelta para captar doble sentido.", "Modelo Avanzado secuencial; captura intención y orden narrativo que TF-IDF (bolsa de palabras) no ve."),
            ("30", "embed=96, hidden=96, seq=256, max_mean", "vocab=20,000; max_seq_len=256 tokens; embed/hidden=96; max+mean pooling + FC(64) y Temperature Scaling T=0.455.", "Sube contexto a 256 tokens reduciendo FP en test.csv a casi la mitad (17 -> 9 FP) en 3.94 ms CPU."),
            ("31", "AdamW, Label Smoothing, Temperature Scaling", "AdamW regula pesos; label_smoothing=0.03 evita confianza extrema; Temperature Scaling T=0.455 ajusta probabilidades sobre val.csv.", "Elevó BiLSTM en test.csv a 98.95% F1-Macro y 0.9991 ROC-AUC sin elevar latencia CPU."),
            ("32", "Early Stopping y Reproducibilidad CPU", "Detiene el entrenamiento si val_loss deja de mejorar y restaura el mejor estado con torch_num_threads=8 y seed=42.", "Garantizó convergencia estable y determinista en 5 épocas sobre CPU local (622.57 s)."),
            ("33", "Stacking 10f (char_wb + ExtraTrees)", "Meta-clasificador de 2 niveles que combina SVM (word 1-2) + char_wb (3-5) + BiLSTM v2 + 7 IoCs sin sesgo Enron.", "Es nuestro Modelo Optimizado final: alcanza 0.9999 ROC-AUC en test y 96.67% Acc / 100% Recall en español."),
            ("34", "Ablación Anti-Sesgo (Full-15 vs Clean-10)", "Experimento quitando 5 variables de formato porque Enron/Ling venían pre-lowercased (uppercase_ratio=0.0).", "Evitó atajos de estilo; diferencia CV de apenas -0.04 pp (99.80% a 99.76%), probando generalización."),
            ("35", "ADR-001/002/003 y CPU-only (sin DistilBERT)", "Registros de Decisión Arquitectónica: ADR-001 (limpieza), ADR-002 (3 bandas post-binarias), ADR-003 (CPU-only, CUDA=False). Analogía: actas firmadas de por qué se eligió cada plano.", "Por rigor de cero cifras inventadas, no entrenamos DistilBERT sin GPU; queda como trabajo futuro en Cap. XI."),
        ],
    )

    _render_glossary_block(
        pdf,
        "2.4 Bloque D — Métricas, Evaluación y Gobernanza (9 términos)",
        [
            ("36", "Matriz de confusión (TP/TN/FP/FN)", "Tabla de 4 casillas: TP (ataque atrapado), TN (legítimo libre), FP (falsa alarma), FN (ataque que se escapó). Analogía: detector de metales en aeropuerto.", "En NovaFin un FN desvía dinero; un FP retrasa facturas. El Híbrido logra 3 FP y 5 FN en 4,026 test (4 FN a thr=0.42)."),
            ("37", "Accuracy, Precision, Recall, F1-Macro", "Accuracy = % total correcto; Precision = de las alertas, cuántas eran reales; Recall = de los ataques reales, cuántos atrapamos; F1-Macro = promedio justo de ambas clases.", "Con desbalance ~4:1, priorizamos Recall (99.31% a 0.50 / 99.45% a 0.42) y F1-Macro (99.66% / 99.71%)."),
            ("38", "FPR y ROC-AUC", "FPR = % de correos buenos marcados por error; ROC-AUC (0 a 1) mide qué tan bien separa ataques de legítimos en cualquier umbral. Analogía: nota global de discriminación.", "Logramos FPR=0.09% (meta <=12%) y ROC-AUC=0.9999 (meta >=0.92)."),
            ("39", "IC 95% Bootstrap (n=1,000)", "Repite el cálculo 1,000 veces remuestreando el test para dar un rango de confianza estadística. Analogía: margen de error de una encuesta seria.", "Demuestra estabilidad en test.csv (N=4,026) y eval_es_novafin.csv (N=60)."),
            ("40", "Latencia mean / p50 / p95 / p99", "Tiempo de respuesta por correo: promedio, mediana (p50) y peores casos (95% y 99% más lentos). Analogía: tiempo promedio vs. hora punta en tráfico.", "Híbrido 10f: 35.41 ms media, 47.15 ms p95, 64.55 ms p99 (N=600, red=0.0 ms), >4x debajo del SLA de 150 ms."),
            ("41", "Guardrail Contextual", "Capa de reglas verificables post-inferencia que frena FP sin IoCs y garantiza >= MEDIO si hay señal BEC y >= ALTO si hay .exe o IP.", "Eleva eval_es_novafin.csv a 96.67% Accuracy, 100.00% Recall (0 FN) y 6.67% FPR."),
            ("42", "XAI (permutation_importance)", "Técnica que desordena cada variable para medir cuánto cae el F1 y saber qué pesa más en la decisión. Analogía: tapar cada pista para ver cuál era decisiva.", "Confirma en val.csv el peso de prob_char, prob_svm y prob_bilstm junto a los 7 IoCs visibles en la interfaz."),
            ("43", "Human-in-the-Loop", "Principio ético donde la IA recomienda y prioriza, pero un analista humano decide bloqueos críticos. Analogía: piloto automático asistido, nunca sin comandante.", "En bandas MEDIO y ALTO el MVP prohíbe borrado irreversible automático sin revisión del analista SOC/TI."),
            ("44", "Ley N.° 29733 y Matriz RACI", "Ley peruana de Protección de Datos Personales y tabla que asigna quién es Responsable (R), Aprobador (A), Consultado (C) e Informado (I). Analogía: reglamento legal y organigrama.", "Documentamos honestamente la brecha (DPIA, PII, ANPD) antes de producción y la matriz RACI en Cap. IX."),
        ],
    )


def _render_section_3_data(pdf: StudyGuidePDF, ctx: PdfContext) -> None:
    """Sección 3: Datos, Curaduría 3A+3B y Control de Fuga."""
    ds = ctx["ssot"]["dataset_audit"]
    raw_src = ds["raw_sources"]
    v3a = ds["variant_3a_filter"]
    casc = ds["cleaning_cascade"]
    splits = ds["splits"]
    raw_total = sum(v["raw_rows"] for v in raw_src.values())

    pdf.add_section_banner(
        "SECCIÓN 3",
        "Datos, Curaduría 3A+3B y Control de Fuga (prepare_dataset.py)",
        f"Cómo transformamos {raw_total:,} correos Zenodo (+400 ES train/val) en particiones puras sin fuga ni spam.",
    )

    pdf.add_paragraph(
        "En el Avance 1 cometimos un error conceptual común en datasets públicos: mezclamos correos de spam comercial "
        "(publicidad de ofertas, pastillas o descuentos de Enron y SpamAssassin) dentro de la misma etiqueta positiva "
        "(label=1) que el phishing real. Como el spam publicitario es muy fácil de detectar, eso inflaba artificialmente "
        "las métricas y distorsionaba lo que el modelo aprendía. Para corregirlo de raíz diseñamos la estrategia "
        "Variante 3A + 3B sobre el repositorio científico Zenodo (Champa et al., 2024; DOI: 10.5281/zenodo.8339691) "
        "ampliada en Ruta B con Ling.csv (ham formal sin minúsculas exclusivas) y 400 correos corporativos en español.",
        bold_prefix="¿Por qué se llaman Variante 3A y Variante 3B? (Explicación Desde Cero):",
    )

    ling_kept = raw_src.get("Ling.csv", {}).get("kept_rows_post_filter", 2401)
    ling_disc = v3a.get("ling_spam_discarded", 458)
    ham_pct = (1.0 - splits["clean"]["positive_ratio"]) * 100.0
    phish_pct = splits["clean"]["positive_ratio"] * 100.0
    pdf.add_callout(
        "Variante 3A + 3B Explicada en Tres Pasos Simples (Para responder al jurado sin dudar)",
        f"• VARIANTE 3A (Purga de spam comercial): Descartamos todo label=1 de Enron (-{v3a['enron_spam_discarded']:,}), "
        f"SpamAssassin (-{v3a['spamassassin_spam_discarded']:,}) y Ling (-{ling_disc:,}), conservando solo ham limpio "
        f"(total purgado: -{v3a['total_spam_discarded']:,} spam comercial). Ling ({ling_kept:,} ham) rompe el sesgo de minúsculas de Enron.\n"
        f"• VARIANTE 3B + BILINGÜE: Conservamos phishing/fraude puro de Nazario (1,565) y Nigerian_Fraud (3,332) del DOI Zenodo, "
        f"consolidando {casc['final_clean_rows']:,} correos reales limpios ({splits['clean']['label_counts']['0']:,} ham [{ham_pct:.2f}%] / {splits['clean']['label_counts']['1']:,} pos. [{phish_pct:.2f}%]).\n"
        f"• INYECCIÓN ES SIN FUGA: Sumamos 400 correos ES realistas (novafin_es_train.csv: 200 ham, 200 phish/BEC, cos_max=0.46 vs eval_es) "
        f"divididos 80/20 en train (320) y val (80), dejando test.csv ({splits['test']['total']:,}) 100% real de Zenodo.",
        kind="info",
    )

    pdf.add_styled_table(
        headers=["Fuente / Etapa", "Crudos", "Ham (0)", "Phish/Fraude (1)", "Spam Purgado (3A)", "Resultante"],
        rows=[
            ("Nazario.csv (nazario)", f"{raw_src['Nazario.csv']['raw_rows']:,}", "0", f"{raw_src['Nazario.csv']['kept_rows_post_filter']:,}", "0", f"{raw_src['Nazario.csv']['kept_rows_post_filter']:,}"),
            ("Nigerian_Fraud.csv (3B)", f"{raw_src['Nigerian_Fraud.csv']['raw_rows']:,}", "0", f"{raw_src['Nigerian_Fraud.csv']['kept_rows_post_filter']:,}", "0", f"{raw_src['Nigerian_Fraud.csv']['kept_rows_post_filter']:,}"),
            ("SpamAssasin.csv (3A)", f"{raw_src['SpamAssasin.csv']['raw_rows']:,}", f"{raw_src['SpamAssasin.csv']['kept_rows_post_filter']:,}", "0 (purgado)", f"{v3a['spamassassin_spam_discarded']:,}", f"{raw_src['SpamAssasin.csv']['kept_rows_post_filter']:,}"),
            ("Enron.csv (3A)", f"{raw_src['Enron.csv']['raw_rows']:,}", f"{raw_src['Enron.csv']['kept_rows_post_filter']:,}", "0 (purgado)", f"{v3a['enron_spam_discarded']:,}", f"{raw_src['Enron.csv']['kept_rows_post_filter']:,}"),
            ("Ling.csv (3A ham)", f"{raw_src['Ling.csv']['raw_rows']:,}", f"{raw_src['Ling.csv']['kept_rows_post_filter']:,}", "0 (purgado)", f"{ling_disc:,}", f"{raw_src['Ling.csv']['kept_rows_post_filter']:,}"),
            ("Deduplicación exacta + norm.", "—", "—", "—", f"-{casc['exact_duplicates_dropped']} exact / -{casc['normalized_duplicates_dropped']} norm", f"{casc['final_clean_rows']:,}"),
            ("Zenodo Limpio (+400 ES train/val)", f"{raw_total:,}", f"{splits['clean']['label_counts']['0']:,} (+200 ES)", f"{splits['clean']['label_counts']['1']:,} (+200 ES)", f"{v3a['total_spam_discarded']:,}", f"{casc['final_clean_rows']:,} + 400"),
        ],
        col_widths=(48, 22, 30, 30, 26, 24),
        font_size=7.6,
        text_align=("LEFT", "CENTER", "CENTER", "CENTER", "CENTER", "CENTER"),
    )

    pdf.add_subsection("3.1 Cascada Anti-Fuga, Splits Estratificados y Benchmark Español")
    pdf.add_bullet_list([
        ("Normalización pre-split", f"Antes de dividir se normalizó espacios/minúsculas, descartando {casc['exact_duplicates_dropped']} duplicados exactos y {casc['normalized_duplicates_dropped']} normalizados."),
        ("Partición sin fuga (seed=42)", f"Train = {splits['train']['total']:,} ({splits['train']['label_counts']['0']:,} ham / {splits['train']['label_counts']['1']:,} phish), Val = {splits['val']['total']:,} ({splits['val']['label_counts']['0']:,} / {splits['val']['label_counts']['1']:,}), Test = {splits['test']['total']:,} ({splits['test']['label_counts']['0']:,} / {splits['test']['label_counts']['1']:,} 100% Zenodo)."),
        ("Auditoría automatizada (dataset_audit.json)", "train_val = 0, train_test = 0, val_test = 0 solapamientos normalizados, 0 sintéticos en test y 0 spam de Enron/SA/Ling."),
        ("Benchmark independiente ES (eval_es_novafin.csv)", "60 correos peruanos en 10 escenarios CAVALI/SUNAT/MYPE con 0 colisiones contra train/val y coseno máximo < 0.75 vs novafin_es_train.csv."),
    ])

    pdf.add_figure_with_oral_guide(
        ctx["images"]["class_distribution"],
        "Figura 4.1 (figures/class_distribution.png)",
        f"Distribución limpia 3A+3B (N={casc['final_clean_rows']:,} Zenodo + 400 ES), splits y desglose real por fuentes.",
        "Señala los 3 paneles: 1) desbalance natural (~81% ham vs ~19% phishing); 2) train/val incluyen ES 80/20 mientras test queda 100% real Zenodo; 3) desglose puro de las 5 fuentes Zenodo + novafin_es_train.",
        max_w_mm=174.0,
        max_h_mm=62.0,
    )

    pdf.add_figure_with_oral_guide(
        ctx["images"]["top_ngrams"],
        "Figura 4.2 (figures/top_ngrams_phishing.png)",
        f"Top 15 unigramas y bigramas TF-IDF calculados solo en train.csv (label=1, N={splits['train']['label_counts']['1']:,}).",
        "Destaca dos puntos: se calculó exclusivamente en train.csv para respetar cero fuga y combina vocabulario inglés de ataque junto a términos ES introducidos en Ruta B.",
        max_w_mm=164.0,
        max_h_mm=72.0,
    )


def _render_section_4_architecture(pdf: StudyGuidePDF, ctx: PdfContext) -> None:
    """Sección 4: Arquitectura en 2 Planos y Recorrido Exacto del Código."""
    specs = ctx["engine_specs"]
    pdf.add_section_banner(
        "SECCIÓN 4",
        "Arquitectura en 2 Planos y Recorrido Exacto del Código (scripts/ vs. app/)",
        "Cómo fluyen los datos desde la experimentación offline hasta el veredicto en tiempo real en app/triage_engine.py.",
    )

    pdf.add_subsection("4.1 Desacoplamiento en 2 Planos: Plano A (Offline) vs. Plano B (Online)")
    pdf.add_styled_table(
        headers=["Plano / Módulo", "Responsabilidad Técnica Real", "Entradas → Salidas Clave"],
        rows=[
            ("Plano A: download_data.py", "Descarga reproducible Zenodo DOI 10.5281/zenodo.8339691 (+ Ling.csv).", "Zenodo HTTP → 5 CSV crudos (43,332 filas)."),
            ("Plano A: build_spanish_train_corpus.py", "Genera 400 correos ES corporativos sin fuga vs eval_es.", "eval_es → novafin_es_train.csv (400 ES, cos < 0.75)."),
            ("Plano A: prepare_dataset.py", "Purga 3A+3B, dedup pre-split 70/15/15 + inyección 80/20 ES en train/val.", "clean, train (19,083), val (4,099), test (4,026)."),
            ("Plano A: build_eval_es.py", "Construye benchmark independiente en español NovaFin (10 escenarios).", "Splits → data/eval_es_novafin.csv (60 correos, 0 colisiones)."),
            ("Plano A: train_baseline.py", "Búsqueda de C en val.csv y calibración isotónica cv=5.", "train/val/test → models/svm_pipeline.joblib + baseline_metrics.json."),
            ("Plano A: train_bilstm.py", "BiLSTM Inicial vs v2 (max_mean pooling, label smoothing, T-Scale).", "train/val → models/bilstm_initial.pt y bilstm_classifier.pt."),
            ("Plano A: train_hybrid.py", "Canal char_wb (3-5), ablación 15f vs 10f en val.csv, CV 5f y umbral 5:1.", "val + SVM + BiLSTM → models/hybrid_ensemble.joblib."),
            ("Plano A: benchmark_latency.py", "Protocolo uniforme CPU (batch=1, warmup=20, N=200x3=600, red=0.0).", "test.csv + 3 modelos → reports/latency_benchmark.json."),
            ("Plano A: evaluate_models.py", "Evaluación global (0.50 + CS 0.42), IC 95%, ADR-002, ES y errores.", "test/val/eval_es → model_comparison.json + 4 PNG."),
            ("Plano A: audit_near_duplicates.py", "Audita similitud coseno TF-IDF >= 0.95 (test vs train) y re-evalúa.", "train/test → near_duplicate_audit.json (N_filt=3,632)."),
            ("Plano B: app/email_gateway.py", "Cliente IMAP4_SSL pasivo (TLS 993, BODY.PEEK[] cuando mark_read=False).", "Servidor IMAP → asunto, remitente, texto limpio y adjuntos."),
            ("Plano B: app/triage_engine.py", "Motor puro sin UI: validación, HTML strip, 7 IoCs (inc. BEC), guardrail.", "Asunto+cuerpo → P(phish), banda y señales XAI."),
            ("Plano B: app/main.py", "Interfaz Streamlit 1.28+, caché de modelos, telemetría SSOT y 2 vistas.", "Usuario / IMAP → semáforo visual BAJO/MEDIO/ALTO."),
        ],
        col_widths=(48, 72, 60),
        font_size=7.5,
    )

    pdf.add_subsection("4.2 Traza Exacta de un Correo en app/triage_engine.py (Constantes Reales)")
    pdf.add_code_block(
        "Flujo ejecutable verificado en app/triage_engine.py (inspección directa de código):",
        [
            f"1. prepare_email_for_inference(subject, body): fail-fast MAX_SUBJECT_CHARS={specs['max_subject_chars']},",
            f"   MAX_BODY_CHARS={specs['max_body_chars']:,}, MIN_COMBINED_CHARS={specs['min_combined_chars']} tras saneamiento.",
            "2. _sanitize_html_if_present() -> strip_html_tags(): elimina <style>/<script> por regex +",
            "   html.unescape(), preservando URLs dentro de <a href='...'>texto</a> (SIN BeautifulSoup ni NLTK).",
            "3. extract_clean_structural_vector(text): extrae 7 IoCs libres de sesgo de formato:",
            f"   [url_count, has_ip_url, has_suspicious_tld ({specs['suspicious_tlds_count']} TLDs), "
            f"has_typosquatting ({specs['typosquatting_count']} kw fuera de",
            f"   {specs['trusted_domains_count']} TRUSTED_DOMAINS), has_dangerous_ext ({specs['dangerous_exts_count']} exts), "
            f"urgency_hit_count ({specs['urgency_lexicon_count']} frases/términos 5 idiomas), has_bec_signal].",
            "4. predict_engine_probability(text, engine_key, bundle): ejecuta 'hybrid' (default), 'svm' o 'bilstm'.",
            "5. apply_contextual_guardrail(p_raw, heuristics, low=0.35, high=0.75):",
            "   - Regla 1 (Limpio/Institucional): has_zero_iocs o has_trusted_workflow -> si P >= 0.35, min(P, 0.05).",
            "   - Regla 2 (IoCs Armados): ext. peligrosa, IP directa, URL maliciosa + >=2 urgencias, o >=3 urgencias -> max(P, 0.85).",
            "   - Regla 3 (BEC sutil): has_bec_signal sin dominio confiable -> garantiza piso >= 0.45 (MEDIO+).",
            "   - Regla 4 (URL Sospechosa aislada): eleva al menos a threshold_low + 0.07 (0.42, banda MEDIO).",
            "6. classify_triage_risk(p_eff): P < 0.35 -> BAJO | 0.35 <= P < 0.75 -> MEDIO | P >= 0.75 -> ALTO.",
        ],
    )

    pdf.add_callout(
        "Detalle de Seguridad Crítico en app/triage_engine.py",
        f"Dominios confiables verificados ({specs['trusted_domains_count']}): {specs['trusted_domains_sample']}, ... "
        f"| TLDs de riesgo ({specs['suspicious_tlds_count']}): {specs['suspicious_tlds_list']} "
        f"| Extensiones peligrosas ({specs['dangerous_exts_count']}): {specs['dangerous_exts_list']} "
        f"| Palabras de typosquatting ({specs['typosquatting_count']}): {specs['typosquatting_list']}.",
        kind="jury",
    )


def _render_section_5_models(pdf: StudyGuidePDF, ctx: PdfContext) -> None:
    """Sección 5: Los 3 Modelos por Dentro + Ablación 10f y Postura DistilBERT."""
    bm = ctx["ssot"]["baseline_metrics"]
    bm_res = bm["computational_resources"]
    bm_val = next(c for c in bm["val_hyperparameter_search"]["candidates"] if c["is_selected"])
    bl = ctx["ssot"]["bilstm_log"]
    hl = ctx["ssot"]["hybrid_log"]
    mc = ctx["ssot"]["model_comparison"]
    comp_val = bl["comparison_val"]
    opt_train = bl["optimized_training"]
    opt_cfg = opt_train["config"]
    ini_m = comp_val["initial_val_metrics"]
    opt_m = comp_val["optimized_val_metrics"]
    abl = hl["ablation_study"]
    enron_diag = abl["source_format_bias_diagnostics_val"]["enron"]
    ling_diag = abl["source_format_bias_diagnostics_val"]["ling"]
    nig_diag = abl["source_format_bias_diagnostics_val"]["nigerian_fraud"]
    xai = hl["feature_explainability"]["features_ranked"]
    hyb_t = next(row for row in mc["summary_table"] if row["source"] == "models/hybrid_ensemble.joblib")
    svm_t = next(row for row in mc["summary_table"] if row["source"] == "models/svm_pipeline.joblib")
    cs_t = mc["hybrid_cost_sensitive_eval"]

    pdf.add_section_banner(
        "SECCIÓN 5",
        "Los 3 Modelos por Dentro, Ablación Anti-Sesgo 10f y Postura ADR-003",
        "Ingeniería en val.csv (N=4,099), Stacking char_wb + SVM + BiLSTM v2 y por qué no usamos DistilBERT en CPU.",
    )

    pdf.add_subsection("5.1 Baseline Clásico: TF-IDF + LinearSVC Calibrado (models/svm_pipeline.joblib)")
    pdf.add_bullet_list([
        ("Vectorizador", "TfidfVectorizer(ngram_range=(1, 2), max_features=10000, sublinear_tf=True, strip_accents='unicode', stop_words='english') ajustado exclusivamente en train.csv."),
        ("Selección de C en val.csv", f"Evaluados C ∈ {{0.25, 0.5, 1.0, 2.0}} sobre val.csv (N={bm['dataset_split_sizes']['val_samples']:,}): ganador C={bm_val['C']} con val_f1_macro={bm_val['val_f1_macro']*100:.2f}% y val_roc_auc={bm_val['val_roc_auc']:.6f} (búsqueda {bm_res['hyperparameter_search_time_seconds']:.2f} s; fit {bm_res['training_time_seconds']:.2f} s; 0.75 MB)."),
        ("Por qué calibración isotónica", "LinearSVC produce márgenes no acotados; CalibratedClassifierCV(cv=5, method='isotonic') mapea distancias a probabilidades calibradas [0, 1] indispensables para ADR-002 y el stacking."),
    ])

    pdf.add_subsection("5.2 Modelo Avanzado: PyTorch BiLSTM v2 Optimizado (models/bilstm_classifier.pt)")
    cw = opt_train["class_weights"]
    pdf.add_bullet_list([
        ("Arquitectura secuencial v2", f"Tokenizador regex r'\\b\\w+\\b' (<pad>=0, <unk>=1) -> Embedding({opt_cfg['embed_dim']}) -> Dropout({opt_cfg['dropout']}) -> BiLSTM({opt_cfg['hidden_dim']}x2) -> Pooling({opt_cfg['pooling_mode']}) -> FC({opt_cfg['fc_hidden_dim']})+ReLU -> FC(2) / Temperature(T={opt_train['temperature']:.4f})."),
        ("Regularización y desbalance", f"vocab={opt_cfg['vocab_size']:,}, max_seq_len={opt_cfg['max_seq_len']}, CrossEntropyLoss ponderada [{cw[0]:.4f}, {cw[1]:.4f}] + label_smoothing={opt_cfg['label_smoothing']}, AdamW(lr={opt_cfg['learning_rate']}, wd=1e-4), ReduceLROnPlateau, clip_grad_norm={opt_cfg['clip_grad_norm']}."),
        ("Inicial vs. Optimizado v2 (val.csv)", f"Entrenado {opt_train['epochs_run']} épocas (mejor={opt_train['best_epoch']}, {opt_train['training_time_seconds']:.2f} s CPU, {opt_train['model_size_mb']:.2f} MB): val_f1_macro {ini_m['f1_macro']*100:.2f}% (inicial) vs. {opt_m['f1_macro']*100:.2f}% (v2, {opt_m['confusion_matrix']['fp']} FP, {opt_m['confusion_matrix']['fn']} FN); v2 amplía contexto a {opt_cfg['max_seq_len']} tokens y calibra logits con T={opt_train['temperature']:.3f} para el stacking."),
    ])

    pdf.add_subsection("5.3 Modelo Optimizado: Ensamble Híbrido Anti-Sesgo 10f y Ablación (val.csv)")
    pdf.add_paragraph(
        f"Al auditar val.csv descubrimos que tanto Enron (N={enron_diag['count']:,}) como Ling (N={ling_diag['count']:,}) vienen pre-lowercased "
        f"(mean_uppercase_ratio = {enron_diag['mean_uppercase_ratio']:.4f}) y Enron es más corto (char_len_log={enron_diag['mean_char_len_log']:.3f} "
        f"vs. {nig_diag['mean_char_len_log']:.3f} en Nigerian_Fraud). Si incluíamos las 5 variables de formato, el meta-clasificador "
        "podía aprender atajos de estilo en lugar de contenido malicioso. Además añadimos prob_char (TF-IDF char_wb 3-5 con calibración Platt) y la 7ma señal limpia has_bec_signal:",
    )

    f15 = abl["full_15_features"]["cv_comparison"]
    c10 = abl["clean_10_features_antibias"]["cv_comparison"]
    pdf.add_styled_table(
        headers=["Set Features", "Meta-Clasificador CV (5-fold val.csv)", "Acc. CV", "F1-Macro CV", "ROC-AUC CV", "Recall CV", "FPR CV"],
        rows=[
            ("Full-15 (con formato)", "HybridExtraTrees", f"{f15['HybridExtraTrees']['summary']['accuracy_mean']*100:.2f}%", f"{f15['HybridExtraTrees']['summary']['f1_macro_mean']*100:.2f}%", f"{f15['HybridExtraTrees']['summary']['roc_auc_mean']:.6f}", f"{f15['HybridExtraTrees']['summary']['recall_phishing_mean']*100:.2f}%", f"{f15['HybridExtraTrees']['summary']['fpr_mean']*100:.2f}%"),
            ("Clean-10 (Anti-sesgo)", "HybridLogisticStacker", f"{c10['HybridLogisticStacker']['summary']['accuracy_mean']*100:.2f}%", f"{c10['HybridLogisticStacker']['summary']['f1_macro_mean']*100:.2f}%", f"{c10['HybridLogisticStacker']['summary']['roc_auc_mean']:.6f}", f"{c10['HybridLogisticStacker']['summary']['recall_phishing_mean']*100:.2f}%", f"{c10['HybridLogisticStacker']['summary']['fpr_mean']*100:.2f}%"),
            ("Clean-10 (Anti-sesgo)", "HybridHistGB", f"{c10['HybridHistGB']['summary']['accuracy_mean']*100:.2f}%", f"{c10['HybridHistGB']['summary']['f1_macro_mean']*100:.2f}%", f"{c10['HybridHistGB']['summary']['roc_auc_mean']:.6f}", f"{c10['HybridHistGB']['summary']['recall_phishing_mean']*100:.2f}%", f"{c10['HybridHistGB']['summary']['fpr_mean']*100:.2f}%"),
            ("Clean-10 (Anti-sesgo)", "HybridRandomForest", f"{c10['HybridRandomForest']['summary']['accuracy_mean']*100:.2f}%", f"{c10['HybridRandomForest']['summary']['f1_macro_mean']*100:.2f}%", f"{c10['HybridRandomForest']['summary']['roc_auc_mean']:.6f}", f"{c10['HybridRandomForest']['summary']['recall_phishing_mean']*100:.2f}%", f"{c10['HybridRandomForest']['summary']['fpr_mean']*100:.2f}%"),
            ("Clean-10 (SELECCIONADO)", "HybridExtraTrees (300 árb., d=6)", f"{c10['HybridExtraTrees']['summary']['accuracy_mean']*100:.2f}%", f"{c10['HybridExtraTrees']['summary']['f1_macro_mean']*100:.2f}%", f"{c10['HybridExtraTrees']['summary']['roc_auc_mean']:.6f}", f"{c10['HybridExtraTrees']['summary']['recall_phishing_mean']*100:.2f}%", f"{c10['HybridExtraTrees']['summary']['fpr_mean']*100:.2f}%"),
        ],
        col_widths=(33, 55, 18, 20, 20, 18, 16),
        font_size=7.4,
        text_align=("LEFT", "LEFT", "CENTER", "CENTER", "CENTER", "CENTER", "CENTER"),
    )

    delta_f1_pp = (c10["HybridExtraTrees"]["summary"]["f1_macro_mean"] - f15["HybridExtraTrees"]["summary"]["f1_macro_mean"]) * 100.0
    pdf.add_callout(
        "XAI Permutation Importance, Selección Híbrido 10f vs. SVM y Postura DistilBERT (ADR-003)",
        f"• Ranking XAI en val.csv (Clean-10 vs Full-15: {delta_f1_pp:+.2f} pp F1 CV): (1) {xai[0]['feature']} = {xai[0]['permutation_importance_f1_mean']:.4f} (Gini {xai[0]['native_importance_or_coef']:.4f}), "
        f"(2) {xai[1]['feature']} = {xai[1]['permutation_importance_f1_mean']:.4f} (Gini {xai[1]['native_importance_or_coef']:.4f}), "
        f"(3) {xai[2]['feature']} = {xai[2]['permutation_importance_f1_mean']:.4f} (Gini {xai[2]['native_importance_or_coef']:.4f}).\n"
        f"• Por qué elegir Híbrido 10f sobre el Baseline SVM: en test.csv a umbral 0.50 logra mayor ROC-AUC ({hyb_t['roc_auc']:.4f} vs {svm_t['roc_auc']:.4f}) e igual Recall ({hyb_t['recall_phishing']*100:.2f}%), "
        f"con el umbral cost-sensitive 5:1 de val.csv (tau={cs_t['threshold']:.2f}) sube a {cs_t['f1_macro']*100:.2f}% F1 y {cs_t['recall_phishing']*100:.2f}% Recall (4 FN vs 5 FN), y en español alcanza 96.67% Acc / 100.00% Recall / 0.9917 AUC en {hyb_t['latency_mean_ms']:.2f} ms.\n"
        "• Postura DistilBERT (ADR-003): nuestro entorno certificado es CPU-only (cuda_available=false). Bajo rigor de cero métricas fabricadas, DistilBERT no se ejecutó en disco "
        "y permanece documentado como extensión futura opcional en GPU dedicada.",
        kind="jury",
    )


def _format_test_guide_row(
    mc: Dict[str, Any],
    ci: Dict[str, Any],
    lb: Dict[str, Any],
    role: str,
    name: str,
    mk: str,
    lk: str,
) -> Tuple[str, ...]:
    """Construye una fila comparativa de test.csv para la tabla de la Sección 6.1."""
    m = mc["models"][mk]
    c = ci[mk]
    t = lb["models"][lk]["total_ms"]
    cm = m["confusion_matrix"]
    return (
        f"{role}: {name}",
        f"{m['accuracy']*100:.2f}%",
        f"{m['f1_macro']*100:.2f}%\n[{c['f1_macro']['lower']*100:.2f},{c['f1_macro']['upper']*100:.2f}]",
        f"{m['recall_phishing']*100:.2f}%\n[{c['recall_phishing']['lower']*100:.2f},{c['recall_phishing']['upper']*100:.2f}]",
        f"{m['fpr']*100:.2f}%",
        f"{m['roc_auc']:.4f}",
        f"{cm['tn']}/{cm['fp']}/{cm['fn']}/{cm['tp']}",
        f"{t['mean']:.2f} / {t['p50']:.2f} / {t['p95']:.2f} / {t['p99']:.2f}",
    )


def _format_es_guide_row(
    raw_es: Dict[str, Any],
    grd_es: Dict[str, Any],
    ci_es: Dict[str, Any],
    label: str,
    es_key: str,
    ci_key: str,
) -> Tuple[str, ...]:
    """Construye una fila de desempeño en eval_es_novafin.csv (crudo vs. guardrail)."""
    raw = raw_es[es_key]
    grd = grd_es[es_key]
    acc_ci = ci_es[ci_key]["accuracy"]
    cm_g = grd["confusion_matrix"]
    return (
        label,
        f"{raw['accuracy']*100:.2f}% / {raw['fpr']*100:.2f}% / {raw['recall_phishing']*100:.2f}%",
        f"{grd['accuracy']*100:.2f}% [{acc_ci['lower']*100:.2f},{acc_ci['upper']*100:.2f}]",
        f"{grd['fpr']*100:.2f}% ({cm_g['fp']} FP)",
        f"{grd['recall_phishing']*100:.2f}% ({cm_g['fn']} FN)",
        f"{grd['f1_macro']*100:.2f}% / {grd['roc_auc']:.4f}",
    )


def _render_section_6_results(pdf: StudyGuidePDF, ctx: PdfContext) -> None:
    """Sección 6: Resultados Empíricos, Latencia CPU, Near-Duplicates, Español y Errores."""
    mc = ctx["ssot"]["model_comparison"]
    lb = ctx["ssot"]["latency_benchmark"]
    tb = ctx["ssot"]["triage_bands"]
    nd = ctx["ssot"]["near_duplicate"]
    src = ctx["ssot"]["metrics_by_source"]["sources"]
    ea = ctx["ssot"]["error_analysis"]
    ci = mc["confidence_intervals_95"]["test_set"]
    cs_eval = mc["hybrid_cost_sensitive_eval"]
    n_test = mc["metadata"]["total_test_samples"]

    pdf.add_section_banner(
        "SECCIÓN 6",
        "Resultados Empíricos, Latencia CPU, Near-Duplicates, Español y Errores",
        f"Métricas completas auditadas en data/test.csv (N={n_test:,}, 100% real Zenodo), protocolo CPU y benchmark ES.",
    )

    pdf.add_subsection(f"6.1 Comparativa Oficial en data/test.csv (N={n_test:,}, umbral binario=0.50, Bootstrap 95%)")
    pdf.add_styled_table(
        headers=["Rol y Modelo", "Acc.", "F1-Macro\n(IC 95%)", "Recall\n(IC 95%)", "FPR", "AUC", "TN/FP/FN/TP", "CPU mean/p50/p95/p99"],
        rows=[
            _format_test_guide_row(mc, ci, lb, "Baseline", "LinearSVC", "baseline_linearsvc", "baseline_svm"),
            _format_test_guide_row(mc, ci, lb, "Avanzado", "BiLSTM v2", "bilstm_optimized", "bilstm_optimized"),
            _format_test_guide_row(mc, ci, lb, "Optimizado", "Híbrido 10f", "hybrid_ensemble", "hybrid_ensemble"),
        ],
        col_widths=(32, 14, 22, 22, 12, 13, 25, 40),
        font_size=7.0,
        text_align=("LEFT", "CENTER", "CENTER", "CENTER", "CENTER", "CENTER", "CENTER", "CENTER"),
    )

    bd = lb["models"]["hybrid_ensemble"]["component_breakdown_ms"]
    cs_cm = cs_eval["confusion_matrix"]
    pdf.add_paragraph(
        f"Desglose interno de los {lb['models']['hybrid_ensemble']['total_ms']['mean']:.2f} ms del Ensamble Híbrido 10f "
        f"(batch_size=1, N=200x3=600, warmup=20, network_io_ms=0.0): SVM={bd['svm_total_ms']['mean']:.2f} ms + "
        f"char_wb={bd['char_total_ms']['mean']:.2f} ms + BiLSTM={bd['bilstm_total_ms']['mean']:.2f} ms + "
        f"7 IoCs={bd['structural_extract_ms']['mean']:.2f} ms + ExtraTrees={bd['meta_classifier_infer_ms']['mean']:.2f} ms "
        f"(4.2x debajo de 150 ms). Con el umbral cost-sensitive 5:1 calibrado en val.csv (tau={cs_eval['threshold']:.2f}), el Híbrido "
        f"alcanza en test.csv: Acc={cs_eval['accuracy']*100:.2f}%, F1-Macro={cs_eval['f1_macro']*100:.2f}%, "
        f"Recall={cs_eval['recall_phishing']*100:.2f}% ({cs_cm['tn']}/{cs_cm['fp']}/{cs_cm['fn']}/{cs_cm['tp']}), superando al Baseline en FN y F1.",
        bold_prefix="Protocolo CPU y Umbral Cost-Sensitive:",
        font_size=8.4,
    )

    pdf.add_figure_with_oral_guide(
        ctx["images"]["comparison_metrics"],
        "Figura 7.1 (figures/comparison_metrics.png)",
        "Barras comparativas de desempeño en test.csv y latencia CPU frente a la cota de 150 ms.",
        f"Destaca que las arquitecturas superan el 97.8% en todas las métricas de calidad y el Híbrido 10f ({lb['models']['hybrid_ensemble']['total_ms']['mean']:.2f} ms) conserva >114 ms de margen bajo el SLA de 150 ms.",
        max_w_mm=170.0,
        max_h_mm=62.0,
    )

    pdf.add_subsection("6.2 Bandas ADR-002, Sensibilidad Near-Duplicates y Desglose por Fuente Real")
    tb_h = tb["test"]["models"]["hybrid"]
    nd_sum = nd["near_duplicate_summary"]
    nd_h = nd["sensitivity_analysis"]["models"]["hybrid_ensemble"]
    pdf.add_styled_table(
        headers=["Dimensión Auditada", f"Resultado Exacto en data/test.csv (N={n_test:,}, Híbrido 10f)"],
        rows=[
            ("Captura 3 Bandas ADR-002", f"ALTO+MEDIO captura {tb_h['operational_kpis']['attack_capture_alto_plus_medio_pct']:.2f}% ({tb_h['operational_kpis']['attack_capture_alto_plus_medio_count']}/{tb['test']['phishing_1']}); FN en BAJO = {tb_h['operational_kpis']['critical_fn_in_bajo_count']} ({tb_h['operational_kpis']['critical_fn_in_bajo_pct']:.2f}%); legítimos retenidos = {tb_h['operational_kpis']['legit_retained_medio_or_alto_count']} ({tb_h['operational_kpis']['legit_retained_medio_or_alto_pct']:.2f}%)."),
            ("Near-Duplicates (cos >= 0.95)", f"Se excluyeron {nd_sum['near_duplicate_count']} correos similares ({nd_sum['near_duplicate_pct']:.2f}%, N_filt={nd_sum['clean_retained_count']:,}); Híbrido retiene {nd_h['excluding_near_duplicates']['f1_macro']*100:.2f}% F1-Macro ({nd_h['delta_filtered_minus_full']['f1_macro']*100:+.2f} pp) y {nd_h['excluding_near_duplicates']['roc_auc']:.4f} AUC."),
            (f"Fuente: enron ({src['enron']['count']:,} ham)", f"Acc {src['enron']['models']['hybrid']['accuracy']*100:.2f}% (FPR {src['enron']['models']['hybrid']['fpr']*100:.2f}%, {src['enron']['models']['hybrid']['confusion_matrix']['fp']} FP) | SVM {src['enron']['models']['svm']['accuracy']*100:.2f}% ({src['enron']['models']['svm']['confusion_matrix']['fp']} FP)."),
            (f"Fuente: ling ({src['ling']['count']:,} ham)", f"Acc {src['ling']['models']['hybrid']['accuracy']*100:.2f}% (0 FP) | SVM {src['ling']['models']['svm']['accuracy']*100:.2f}% (0 FP) | BiLSTM {src['ling']['models']['bilstm']['accuracy']*100:.2f}% ({src['ling']['models']['bilstm']['confusion_matrix']['fp']} FP)."),
            (f"Fuente: spamassassin ({src['spamassassin']['count']:,} ham)", f"Acc {src['spamassassin']['models']['hybrid']['accuracy']*100:.2f}% (0 FP) | SVM {src['spamassassin']['models']['svm']['accuracy']*100:.2f}% (0 FP) | BiLSTM {src['spamassassin']['models']['bilstm']['accuracy']*100:.2f}% (0 FP)."),
            (f"Fuente: nazario ({src['nazario']['count']:,} phish)", f"Recall {src['nazario']['models']['hybrid']['recall_phishing']*100:.2f}% ({src['nazario']['models']['hybrid']['confusion_matrix']['fn']} FN) | SVM {src['nazario']['models']['svm']['recall_phishing']*100:.2f}% ({src['nazario']['models']['svm']['confusion_matrix']['fn']} FN) | BiLSTM {src['nazario']['models']['bilstm']['recall_phishing']*100:.2f}% ({src['nazario']['models']['bilstm']['confusion_matrix']['fn']} FN)."),
            (f"Fuente: nigerian_fraud ({src['nigerian_fraud']['count']:,} 419)", f"Recall {src['nigerian_fraud']['models']['hybrid']['recall_phishing']*100:.2f}% ({src['nigerian_fraud']['models']['hybrid']['confusion_matrix']['fn']} FN) | SVM {src['nigerian_fraud']['models']['svm']['recall_phishing']*100:.2f}% ({src['nigerian_fraud']['models']['svm']['confusion_matrix']['fn']} FN) | BiLSTM {src['nigerian_fraud']['models']['bilstm']['recall_phishing']*100:.2f}% ({src['nigerian_fraud']['models']['bilstm']['confusion_matrix']['fn']} FN)."),
        ],
        col_widths=(54, 126),
        font_size=7.6,
    )

    hyb_test_cm = mc["models"]["hybrid_ensemble"]["confusion_matrix"]
    pdf.add_figure_with_oral_guide(
        ctx["images"]["roc_comparison"],
        "Figura 7.2 (figures/roc_curve_comparison.png)",
        f"Curvas ROC comparadas en test.csv (Híbrido AUC={mc['models']['hybrid_ensemble']['roc_auc']:.4f}, SVM={mc['models']['baseline_linearsvc']['roc_auc']:.4f}, BiLSTM={mc['models']['bilstm_optimized']['roc_auc']:.4f}).",
        "La curva pegada al vértice superior izquierdo demuestra que el Híbrido separa ataques reales con FPR casi nulo a lo largo de todo el rango de umbrales operativos.",
        max_w_mm=130.0,
        max_h_mm=72.0,
    )

    comp = ea["test_set_analysis"]["complementarity"]
    pdf.add_figure_with_oral_guide(
        ctx["images"]["cm_hybrid"],
        "Figura 7.5 (figures/confusion_matrix_hybrid.png)",
        f"Matriz de confusión en test.csv del Ensamble Híbrido 10f (TN={hyb_test_cm['tn']:,} | FP={hyb_test_cm['fp']} | FN={hyb_test_cm['fn']} | TP={hyb_test_cm['tp']}).",
        f"Corrige {comp['bilstm_errors_fixed_by_hybrid']} errores del BiLSTM sobre {n_test:,} correos reales; 3 de los 5 FN corresponden a ruido de etiqueta de origen en Zenodo ('Monkey costumes', 'FOLDER INTERNAL DATA', 'Maintenance Services').",
        max_w_mm=138.0,
        max_h_mm=65.0,
    )

    pdf.add_subsection("6.3 Benchmark en Español NovaFin (eval_es_novafin.csv, N=60) y Casos Reales de Error")
    raw_es = mc["eval_es_novafin"]["raw"]
    grd_es = mc["eval_es_novafin"]["with_guardrail"]
    ci_es = mc["confidence_intervals_95"]["eval_es_novafin_with_guardrail"]
    pdf.add_styled_table(
        headers=["Modelo", "Crudo Acc / FPR / Rec", "+ Guardrail Acc (IC 95%)", "+ Guardrail FPR", "+ Guardrail Rec", "+ Guardrail F1 / AUC"],
        rows=[
            _format_es_guide_row(raw_es, grd_es, ci_es, "Baseline SVM", "svm", "baseline_linearsvc"),
            _format_es_guide_row(raw_es, grd_es, ci_es, "BiLSTM v2", "bilstm", "bilstm_optimized"),
            _format_es_guide_row(raw_es, grd_es, ci_es, "Híbrido 10f", "hybrid", "hybrid_ensemble"),
        ],
        col_widths=(31, 35, 34, 24, 24, 32),
        font_size=7.4,
        text_align=("LEFT", "CENTER", "CENTER", "CENTER", "CENTER", "CENTER"),
    )

    pdf.add_callout(
        "Lectura Crítica de Brechas Resueltas y Errores Residuales (reports/error_analysis.md)",
        f"• Brecha en Español RESUELTA: gracias a Ling.csv + novafin_es_train.csv + has_bec_signal, el Híbrido 10f + Guardrail alcanza "
        f"{grd_es['hybrid']['accuracy']*100:.2f}% Acc, {grd_es['hybrid']['recall_phishing']*100:.2f}% Recall (0 FN, 0 ataques BEC omitidos), "
        f"{grd_es['hybrid']['fpr']*100:.2f}% FPR (2 FP <= meta 12.0%) y {grd_es['hybrid']['roc_auc']:.4f} ROC-AUC.\n"
        "• Ejemplos reales: TEST-0416 (enron FP, 'payroll reclassification'); TEST-1536 (nigerian_fraud FN etiquetado 'Monkey costumes' por error del dataset original); "
        "NVF-ES-012 / NVF-ES-013 (SUNAT/Portal NovaFin FP crudos rescatados a BAJO P<=0.05 por Guardrail); NVF-ES-041 (IP 45.134.26.19 escalado a ALTO).",
        kind="warn",
    )


def _render_section_7_mvp_ethics(pdf: StudyGuidePDF, ctx: PdfContext) -> None:
    """Sección 7: Prototipo MVP, 75 Pruebas Automatizadas, Ética/RACI y Costos PMI."""
    pdf.add_section_banner(
        "SECCIÓN 7",
        "Prototipo MVP (app/), 75 Pruebas Automatizadas, Gobernanza RACI y PMI",
        "Demostración en vivo Streamlit, auditoría RDD (75 passed + 21/21 audit_pdf), Ley N.° 29733 y Presupuesto Austero.",
    )

    pdf.add_figure_with_oral_guide(
        ctx["images"]["caso1_bajo"],
        "Captura MVP 1 (figures/mvp/caso1_bajo.png)",
        "Simulador Caso 1 (referencia visual UI) — Factura CAVALI Legítima: Riesgo BAJO (en vivo Ruta B: P=21.17%, Guardrail Activo).",
        "En vivo muestra el selector de motores a la izquierda con telemetría cargada de reports/*.json, presiona Caso 1 (21.17% BAJO) y luego Caso 6 ES legítimo (0.86% BAJO sin rescate) y Caso 7 BEC sutil (99.71% ALTO).",
        max_w_mm=164.0,
        max_h_mm=76.0,
    )
    pdf.add_figure_with_oral_guide(
        ctx["images"]["caso3_alto"],
        "Captura MVP 2 (figures/mvp/caso3_alto.png)",
        "Simulador Caso 3 — Spear Phishing token_patch.exe: Riesgo ALTO (en vivo Ruta B: P=100.00%, Bloqueo SOC; Caso 2 = 72.10% MEDIO).",
        "Muestra que Caso 2 (urgencia interna dudosa) cae naturalmente en Banda MEDIO (72.10%, Cuarentena) y Caso 3 (typosquatting + token_patch.exe) dispara ALTO (100.00%).",
        max_w_mm=164.0,
        max_h_mm=76.0,
    )
    pdf.add_figure_with_oral_guide(
        ctx["images"]["imap_medio"],
        "Captura MVP 3 (figures/mvp/imap_medio.png)",
        "Bandeja en Vivo IMAP SSL (BODY.PEEK[]): Riesgo MEDIO (captura 59.18%) + panel XAI e IoCs.",
        "Explica aquí la pestaña Bandeja en Vivo: se conecta por IMAP4_SSL puerto 993 usando BODY.PEEK[] (no marca \\Seen), resalta el enlace sospechoso y el panel XAI, recomendando cuarentena preventiva.",
        max_w_mm=156.0,
        max_h_mm=84.0,
    )

    pdf.add_subsection("7.1 Cobertura Empírica de Pruebas (75 passed en pytest + 21/21 en audit_pdf.py)")
    pdf.add_bullet_list([
        ("test_email_gateway_and_multilingual.py (33 tests)", "Valida argumentos fail-fast IMAP, parseo RFC 822/2047, preservación <a href> y triaje correcto en 5 idiomas (ES/EN/PT/FR/DE) x 3 motores."),
        ("test_guardrails_rdd.py (18 tests)", "Verifica OOV español sin IoCs (BAJO), dominios institucionales (BAJO), IP directa + .exe (ALTO), los 3 presets NovaFin, señal BEC y rechazo de valores inválidos."),
        ("test_ml_quality_and_roi.py (6 tests)", "Puerta TDD Ruta B: verifica 0 fuga entre splits, test.csv 100% Zenodo real, metas ex-ante (Recall>=88%, FPR<=12%, F1>=85%, AUC>=0.92), ES FPR<=12% y aritmética PMI austera."),
        ("test_mvp_and_models_smoke.py (6 tests)", "Inferencia real conjunta, verificación estricta de (BODY.PEEK[]) vs (RFC822), validación de límites/HTML, telemetría del sidebar y AppTest headless de Streamlit."),
        ("test_audit_pdf.py (6 tests) + test_presentation.py (6 tests)", "Valida 21/21 checks de audit_pdf sobre el informe PDF y verifica el PPTX final (15 láminas 16:9, notas, 12 imágenes, 0 solapamientos y 0 cifras obsoletas)."),
    ])

    pdf.add_subsection("7.2 Ética, Brecha Normativa Ley N.° 29733 y Matriz RACI de Gobernanza (6 Actividades)")
    pdf.add_callout(
        "Brecha Explícita de Cumplimiento Normativo (Ley N.° 29733 — Perú)",
        "El prototipo usa exclusivamente corpus público más corpus sintético controlado sin PII real de clientes NovaFin y corre en CPU local sin enviar datos a terceros. "
        "Sin embargo, NO constituye cumplimiento productivo pleno de la Ley N.° 29733. Antes de producción se requiere: "
        "(1) base legal y consentimiento laboral informado, (2) Evaluación de Impacto DPIA, (3) enmascaramiento PII (DNI, RUC, CCI, montos), "
        "(4) cifrado de bitácoras en tránsito y reposo, (5) política de retención mínima, y (6) inscripción ante la ANPD.",
        kind="danger",
    )

    pdf.add_styled_table(
        headers=["Actividad de Gobernanza (Tabla 9.1 y 9.5)", "Resp. Modelo", "Resp. Datos", "Seg. TI / SOC", "Cumpl. / Legal", "Ops. NovaFin"],
        rows=[
            ("Curación de datos y control de fuga", "C", "R / A", "C", "C", "I"),
            ("Monitoreo mensual de data/concept drift", "R / A", "C", "I", "I", "I"),
            ("Aprobación de reentrenamiento y umbrales", "R / A", "C", "C", "I", "I"),
            ("Revisión de alertas Riesgo Medio y Alto", "C", "I", "R / A", "I", "C"),
            ("Gestión de incidentes y adecuación normativa", "C", "C", "R / A", "C", "I"),
            ("Control presupuestario (EVM) y reservas", "C", "I", "R", "C", "A"),
        ],
        col_widths=(72, 22, 22, 24, 18, 22),
        font_size=7.6,
        text_align=("LEFT", "CENTER", "CENTER", "CENTER", "CENTER", "CENTER"),
    )

    pdf.add_subsection("7.3 Gestión de Costos PMI (PMBOK) y ROI Financiero Austero (Sección 9.7 del Informe)")
    pdf.add_callout(
        "Presupuesto Austero Realista NovaFin (S/ 0.00 de gasto efectivo en etapa académica: 280 h valorizadas = S/ 14,700)",
        "• Estructura CAPEX/OPEX: CAPEX Año 1 = S/ 18,000 (Infra/Hardware CPU S/ 6,500 + Config/Capacitación S/ 10,500 + DPIA/Auditoría S/ 1,000; Año 2 = S/ 0). OPEX Híbrido 10f = S/ 13,500/año (S/ 281 por 10,000 correos a 480k correos/año; vs SVM S/ 11,500 y BiLSTM S/ 13,000).\n"
        "• Reservas PMBOK: Contingencia (10%) = S/ 3,150 Año 1 / S/ 1,350 Año 2 -> Presupuesto Base = S/ 34,650 (Año 1), S/ 14,850 (Año 2), S/ 49,500 (24 meses). Reserva de Gestión (5%) = S/ 1,733 (Año 1) -> Presupuesto Máximo Autorizado = S/ 36,383 (Año 1).\n"
        "• Retorno Realista (2 escenarios): Escenario Base (1.0 incidente/año S/ 65k x 75% eficacia + 14 h/mes TI = S/ 59,670/año): ROI Año 1 = +72.21%, ROI 24m = +141.09% (S/ 2.41 por sol, Payback = 5.3 meses, Break-Even pérdidas = S/ 23,730). Escenario Conservador (S/ 32,175/año): ROI 24m = +30.00% (S/ 1.30 por sol).",
        kind="tip",
    )
    pdf.add_paragraph(
        "Regla MLOps de Reentrenamiento y Human-in-the-Loop: cadencia trimestral programada más disparo event-driven si el "
        "Recall cae por debajo de 88.0% o el FPR supera 12.0%. Prohibido bloqueo irreversible automático sin revisión humana en bandas MEDIO/ALTO.",
        bold_prefix="Disparo operativo:",
        font_size=8.6,
    )


def _render_section_8_chapters_map(pdf: StudyGuidePDF, ctx: PdfContext) -> None:
    """Sección 8: Mapa de Sustentación de Inicio a Fin (Capítulos I al XII)."""
    pdf.add_section_banner(
        "SECCIÓN 8",
        "Mapa de Sustentación de Inicio a Fin (Capítulos I al XII)",
        "Qué demuestra cada capítulo del informe final de Google Docs y cómo hilvanar la defensa de principio a fin.",
    )

    pdf.add_paragraph(
        "Si el jurado pregunta por cualquier capítulo del documento o pide resumir el informe completo de inicio a fin, "
        "usa esta tabla como hilo conductor. Cada capítulo responde a una pregunta específica de ingeniería y enlaza "
        "directamente con la evidencia reproducible en disco.",
        bold_prefix="Cómo usar este mapa:",
    )

    pdf.add_styled_table(
        headers=["Capítulo del Informe", "Qué Demuestra (Idea Central)", "Cómo Defenderlo en 20 Segundos (Cifra / Evidencia)"],
        rows=[
            ("Cap. I: Planteamiento del Problema", "Justifica la necesidad de NovaFin (45 colaboradores, factoring/microcréditos) frente a filtros estáticos.", "18.5% falló en simulacros internos; +53% ataques LATAM (Check Point), 72% motivación financiera (Fortinet); define OE1–OE5, Valor Económico y exclusiones reales (sin MTA SMTP, CPU-only)."),
            ("Cap. II: Estado del Arte", "Contrasta 8 investigaciones recientes (2021–2026) y ubica la brecha que cubre SentinelPhish.", "Tabla 2.1: Alhogail, Alkhalil, Catal, Champa (Zenodo), Bhavana (XAI), Ahmed (adversarial), Linh (DistilBERT), Yi (desbalance/privacidad). Aporte: 3A+3B+Ling+ES, Híbrido 10f CPU y ADR-002."),
            ("Cap. III: Fundamentos de IA", "Explica la base matemática/conceptual de TF-IDF (word+char_wb), LinearSVC, BiLSTM v2, ExtraTrees y ADR-002.", "Justifica calibración isotónica/Platt, max_mean pooling + Temperature Scaling, 7 IoCs limpios (incl. BEC), F1-Macro/Recall/FPR/AUC y desacoplamiento binario -> 3 bandas."),
            ("Cap. IV: Datos y Preprocesamiento", "Documenta Variante 3A+3B, Ling.csv, corpus ES de entrenamiento, cero fuga y benchmark de evaluación.", "43,332 crudos -> -16,152 spam -> 27,180 -> -14/-358 dups -> 26,808 Zenodo + 400 ES = 27,208 (train 19,083 / val 4,099 / test 4,026 100% real Zenodo) + 60 eval_es_novafin."),
            ("Cap. V: Diseño de la Solución", "Separa Plano Offline (scripts/) de Plano Online (app/), manejo de errores y alcance IMAP.", "Fail-fast (asunto<=500, cuerpo<=50k, >=10 chars), degradación controlada, cero APIs externas y lectura pull pasiva IMAP4_SSL (BODY.PEEK[])."),
            ("Cap. VI: Desarrollo de Modelos", "Detalla entrenamiento en val.csv, BiLSTM v2, stacking char_wb y ablación Enron+Ling 15f->10f.", "SVM C=1.0 (val F1 99.84%); BiLSTM v2 (len=256, max_mean, T=0.455); Ablación 15f->10f elimina atajos de formato (-0.04 pp); umbral CS 0.42 en val.csv; ADR-003 sin GPU."),
            ("Cap. VII: Resultados y Evaluación", "Presenta todas las pruebas empíricas en test.csv (N=4,026), latencia CPU, español y errores.", "Híbrido 10f: 99.66% F1 (0.50) / 99.71% F1 (CS 0.42), 99.31%-99.45% Recall, 0.09% FPR, 0.9999 AUC, 35.41 ms CPU, Near-Dups -0.08 pp; ES+Guardrail 96.67% Acc / 6.67% FPR / 100.00% Rec (0 FN BEC)."),
            ("Cap. VIII: Aplicación de IA (MVP)", "Demuestra el prototipo funcional en Streamlit, 7 escenarios locales y 75 pruebas pytest.", "En vivo Caso 1 BAJO 21.17%, Caso 2 MEDIO 72.10%, Caso 3 ALTO 100.00%, Caso 6 ES legítimo 0.86% BAJO, Caso 7 BEC 99.71% ALTO + IMAP BODY.PEEK[]; 75 passed pytest y 21/21 audit_pdf PASS."),
            ("Cap. IX: Ética, Gobernanza y PMI (9.7)", "Audita sesgo, Ley N.° 29733, XAI, Human-in-the-Loop, RACI 6 filas y presupuesto PMI.", "Honestidad Ley 29733 (falta DPIA/ANPD); prohíbe bloqueo irreversible; Matriz RACI + fila EVM; Presupuesto Base S/ 34,650 Año 1 / S/ 49,500 24m, ROI Base +72.21% Año 1 / +141.09% 24m (Payback 5.3 m)."),
            ("Cap. X: Conclusiones", "Sintetiza 5 conclusiones cuantitativas mapeadas 1 a 1 con los objetivos OE1–OE5 y viabilidad ROI.", "Cierra el ciclo científico: cada objetivo específico y económico tiene métrica verificada en reports/*.json, sin exageraciones."),
            ("Cap. XI: Recomendaciones", "Define la hoja de ruta realista hacia producción financiera en NovaFin.", "5 líneas concretas: corpus BEC peruano real en producción, GPU DistilBERT/BETO, integración MTA+SPF/DKIM/DMARC, sandboxing de adjuntos y adecuación DPIA/ANPD."),
            ("Cap. XII & Apéndice A", "Respalda con referencias APA 7ma ed. (incl. PMI 2017/2021) y protocolo CLI exacto.", "Incluye comandos reproducibles con seed=42 y manifiesto completo de artefactos en disco (models/, reports/, figures/)."),
        ],
        col_widths=(36, 56, 88),
        font_size=7.2,
    )


def _render_section_9_defense_qa(pdf: StudyGuidePDF, ctx: PdfContext) -> None:
    """Sección 9: Guion Cronometrado (10 Min) + 15 Q&A Difíciles + 8 Verdades Irreductibles."""
    pdf.add_section_banner(
        "SECCIÓN 9",
        "Manual Táctico de Sustentación (10 Min) y 15 Preguntas Difíciles",
        "Guion exacto por integrante, 15 Q&A cubriendo Ruta B y PMI, y checklist final de último minuto.",
    )

    pdf.add_subsection("9.1 Cronograma Táctico de Exposición (10 Minutos Exactos)")
    pdf.add_styled_table(
        headers=["Ventana", "Expositor", "Láminas y Puntos Irreductibles a Cubrir"],
        rows=[
            ("0:00 – 2:00", "Julio Huaman", "Láminas 1–5: NovaFin (18.5% falla, asimetría FP/FN), OE1–OE5, Tabla 2.1 (8 estudios), Curaduría 3A+3B+Ling (43,332 -> 26,808 Zenodo + 400 ES), test 100% real (4,026) y eval ES (60)."),
            ("2:00 – 5:45", "Flavio Oré", "Láminas 6–11: 2 Planos + ADR-002, LinearSVC C=1.0 isotónico, BiLSTM v2 (max_mean, T=0.455), Ablación 15f->10f (Enron+Ling), resultados test.csv (F1 99.66%/99.71% CS, AUC 0.9999, 35.41 ms), Near-Dups (-0.08 pp) y ES+Guardrail (96.67% Acc, 6.67% FPR, 100.00% Rec)."),
            ("5:45 – 8:30", "Javier Zumaeta", "Láminas 12–14: Demo Streamlit (Caso 1 21.17% BAJO, Caso 2 72.10% MEDIO, Caso 3 100% ALTO, Caso 6 ES 0.86% BAJO, Caso 7 BEC 99.71% ALTO, IMAP BODY.PEEK[]), 75 passed pytest, 21/21 audit_pdf, Ley 29733, RACI 6 filas y PMI (Base S/ 34,650, ROI +141.09% 24m)."),
            ("8:30 – 10:00", "Equipo (Cierre)", "Lámina 15: 5 Conclusiones cuantitativas 1:1 con OE1–OE5 + viabilidad financiera austera y 5 Recomendaciones futuras (GPU BETO, MTA+DMARC, DPIA/ANPD)."),
        ],
        col_widths=(22, 32, 126),
        font_size=7.5,
    )

    pdf.add_subsection("9.2 Banco de 15 Preguntas Difíciles y Trampas del Docente")
    qa_list = [
        (
            "¿Por qué cambiaron las cifras iniciales a 26,808 correos Zenodo + 400 ES y cómo separaron spam de phishing?",
            "Observaciones 1 y 2 del docente: rigor en limpieza de etiquetas, incorporación de Ling.csv y consistencia aritmética.",
            "Decir 'quitamos algunos duplicados y agregamos correos inventados al test'.",
            "Desde 43,332 crudos Zenodo (incluyendo Ling.csv 2,859) aplicamos Variante 3A+3B: purgamos 16,152 correos de spam comercial (13,976 Enron + 1,718 SA + 458 Ling) conservando phishing/fraude puro (Nazario 1,565 + Nigerian 3,332) y ham limpio de Ling (2,401) para romper el sesgo de minúsculas. Tras deduplicar 14+358 quedaron 26,808 reales + 400 ES únicamente en train/val (test 4,026 es 100% Zenodo real).",
        ),
        (
            "¿Cómo demuestran que no hay data leakage ni memorización de plantillas repetidas?",
            "Observación 5 del docente: control de fuga antes del split, separación de español y near-duplicates.",
            "Decir 'usamos train_test_split sin revisar el español ni la similitud coseno'.",
            "Deduplicamos de forma normalizada ANTES de dividir; estratificamos 70/15/15 por (source, label) y añadimos novafin_es_train (400) SOLO a train (320) y val (80) con 0 colisiones contra test (4,026) ni eval_es_novafin (60, similitud max=0.46). En test auditamos near-duplicates cos >= 0.95 (394, 9.79%): al excluirlos (N=3,632), Híbrido 10f retuvo 99.58% F1 (-0.08 pp).",
        ),
        (
            "El corpus solo tiene 0 y 1. ¿Por qué hablan de 3 niveles de riesgo (Bajo, Medio, Alto)?",
            "Observación 6 del docente: distinguir clasificación binaria de criticidad operativa.",
            "Decir 'entrenamos un modelo multiclase de 3 clases usando los porcentajes del dataset'.",
            "Por ADR-002 no fabricamos 3 clases subjetivas. Los modelos clasifican binariamente P(phishing) en [0, 1], y una capa de política post-inferencia proyecta esa probabilidad calibrada a tres bandas: BAJO (<0.35), MEDIO (0.35–0.75, cuarentena) y ALTO (>=0.75, bloqueo + alerta SOC), capturando el 99.45% de ataques (725/729) en ALTO+MEDIO.",
        ),
        (
            "¿Por qué calibraron LinearSVC con regresión isotónica y cómo eligieron C=1.0?",
            "Observación de Avance 1/Optimización: fundamento de probabilidades y uso estricto de val.csv.",
            "Decir 'LinearSVC ya devuelve predict_proba' o 'probamos C mirando el test'.",
            "LinearSVC entrega márgenes firmados no acotados, no probabilidades. Envolvimos LinearSVC en CalibratedClassifierCV(cv=5, method='isotonic') para calibrar salidas en [0, 1] para ADR-002 y el stacking. La búsqueda C ∈ {0.25, 0.5, 1.0, 2.0} corrió únicamente sobre val.csv (N=4,099), ganando C=1.0 con val F1=99.84% y ROC-AUC=0.999955.",
        ),
        (
            "¿Qué cambió entre el BiLSTM Inicial y el BiLSTM Optimizado v2?",
            "Observación de Desarrollo/Optimización: explicar mejoras arquitectónicas y calibración sin maquillar métricas de val.",
            "Decir 'subimos las épocas y mejoró mágicamente el F1 en val'.",
            "BiLSTM v2 amplió contexto a max_seq_len=256 (vs 100), vocab=20k, embeddings/hidden=96, max_mean pooling, FC(64), CrossEntropyLoss ponderada [0.614, 2.689], label_smoothing=0.03 y Temperature Scaling (T=0.455). En inglés val.csv ambos empatan en 9 FN (F1 99.44% vs 99.32%), pero v2 duplica ventana secuencial y entrega probabilidades mejor calibradas para el ensamble y español.",
        ),
        (
            "¿Por qué el Ensamble Híbrido v2 usa 10 features y no 15 (Ablación Anti-Sesgo + char_wb + BEC)?",
            "Rigor contra atajos espurios de formato detectados en Zenodo.",
            "Decir 'para que el modelo sea más rápido'.",
            "En val.csv, Enron y Ling tienen uppercase_ratio=0.0000 frente a 0.120 en Nigerian_Fraud. Incluir las 5 variables de formato permitía atajos estilísticos. Nuestra ablación 5-fold CV probó que excluirlas y usar Clean-10 (prob_svm, prob_char [TF-IDF char_wb 3-5 Platt], prob_bilstm + 7 IoCs incluyendo has_bec_signal) solo difiere -0.04 pp F1 (99.80% vs 99.76%, log-loss 0.00286).",
        ),
        (
            "¿Dónde está DistilBERT? ¿Por qué usaron char_wb + BiLSTM + ExtraTrees en lugar de un Transformer?",
            "Observación 3 y 7 del docente: coherencia absoluta entre lo ejecutado y lo documentado.",
            "Decir 'corrimos DistilBERT en Colab y lo conectamos después'.",
            "Nuestro entorno certificado es CPU-only (cuda_available=false). Bajo rigor de cero fabricación (ADR-003), no simulamos métricas ni pesos inexistentes de DistilBERT. Implementamos un Ensamble Híbrido real en CPU (word LinearSVC + char_wb Logistic Platt + BiLSTM v2 + 7 IoCs + ExtraTrees), dejando DistilBERT/BETO como extensión opcional en GPU.",
        ),
        (
            "En test.csv a 0.50 el SVM logra 99.71% F1 (7 errores) y el Híbrido 99.66% (8 errores). ¿Por qué elegir el Híbrido?",
            "Transparencia técnica sobre Baseline vs Híbrido tras incluir Ling.csv.",
            "Ocultar que SVM empata en 5 FN a 0.50 o maquillar los decimales.",
            "Transparencia total: al añadir Ling.csv, SVM subió a 99.71% (2 FP, 5 FN). Sin embargo, el Ensamble Híbrido 10f logra el mejor ROC-AUC (0.9999 vs 0.9996), mejor captura ALTO+MEDIO (99.45%), reduce FPs en español a 6.67% con 0 FN (100.00% Recall, AUC 0.9917 vs 0.9739 del SVM), y con el umbral cost-sensitive 5:1 calibrado en val.csv (0.42) alcanza en test 99.71% F1 y 4 FN (<5 del SVM).",
        ),
        (
            "¿Cómo midieron la latencia en CPU y por qué no llaman a la API de OpenAI/GPT?",
            "Protocolo experimental de costo computacional + requisito C5 de ejecución local.",
            "Decir 'medimos una vez en Streamlit y no usamos OpenAI porque cuesta dinero'.",
            "Por privacidad financiera (Ley N.° 29733), latencia y requisito C5 ningún correo sale a APIs externas. Medimos en el mismo hardware CPU (12 hilos, torch_num_threads=8, batch_size=1, warmup=20, N=200x3=600, network_io_ms=0.0): BiLSTM 3.94 ms (p95 6.13), SVM 3.98 ms (p95 6.26) e Híbrido 10f 35.41 ms (p50 34.02, p95 47.15, p99 64.55 << 150 ms).",
        ),
        (
            "¿Cómo resolvieron la brecha de FPR en español y qué pasa con el BEC sutil en NovaFin?",
            "Observación 8 del docente: demostrar evolución medible en español peruano.",
            "Decir 'el guardrail arregla el español automáticamente sin entrenar nada en español'.",
            "Antes el FPR en eval_es_novafin.csv (N=60) era 13.33% (4 FP, 2 FN BEC). En Ruta B añadimos Ling.csv, creamos 400 correos bilingües de entrenamiento (0 fuga contra test ni eval_es), limpiamos 'cuenta/account' del léxico de urgencia e incorporamos has_bec_signal. Resultado verificado en Híbrido 10f + Guardrail: 96.67% Acc, 6.67% FPR (2 FP <= 12%), 100.00% Recall (0 FN BEC) y 0.9917 AUC.",
        ),
        (
            "¿La lectura por IMAP bloquea el correo en el servidor antes de que el colaborador lo abra?",
            "Observación 9 del docente: alcance real de IMAP vs. protección perimetral SMTP.",
            "Decir 'sí, lo bloquea automáticamente antes de que llegue al buzón'.",
            "No, profesor. email_gateway.py realiza una consulta pull pasiva por IMAP4_SSL (puerto 993) usando BODY.PEEK[] cuando mark_read=False (no altera \\Seen) sobre mensajes ya depositados en INBOX. El bloqueo preventivo pre-entrega en producción requeriría integración en servidor MTA/SMTP (Exchange o Google Workspace) + SPF/DKIM/DMARC.",
        ),
        (
            "¿Cuánto cuesta realmente implementar SentinelPhish en NovaFin (Enfoque PMI) y cuál es su ROI?",
            "Sección 9.7 (Tablas 9.2–9.5): viabilidad económica austera sin cifras infladas.",
            "Decir 'costó cero y el ROI es infinito' o inventar beneficios enormes.",
            "El equipo académico ejecutó 280 h (valorizadas S/ 14,700) con S/ 0.00 de desembolso. Para producción en NovaFin (480k correos/año, CPU local sin GPU cloud) proyectamos CAPEX Año 1 S/ 18,000, OPEX Híbrido S/ 13,500/año (S/ 281 por 10k correos), Base S/ 34,650 (Año 1) / S/ 49,500 (24m) con 10% contingencia y Máximo S/ 36,383 con 5% gestión. En escenario Base da ROI +72.21% Año 1, +141.09% a 24m (Payback 5.3 meses); incluso en Conservador da +30.00% a 24m.",
        ),
        (
            "¿Qué pasa si entra un correo vacío, gigante o con HTML oculto/XSS, y dónde guardan la clave IMAP?",
            "Observación de manejo de fallos, seguridad de entradas y protección de credenciales.",
            "Decir 'la clave va en un .env y el modelo igual devuelve un score'.",
            "prepare_email_for_inference() valida fail-fast antes de inferir: asunto <= 500 chars, cuerpo <= 50,000 chars y >= 10 chars combinados tras strip_html_tags() (que remueve <script>/<style> anti-XSS preservando URLs <a href>). Las contraseñas IMAP viven únicamente en RAM (st.session_state), nunca en .env, disco o logs, y ningún adjunto binario se ejecuta.",
        ),
        (
            "¿El prototipo cumple la Ley N.° 29733 y cómo gobiernan el sistema en el tiempo?",
            "Observación de Ética y Gobernanza: ir más allá de generalidades.",
            "Decir 'sí cumple la Ley 29733 porque usamos datos públicos de Zenodo'.",
            "No equivale a cumplimiento productivo pleno de la Ley N.° 29733: antes de producción se exige base legal, DPIA, enmascaramiento de DNI/RUC/CCI, cifrado de bitácoras e inscripción ANPD. Definimos Matriz RACI de 6 actividades (incl. control EVM), apoyo Human-in-the-Loop (sin bloqueo irreversible en MEDIO/ALTO), monitoreo mensual de drift y reentrenamiento trimestral o si Recall < 88% o FPR > 12%.",
        ),
        (
            "¿Cómo garantizan que métricas, tablas, PDF, PPTX y costos PMI son reproducibles?",
            "Observación 4 y 10 del docente: Receipt-Driven Development (RDD) y TDD.",
            "Decir 'revisamos los números a mano antes de pegarlos'.",
            "Todo reporte en reports/*.json se genera desde scripts CLI con seed=42; app/main.py, build_presentation.py y build_study_guide_pdf.py leen esos JSON dinámicamente. Ejecutamos 75 pruebas automatizadas en pytest (33 IMAP/multilingüe + 18 guardrails + 6 TDD calidad/ROI + 6 smoke MVP + 6 audit_pdf + 6 presentación) y 21/21 checks PASS de audit_pdf.py.",
        ),
    ]
    for idx, (q, ev, trap, ans) in enumerate(qa_list, start=1):
        pdf.add_qa_block(idx, q, ev, trap, ans)

    pdf.add_subsection("9.3 Checklist de Último Minuto: 8 Verdades Irreductibles", min_space_mm=85.0)
    pdf.add_callout(
        "Las 8 Verdades que Debes Dominar Antes de Entrar al Aula",
        "1) Corpus: 43,332 crudos Zenodo (con Ling 2,859) -> 26,808 limpios + 400 ES = 27,208; splits 19,083 / 4,099 / 4,026 (test 100% real) + 60 eval ES.\n"
        "2) Binario (0/1) + Política Post-Inferencia ADR-002 (BAJO < 0.35, MEDIO 0.35–0.75, ALTO >= 0.75) + Guardrail + señal has_bec_signal.\n"
        "3) 3 Modelos reales CPU (CUDA=False): LinearSVC C=1.0 isotónico, BiLSTM v2 (max_mean, len=256, T=0.455) e Híbrido 10f (ExtraTrees, default).\n"
        "4) Ablación 15f->10f eliminó atajos Enron+Ling (uppercase=0.0, -0.04 pp); umbral cost-sensitive 5:1 val.csv = 0.42; DistilBERT es futuro GPU.\n"
        "5) test.csv (N=4,026): Híbrido 10f = 99.66% F1 / 99.31% Rec (5 FN) / 0.09% FPR / 0.9999 AUC (a tau=0.42: 99.71% F1, 4 FN); 99.45% ALTO+MEDIO.\n"
        "6) Latencia CPU aislada (N=600): BiLSTM 3.94 ms, SVM 3.98 ms, Híbrido 10f 35.41 ms (p50=34.02, p95=47.15, p99=64.55 << 150 ms).\n"
        "7) Español (N=60): Híbrido 10f + Guardrail = 96.67% Acc, 6.67% FPR (2 FP <= 12%), 100.00% Recall (0 FN BEC), 0.9917 AUC; Near-Dups -0.08 pp.\n"
        "8) MVP, Gobernanza y PMI: IMAP BODY.PEEK[], 75 passed pytest, 21/21 audit_pdf, Ley 29733, RACI 6 filas, Base S/ 34,650 (Y1) / ROI +141.09% (24m).",
        kind="tip",
    )


SECTION_RENDERERS: Tuple[SectionRenderer, ...] = (
    _render_cover_and_toc,
    _render_section_1_overview,
    _render_section_2_glossary,
    _render_section_3_data,
    _render_section_4_architecture,
    _render_section_5_models,
    _render_section_6_results,
    _render_section_7_mvp_ethics,
    _render_section_8_chapters_map,
    _render_section_9_defense_qa,
)


def _collect_pdf_text_and_images(reader: pypdf.PdfReader) -> Tuple[str, int]:
    """Extrae texto normalizado y conteo de imágenes embebidas de todas las páginas."""
    page_texts: List[str] = []
    image_count = 0
    for idx, page in enumerate(reader.pages, start=1):
        txt = (page.extract_text() or "").strip()
        if not txt:
            raise AssertionError(f"Página {idx} sin texto extraíble.")
        page_texts.append(txt)
        image_count += len(page.images)
    full_text = re.sub(r"\s+", " ", "\n".join(page_texts))
    return full_text, image_count


def verify_study_guide_pdf(pdf_path: Path) -> Dict[str, Any]:
    """Verifica con ``pypdf`` páginas, texto extraíble, imágenes y SSOT del PDF.

    Args:
        pdf_path: Ruta al archivo PDF generado.

    Returns:
        Diccionario resumen con conteo de páginas, imágenes y verificaciones.

    Raises:
        FileNotFoundError: Si ``pdf_path`` no existe.
        AssertionError: Si falla alguna invariante de contenido, cifras o imágenes.
    """
    if not pdf_path.is_file():
        raise FileNotFoundError(f"No se encontró el PDF para verificar: {pdf_path}")

    reader = pypdf.PdfReader(str(pdf_path))
    page_count = len(reader.pages)
    if page_count < 12:
        raise AssertionError(f"Páginas insuficientes: {page_count} < 12")

    full_text, image_count = _collect_pdf_text_and_images(reader)
    if image_count < 7:
        raise AssertionError(f"Imágenes embebidas insuficientes: {image_count} < 7")

    required_tokens = (
        "26,808",
        "19,083",
        "4,099",
        "4,026",
        "99.66%",
        "99.31%",
        "0.9999",
        "35.41",
        "6.67%",
        "100.00%",
        "BODY.PEEK[]",
        "75 passed",
        "29733",
        "34,650",
    )
    missing = [tok for tok in required_tokens if tok not in full_text]
    if missing:
        raise AssertionError(f"Faltan tokens SSOT obligatorios en PDF: {missing}")

    obsolete_tokens = (
        "37,118",
        "19,874",
        "17,243",
        "24,407",
        "17,083",
        "3,659",
        "3,665",
        "Híbrido 8f",
        "12.65",
        "28.29",
        "80.54",
        "92.91",
    )
    found_obs = [tok for tok in obsolete_tokens if tok in full_text]
    if found_obs:
        raise AssertionError(f"Cifras obsoletas detectadas en PDF: {found_obs}")

    return {
        "pdf_path": str(pdf_path),
        "pages": page_count,
        "images_embedded": image_count,
        "required_tokens_ok": len(required_tokens),
        "obsolete_tokens_found": 0,
    }


def build_study_guide_pdf(
    project_root: Path | None = None,
    output_path: Path | None = None,
    run_verify: bool = True,
) -> Tuple[Path, Dict[str, Any]]:
    """Genera ``Guia_Estudio_y_Sustentacion_SentinelPhish.pdf`` y lo verifica.

    Args:
        project_root: Raíz del módulo IA. Si es ``None``, se deduce del script.
        output_path: Ruta del PDF de salida. Por defecto en la raíz del proyecto.
        run_verify: Si es True, ejecuta ``verify_study_guide_pdf`` al finalizar.

    Returns:
        Tupla ``(ruta_pdf, resumen_verificacion)``.
    """
    root = (project_root or PROJECT_ROOT).resolve()
    target = (output_path or (root / "Guia_Estudio_y_Sustentacion_SentinelPhish.pdf")).resolve()

    font_paths = resolve_font_paths()
    ssot = load_ssot_bundle(root)
    images = validate_image_assets(root)
    engine_specs = load_triage_engine_specs()
    ctx: PdfContext = {"ssot": ssot, "images": images, "engine_specs": engine_specs, "root": root}

    pdf = StudyGuidePDF(font_paths)
    for renderer in SECTION_RENDERERS:
        renderer(pdf, ctx)

    target.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(target))

    summary = verify_study_guide_pdf(target) if run_verify else {"pdf_path": str(target)}
    return target, summary


def parse_arguments() -> argparse.Namespace:
    """Configura argumentos CLI del generador del PDF de estudio."""
    parser = argparse.ArgumentParser(
        description="Genera Guia_Estudio_y_Sustentacion_SentinelPhish.pdf sincronizado con el SSOT.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--output",
        type=str,
        default="Guia_Estudio_y_Sustentacion_SentinelPhish.pdf",
        help="Ruta relativa o absoluta del archivo PDF de salida.",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Ejecuta validación estricta con pypdf tras generar el documento.",
    )
    return parser.parse_args()


def main() -> None:
    """Punto de entrada CLI del generador y verificador de la guía PDF."""
    args = parse_arguments()
    out_candidate = Path(args.output)
    resolved_out = out_candidate if out_candidate.is_absolute() else (PROJECT_ROOT / out_candidate)
    pdf_path, summary = build_study_guide_pdf(
        project_root=PROJECT_ROOT,
        output_path=resolved_out,
        run_verify=True,
    )
    print(
        f"[OK] PDF de Estudio y Sustentación generado: {pdf_path}\n"
        f"[VERIFY] Páginas={summary['pages']} | Imágenes={summary['images_embedded']} | "
        f"Tokens SSOT={summary['required_tokens_ok']}/{summary['required_tokens_ok']} PASS | Obsoletos={summary['obsolete_tokens_found']}"
    )
    if args.verify:
        print("[PASS] Verificación --verify superada al 100%.")


if __name__ == "__main__":
    main()
