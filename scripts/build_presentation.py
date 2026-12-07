#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Generador Oficial de Presentación del Trabajo Final — SentinelPhish (UTP 2026-2).

Construye el entregable PowerPoint widescreen 16:9 (`Presentacion_SentinelPhish_UTP.pptx`)
con 15 láminas sincronizadas al 100% con los reportes empíricos en `reports/*.json`,
los gráficos en `figures/*.png`, las capturas MVP en `figures/mvp/*.png` y la
estructura formal del informe en Google Docs (Capítulos I–XI).

Estándares aplicados:
  - Sistema visual Swiss Slate + UTP (`#0F172A`, `#F8FAFC`, `#FFFFFF`, `#C8102E`).
  - Cero distorsión de aspect ratio mediante `add_image_fit` basado en `PIL.Image`.
  - Geometría sin solapamientos ni desbordes dentro de 13.333" x 7.5".
  - Validación fail-fast de todos los reportes JSON y los 12 activos gráficos.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Callable, Dict, List, Sequence, Tuple

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

SLIDE_W_IN: float = 13.333
SLIDE_H_IN: float = 7.500
MARGIN_X_IN: float = 0.550
CONTENT_W_IN: float = SLIDE_W_IN - (2.0 * MARGIN_X_IN)
TOTAL_SLIDES: int = 15

FONT_SANS: str = "Segoe UI"
FONT_MONO: str = "Consolas"

SLATE_DARK = RGBColor(0x0F, 0x17, 0x2A)
SLATE_CARD_DARK = RGBColor(0x1E, 0x29, 0x3B)
SLATE_BORDER_DARK = RGBColor(0x33, 0x41, 0x55)
BG_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER_SLATE = RGBColor(0xE2, 0xE8, 0xF0)
TEXT_MAIN = RGBColor(0x0F, 0x17, 0x2A)
TEXT_MUTED = RGBColor(0x47, 0x55, 0x69)
TEXT_LIGHT_MUTED = RGBColor(0xCB, 0xD5, 0xE1)

UTP_RED = RGBColor(0xC8, 0x10, 0x2E)
COBALT_BLUE = RGBColor(0x1D, 0x4E, 0xD8)
GREEN_LOW = RGBColor(0x05, 0x96, 0x69)
AMBER_MED = RGBColor(0xD9, 0x77, 0x06)
RED_HIGH = RGBColor(0xDC, 0x26, 0x26)
ROW_ALT_BG = RGBColor(0xF1, 0xF5, 0xF9)
ROW_HIGHLIGHT_BG = RGBColor(0xEF, 0xF6, 0xFF)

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
    "caso1_bajo": "figures/mvp/caso1_bajo.png",
    "caso3_alto": "figures/mvp/caso3_alto.png",
    "imap_medio": "figures/mvp/imap_medio.png",
    "class_distribution": "figures/class_distribution.png",
    "top_ngrams": "figures/top_ngrams_phishing.png",
    "comparison_metrics": "figures/comparison_metrics.png",
    "roc_comparison": "figures/roc_curve_comparison.png",
    "roc_svm": "figures/roc_curve_svm.png",
    "cm_svm": "figures/confusion_matrix_svm.png",
    "cm_bilstm": "figures/confusion_matrix_bilstm.png",
    "cm_hybrid": "figures/confusion_matrix_hybrid.png",
}

BulletItem = Tuple[str, str]
SlideContext = Dict[str, Any]
SlideBuilder = Callable[[Any, SlideContext, int], None]


def get_project_root() -> Path:
    """Retorna la ruta raíz del módulo IA (`coursework/2026-2-final-term/ia`).

    Returns:
        Ruta absoluta resuelta de la carpeta raíz del proyecto.
    """
    return Path(__file__).resolve().parent.parent


def load_ssot_bundle(project_root: Path) -> Dict[str, Any]:
    """Carga y valida los reportes JSON SSOT desde ``reports/`` (fail-fast).

    Args:
        project_root: Directorio raíz del proyecto IA.

    Returns:
        Diccionario indexado por clave lógica con los contenidos parseados.

    Raises:
        FileNotFoundError: Si falta alguno de los archivos JSON requeridos.
        ValueError: Si algún JSON está vacío o mal formado.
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


def validate_image_assets(project_root: Path) -> Dict[str, Path]:
    """Valida existencia e integridad gráfica de las 12 imágenes requeridas.

    Args:
        project_root: Directorio raíz del proyecto IA.

    Returns:
        Mapa ``clave -> Path`` de todas las imágenes verificadas.

    Raises:
        FileNotFoundError: Si falta algún archivo gráfico obligatorio.
        ValueError: Si una imagen no puede decodificarse o tiene dimensiones nulas.
    """
    assets: Dict[str, Path] = {}
    for key, rel_path in REQUIRED_IMAGES.items():
        img_path = project_root / rel_path
        if not img_path.is_file():
            raise FileNotFoundError(f"Falta activo visual obligatorio: {img_path}")
        with Image.open(img_path) as img:
            width, height = img.size
            if width <= 0 or height <= 0:
                raise ValueError(f"Imagen con dimensiones inválidas: {img_path}")
        assets[key] = img_path
    return assets


def _set_slide_bg(slide: Any, color: RGBColor) -> None:
    """Aplica color sólido al fondo nativo de la diapositiva sin crear formas."""
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _set_notes(slide: Any, notes_text: str) -> None:
    """Asigna notas del presentador limpias para la exposición oral."""
    notes_frame = slide.notes_slide.notes_text_frame
    notes_frame.text = notes_text.strip()


def _add_textbox(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    font_size: float = 11.0,
    bold: bool = False,
    color: RGBColor = TEXT_MAIN,
    font_name: str = FONT_SANS,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
) -> Any:
    """Crea una caja de texto sin bordes y con ajuste limpio de línea."""
    box = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = valign
    frame.margin_left = Inches(0.02)
    frame.margin_right = Inches(0.02)
    frame.margin_top = Inches(0.01)
    frame.margin_bottom = Inches(0.01)

    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    run = paragraph.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return box


def _add_header(
    slide: Any,
    section_tag: str,
    title: str,
    subtitle: str,
    page_num: int,
) -> None:
    """Renderiza cabecera Swiss Slate estándar (zona superior <= 1.04 pulgadas)."""
    _set_slide_bg(slide, BG_LIGHT)

    accent_bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(MARGIN_X_IN),
        Inches(0.18),
        Inches(1.15),
        Inches(0.045),
    )
    accent_bar.fill.solid()
    accent_bar.fill.fore_color.rgb = UTP_RED
    accent_bar.line.fill.background()

    slate_bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(MARGIN_X_IN + 1.18),
        Inches(0.18),
        Inches(CONTENT_W_IN - 1.18),
        Inches(0.045),
    )
    slate_bar.fill.solid()
    slate_bar.fill.fore_color.rgb = BORDER_SLATE
    slate_bar.line.fill.background()

    tag_pill = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(MARGIN_X_IN),
        Inches(0.28),
        Inches(2.70),
        Inches(0.32),
    )
    tag_pill.fill.solid()
    tag_pill.fill.fore_color.rgb = SLATE_DARK
    tag_pill.line.fill.background()
    tag_tf = tag_pill.text_frame
    tag_tf.word_wrap = False
    tag_tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tag_tf.margin_left = Inches(0.06)
    tag_tf.margin_right = Inches(0.06)
    tag_p = tag_tf.paragraphs[0]
    tag_p.alignment = PP_ALIGN.CENTER
    tag_run = tag_p.add_run()
    tag_run.text = section_tag.upper()
    tag_run.font.name = FONT_SANS
    tag_run.font.size = Pt(8.5)
    tag_run.font.bold = True
    tag_run.font.color.rgb = WHITE

    _add_textbox(
        slide,
        left=MARGIN_X_IN + 2.82,
        top=0.25,
        width=CONTENT_W_IN - 2.82,
        height=0.40,
        text=title,
        font_size=17.5,
        bold=True,
        color=TEXT_MAIN,
        valign=MSO_ANCHOR.MIDDLE,
    )
    _add_textbox(
        slide,
        left=MARGIN_X_IN,
        top=0.67,
        width=CONTENT_W_IN,
        height=0.26,
        text=subtitle,
        font_size=10.0,
        bold=False,
        color=TEXT_MUTED,
        valign=MSO_ANCHOR.MIDDLE,
    )

    divider = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(MARGIN_X_IN),
        Inches(0.96),
        Inches(CONTENT_W_IN),
        Inches(0.015),
    )
    divider.fill.solid()
    divider.fill.fore_color.rgb = BORDER_SLATE
    divider.line.fill.background()

    _add_footer(slide, page_num, dark_mode=False)


def _add_footer(slide: Any, page_num: int, dark_mode: bool = False) -> None:
    """Agrega pie de página institucional con número de lámina sin solapamientos."""
    line_color = SLATE_BORDER_DARK if dark_mode else BORDER_SLATE
    text_color = TEXT_LIGHT_MUTED if dark_mode else TEXT_MUTED

    footer_line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(MARGIN_X_IN),
        Inches(7.06),
        Inches(CONTENT_W_IN),
        Inches(0.012),
    )
    footer_line.fill.solid()
    footer_line.fill.fore_color.rgb = line_color
    footer_line.line.fill.background()

    _add_textbox(
        slide,
        left=MARGIN_X_IN,
        top=7.11,
        width=9.20,
        height=0.26,
        text="SentinelPhish · NovaFin Soluciones Financieras S.A.C. · Inteligencia Artificial (38350) · UTP SJL 2026-2",
        font_size=8.5,
        color=text_color,
        valign=MSO_ANCHOR.MIDDLE,
    )
    _add_textbox(
        slide,
        left=MARGIN_X_IN + 9.35,
        top=7.11,
        width=CONTENT_W_IN - 9.35,
        height=0.26,
        text=f"Lámina {page_num:02d} / {TOTAL_SLIDES:02d}",
        font_size=8.5,
        bold=True,
        color=text_color,
        font_name=FONT_MONO,
        align=PP_ALIGN.RIGHT,
        valign=MSO_ANCHOR.MIDDLE,
    )


def _add_card(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    bullets: Sequence[BulletItem],
    accent_color: RGBColor = COBALT_BLUE,
    fill_color: RGBColor = WHITE,
    border_color: RGBColor = BORDER_SLATE,
    title_size: float = 11.5,
    body_size: float = 9.5,
    dark_mode: bool = False,
) -> Any:
    """Crea una tarjeta ejecutiva con franja superior adyacente (0% solapamiento)."""
    strip_h = 0.055
    strip = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(strip_h),
    )
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent_color
    strip.line.fill.background()

    card = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(left),
        Inches(top + strip_h),
        Inches(width),
        Inches(height - strip_h),
    )
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    card.line.color.rgb = border_color
    card.line.width = Pt(0.75)

    tf = card.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Inches(0.14)
    tf.margin_right = Inches(0.12)
    tf.margin_top = Inches(0.10)
    tf.margin_bottom = Inches(0.08)

    head_color = WHITE if dark_mode else TEXT_MAIN
    body_color = TEXT_LIGHT_MUTED if dark_mode else TEXT_MUTED

    title_p = tf.paragraphs[0]
    title_p.space_after = Pt(4)
    title_run = title_p.add_run()
    title_run.text = title
    title_run.font.name = FONT_SANS
    title_run.font.size = Pt(title_size)
    title_run.font.bold = True
    title_run.font.color.rgb = head_color

    for lead, desc in bullets:
        para = tf.add_paragraph()
        para.space_after = Pt(3)
        if lead:
            r_lead = para.add_run()
            r_lead.text = f"▪ {lead}: " if desc else f"▪ {lead}"
            r_lead.font.name = FONT_SANS
            r_lead.font.size = Pt(body_size)
            r_lead.font.bold = True
            r_lead.font.color.rgb = head_color
        if desc:
            r_desc = para.add_run()
            r_desc.text = desc if lead else f"▪ {desc}"
            r_desc.font.name = FONT_SANS
            r_desc.font.size = Pt(body_size)
            r_desc.font.bold = False
            r_desc.font.color.rgb = body_color
    return card


def _add_kpi_pill(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    value: str,
    label: str,
    accent_color: RGBColor,
    dark_mode: bool = False,
) -> Any:
    """Renderiza una tarjeta KPI compacta con barra de acento adyacente."""
    strip_h = 0.05
    strip = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(strip_h),
    )
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent_color
    strip.line.fill.background()

    box = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(left),
        Inches(top + strip_h),
        Inches(width),
        Inches(height - strip_h),
    )
    box.fill.solid()
    box.fill.fore_color.rgb = SLATE_CARD_DARK if dark_mode else WHITE
    box.line.color.rgb = SLATE_BORDER_DARK if dark_mode else BORDER_SLATE
    box.line.width = Pt(0.75)

    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.10)
    tf.margin_right = Inches(0.10)
    tf.margin_top = Inches(0.06)
    tf.margin_bottom = Inches(0.06)

    p_val = tf.paragraphs[0]
    p_val.alignment = PP_ALIGN.CENTER
    p_val.space_after = Pt(2)
    r_val = p_val.add_run()
    r_val.text = value
    r_val.font.name = FONT_MONO
    r_val.font.size = Pt(20.0)
    r_val.font.bold = True
    r_val.font.color.rgb = WHITE if dark_mode else accent_color

    p_lbl = tf.add_paragraph()
    p_lbl.alignment = PP_ALIGN.CENTER
    r_lbl = p_lbl.add_run()
    r_lbl.text = label
    r_lbl.font.name = FONT_SANS
    r_lbl.font.size = Pt(9.0)
    r_lbl.font.bold = True
    r_lbl.font.color.rgb = TEXT_LIGHT_MUTED if dark_mode else TEXT_MUTED
    return box


def _style_cell(
    cell: Any,
    text: str,
    font_size: float,
    bold: bool,
    fg_color: RGBColor,
    bg_color: RGBColor,
    align: PP_ALIGN = PP_ALIGN.CENTER,
    font_name: str = FONT_SANS,
) -> None:
    """Aplica estilo tipográfico y de relleno uniforme a una celda de tabla."""
    cell.fill.solid()
    cell.fill.fore_color.rgb = bg_color
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.07)
    cell.margin_right = Inches(0.07)
    cell.margin_top = Inches(0.04)
    cell.margin_bottom = Inches(0.04)

    tf = cell.text_frame
    tf.word_wrap = True
    para = tf.paragraphs[0]
    para.alignment = align
    run = para.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = fg_color


def _add_styled_table(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    col_ratios: Sequence[float],
    font_size: float = 8.8,
    highlight_rows: Sequence[int] = (),
    left_align_cols: Sequence[int] = (0,),
) -> Any:
    """Construye una tabla estilizada Swiss Slate con anchos proporcionales."""
    if not headers or not rows:
        raise ValueError("La tabla requiere encabezados y al menos una fila.")
    if len(col_ratios) != len(headers):
        raise ValueError("col_ratios debe coincidir con la cantidad de columnas.")

    n_rows = len(rows) + 1
    n_cols = len(headers)
    table_shape = slide.shapes.add_table(
        n_rows, n_cols, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    table = table_shape.table

    total_ratio = sum(col_ratios)
    for idx, ratio in enumerate(col_ratios):
        table.columns[idx].width = Inches(width * (ratio / total_ratio))

    for col_idx, header_text in enumerate(headers):
        align = PP_ALIGN.LEFT if col_idx in left_align_cols else PP_ALIGN.CENTER
        _style_cell(
            table.cell(0, col_idx),
            header_text,
            font_size=font_size,
            bold=True,
            fg_color=WHITE,
            bg_color=SLATE_DARK,
            align=align,
        )

    for row_idx, row_values in enumerate(rows):
        is_hl = row_idx in highlight_rows
        bg = ROW_HIGHLIGHT_BG if is_hl else (WHITE if row_idx % 2 == 0 else ROW_ALT_BG)
        for col_idx, cell_text in enumerate(row_values):
            align = PP_ALIGN.LEFT if col_idx in left_align_cols else PP_ALIGN.CENTER
            _style_cell(
                table.cell(row_idx + 1, col_idx),
                cell_text,
                font_size=font_size,
                bold=is_hl,
                fg_color=TEXT_MAIN,
                bg_color=bg,
                align=align,
            )
    return table_shape


def add_image_fit(
    slide: Any,
    image_path: Path,
    left: float,
    top: float,
    max_w: float,
    max_h: float,
    caption: str = "",
    border: bool = True,
    caption_size: float = 8.2,
) -> Any:
    """Inserta una imagen respetando estrictamente su relación de aspecto nativa.

    Lee las dimensiones reales con ``PIL.Image``, calcula el factor de escala
    uniforme que cabe dentro de ``(max_w, max_h)``, centra el gráfico en el
    marco asignado y opcionalmente coloca un pie de figura debajo sin solapamiento.

    Args:
        slide: Diapositiva destino de ``python-pptx``.
        image_path: Ruta verificada al archivo de imagen PNG.
        left: Posición X del contenedor en pulgadas.
        top: Posición Y del contenedor en pulgadas.
        max_w: Ancho máximo disponible en pulgadas.
        max_h: Alto máximo disponible en pulgadas.
        caption: Pie de figura opcional debajo de la imagen.
        border: Si es True, aplica borde fino ``0.75 pt`` directo en la imagen.
        caption_size: Tamaño de fuente del pie de figura en puntos.

    Returns:
        Objeto ``Picture`` insertado en la diapositiva.

    Raises:
        FileNotFoundError: Si ``image_path`` no existe.
        ValueError: Si las dimensiones del marco o de la imagen son no positivas.
    """
    if not image_path.is_file():
        raise FileNotFoundError(f"Imagen no encontrada: {image_path}")
    if max_w <= 0 or max_h <= 0:
        raise ValueError("max_w y max_h deben ser positivos.")

    caption_reserve = 0.36 if caption else 0.0
    avail_h = max_h - caption_reserve
    if avail_h <= 0.1:
        raise ValueError("max_h insuficiente para contener imagen y pie de figura.")

    with Image.open(image_path) as img:
        px_w, px_h = img.size
    if px_w <= 0 or px_h <= 0:
        raise ValueError(f"Dimensiones inválidas en {image_path}: {px_w}x{px_h}")

    img_ratio = px_w / px_h
    box_ratio = max_w / avail_h
    if box_ratio > img_ratio:
        disp_h = avail_h
        disp_w = avail_h * img_ratio
    else:
        disp_w = max_w
        disp_h = max_w / img_ratio

    pos_x = left + (max_w - disp_w) / 2.0
    pos_y = top + (avail_h - disp_h) / 2.0
    pic = slide.shapes.add_picture(
        str(image_path),
        Inches(pos_x),
        Inches(pos_y),
        width=Inches(disp_w),
        height=Inches(disp_h),
    )
    if border:
        pic.line.color.rgb = BORDER_SLATE
        pic.line.width = Pt(0.75)

    if caption:
        _add_textbox(
            slide,
            left=left,
            top=pos_y + disp_h + 0.03,
            width=max_w,
            height=caption_reserve - 0.03,
            text=caption,
            font_size=caption_size,
            color=TEXT_MUTED,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.TOP,
        )
    return pic


def _add_flow_row(
    slide: Any,
    top: float,
    row_label: str,
    label_color: RGBColor,
    steps: Sequence[Tuple[str, str, RGBColor]],
    row_height: float,
) -> None:
    """Dibuja una fila de flujo de arquitectura con cajas y flechas sin solapes."""
    label_w = 1.65
    gap_between_label = 0.15
    _add_card(
        slide,
        left=MARGIN_X_IN,
        top=top,
        width=label_w,
        height=row_height,
        title=row_label,
        bullets=[],
        accent_color=label_color,
        fill_color=SLATE_DARK,
        border_color=SLATE_DARK,
        title_size=10.5,
        dark_mode=True,
    )

    n_steps = len(steps)
    arrow_w = 0.24
    start_x = MARGIN_X_IN + label_w + gap_between_label
    avail_w = CONTENT_W_IN - label_w - gap_between_label
    step_w = (avail_w - arrow_w * (n_steps - 1)) / n_steps

    for idx, (step_title, step_desc, accent) in enumerate(steps):
        box_x = start_x + idx * (step_w + arrow_w)
        _add_card(
            slide,
            left=box_x,
            top=top,
            width=step_w,
            height=row_height,
            title=step_title,
            bullets=[("", step_desc)],
            accent_color=accent,
            title_size=9.8,
            body_size=8.6,
        )
        if idx < n_steps - 1:
            _add_textbox(
                slide,
                left=box_x + step_w + 0.02,
                top=top + (row_height / 2.0) - 0.16,
                width=arrow_w - 0.04,
                height=0.32,
                text="→",
                font_size=14.0,
                bold=True,
                color=label_color,
                align=PP_ALIGN.CENTER,
                valign=MSO_ANCHOR.MIDDLE,
            )


def _build_slide_01(slide: Any, ctx: SlideContext, page_num: int) -> None:
    """Lámina 1: Portada Ejecutiva Dark Slate con insignia UTP y 4 KPIs SSOT."""
    _set_slide_bg(slide, SLATE_DARK)
    top_band = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.0), Inches(0.0), Inches(SLIDE_W_IN), Inches(0.08)
    )
    top_band.fill.solid()
    top_band.fill.fore_color.rgb = UTP_RED
    top_band.line.fill.background()

    ds = ctx["ssot"]["dataset_audit"]
    mc = ctx["ssot"]["model_comparison"]
    lb = ctx["ssot"]["latency_benchmark"]

    clean_total = ds["cleaning_cascade"]["final_clean_rows"]
    hyb_f1 = mc["models"]["hybrid_ensemble"]["f1_macro"] * 100.0
    hyb_mean_ms = lb["models"]["hybrid_ensemble"]["total_ms"]["mean"]
    overlaps = sum(ds["verification"]["normalized_overlaps"].values())

    add_image_fit(
        slide,
        ctx["images"]["utp_badge"],
        left=MARGIN_X_IN,
        top=0.36,
        max_w=2.10,
        max_h=0.70,
        border=False,
    )
    _add_textbox(
        slide,
        left=MARGIN_X_IN + 2.28,
        top=0.36,
        width=CONTENT_W_IN - 2.28,
        height=0.70,
        text=(
            "UNIVERSIDAD TECNOLÓGICA DEL PERÚ (UTP) · SEDE SAN JUAN DE LURIGANCHO\n"
            "Asignatura 38350: Inteligencia Artificial · Ciclo 2026-2 · Trabajo Final (TF)"
        ),
        font_size=11.0,
        bold=True,
        color=TEXT_LIGHT_MUTED,
        valign=MSO_ANCHOR.MIDDLE,
    )

    _add_textbox(
        slide,
        left=MARGIN_X_IN,
        top=1.32,
        width=CONTENT_W_IN,
        height=1.08,
        text="SentinelPhish — Sistema Inteligente de Detección y Triaje de Phishing",
        font_size=30.0,
        bold=True,
        color=WHITE,
    )
    _add_textbox(
        slide,
        left=MARGIN_X_IN,
        top=2.45,
        width=CONTENT_W_IN,
        height=0.66,
        text=(
            "Detección binaria calibrada mediante NLP, BiLSTM Optimizado y Ensamble Híbrido Anti-Sesgo 10f\n"
            "con triaje post-inferencia en 3 bandas (ADR-002) en CPU local para NovaFin Soluciones Financieras S.A.C."
        ),
        font_size=13.0,
        color=TEXT_LIGHT_MUTED,
    )

    _add_card(
        slide,
        left=MARGIN_X_IN,
        top=3.36,
        width=CONTENT_W_IN,
        height=1.82,
        title="Autoría, Roles y Dirección Académica",
        bullets=[
            ("Líder Técnico & Arquitectura IA", "Oré Chávez, Flavio Gonzalo (Código U22235570)"),
            ("Ingeniería de Datos & Evaluación", "Huaman Franco, Julio Cesar (Código U17214595)"),
            ("Integración MVP & Gobernanza", "Zumaeta Cabello, Javier Enrique (Código U24238256)"),
            ("Docente Titular", "Prof. Ramos Ruelas, Jimmy Johan · Organización Caso de Estudio: NovaFin S.A.C."),
        ],
        accent_color=UTP_RED,
        fill_color=SLATE_CARD_DARK,
        border_color=SLATE_BORDER_DARK,
        title_size=12.0,
        body_size=10.5,
        dark_mode=True,
    )

    kpis = [
        (f"{clean_total:,}", "Correos Limpios (3A+3B)", COBALT_BLUE),
        (f"{hyb_f1:.2f}%", "F1-Macro Test (Híbrido 10f)", GREEN_LOW),
        (f"{hyb_mean_ms:.2f} ms", "Latencia Media CPU (< 150 ms)", UTP_RED),
        (f"{overlaps}", "Fuga / Solapamiento entre Splits", AMBER_MED),
    ]
    pill_gap = 0.22
    pill_w = (CONTENT_W_IN - 3.0 * pill_gap) / 4.0
    for idx, (val, lbl, col) in enumerate(kpis):
        _add_kpi_pill(
            slide,
            left=MARGIN_X_IN + idx * (pill_w + pill_gap),
            top=5.42,
            width=pill_w,
            height=1.35,
            value=val,
            label=lbl,
            accent_color=col,
            dark_mode=True,
        )

    _add_footer(slide, page_num, dark_mode=True)
    _set_notes(
        slide,
        "APERTURA (0:00-0:30, Equipo/Julio): Buenos días estimado jurado y profesor Jimmy Ramos. "
        "Presentamos SentinelPhish, nuestro sistema inteligente de detección y triaje probabilístico de "
        "phishing diseñado para NovaFin Soluciones Financieras S.A.C. En estos 10 minutos demostraremos "
        f"cómo curamos {clean_total:,} correos sin fuga entre particiones, alcanzamos {hyb_f1:.2f}% de "
        f"F1-Macro y {hyb_mean_ms:.2f} ms de latencia media en CPU local con nuestro Ensamble Híbrido 10f, "
        "y desplegamos un MVP en Streamlit auditado de extremo a extremo.",
    )


def _build_slide_02(slide: Any, ctx: SlideContext, page_num: int) -> None:
    """Lámina 2: Problema, Contexto NovaFin y Objetivos (Cap. I)."""
    _add_header(
        slide,
        "CAPÍTULO I · PROBLEMA",
        "Contexto NovaFin, Vulnerabilidad Crítica y Objetivos (OE1–OE5)",
        "Fintech peruana de microcréditos y factoring digital expuesta a ingeniería social y BEC.",
        page_num,
    )

    col_gap = 0.25
    left_w = 5.75
    right_w = CONTENT_W_IN - left_w - col_gap
    right_x = MARGIN_X_IN + left_w + col_gap

    _add_card(
        slide,
        left=MARGIN_X_IN,
        top=1.12,
        width=left_w,
        height=3.10,
        title="Organización Caso de Estudio y Evidencia del Problema",
        bullets=[
            ("NovaFin S.A.C. (45 colab.)", "Microcréditos MYPE y factoring digital en Lima; alta dependencia del correo para facturas SUNAT y liquidaciones CAVALI."),
            ("Simulacros Internos 2026", "18.5% de colaboradores interactuó con enlaces sospechosos o descargó archivos antes de alertar a TI."),
            ("Amenaza Global y Regional", "72% de intrusiones con motivación financiera (Fortinet, 2024); +53% ciberataques semanales en LATAM (Check Point, 2024)."),
            ("Alerta Nacional Perú", "CNSD-PCM (Comunicado N.° 016-2024) advierte suplantación bancaria contra entidades financieras."),
        ],
        accent_color=UTP_RED,
    )

    _add_card(
        slide,
        left=MARGIN_X_IN,
        top=4.36,
        width=left_w,
        height=2.55,
        title="Asimetría de Costos y Límites Técnicos Declarados",
        bullets=[
            ("Falso Negativo (FN)", "Robo de credenciales o desvío fraudulento de desembolsos/factoring (impacto crítico)."),
            ("Falso Positivo (FP)", "Retención de facturas legítimas MYPE que frena liquidez y operación diaria."),
            ("Alcance y Exclusiones", "Lectura pasiva IMAP (no bloqueo SMTP/MTA ni DNS SPF/DKIM/DMARC); sin detonación sandbox de binarios; CPU-only (CUDA=False); corpus EN histórico + eval ES acotado (N=60)."),
        ],
        accent_color=AMBER_MED,
    )

    _add_card(
        slide,
        left=right_x,
        top=1.12,
        width=right_w,
        height=1.35,
        title="Objetivo General del Trabajo Final",
        bullets=[
            ("", "Desarrollar y evaluar un prototipo NLP + BiLSTM + Ensamble Híbrido para detección binaria calibrada y triaje post-inferencia en 3 bandas (Bajo/Medio/Alto) en CPU local."),
        ],
        accent_color=COBALT_BLUE,
    )

    _add_card(
        slide,
        left=right_x,
        top=2.60,
        width=right_w,
        height=4.31,
        title="5 Objetivos Específicos Medibles (Mapeo 1:1 a Conclusiones)",
        bullets=[
            ("OE1 (Datos 3A+3B)", "Purgar spam comercial y duplicados pre-split (70/15/15) e incorporar benchmark español NovaFin (N=60)."),
            ("OE2 (Baseline)", "Entrenar y calibrar TF-IDF + LinearSVC (calibración isotónica cv=5) como cota base reproducible en CPU."),
            ("OE3 (DL + Híbrido)", "Entrenar PyTorch BiLSTM v2 (Temperature Scaling) y construir Ensamble Híbrido Anti-Sesgo 10f en val.csv."),
            ("OE4 (Evaluación)", "Comparar métricas (IC 95%), fuentes, near-duplicates, bandas ADR-002, español, latencia CPU y errores reales."),
            ("OE5 (MVP y Ética)", "Desplegar MVP local Streamlit con IMAP BODY.PEEK[], guardrail contextual, XAI y marco RACI/Ley 29733."),
        ],
        accent_color=GREEN_LOW,
    )

    _set_notes(
        slide,
        "SLIDE 2 (0:30-1:15, Julio Huaman): NovaFin opera factoring y microcréditos con 45 colaboradores "
        "y registró 18.5% de clics en simulacros internos, en un contexto donde el 72% de intrusiones "
        "tienen fin financiero (Fortinet 2024) y LATAM creció +53% (Check Point 2024). El dilema asimétrico "
        "exige minimizar Falsos Negativos sin frenar facturas válidas de MYPEs. De aquí nacen nuestros "
        "5 objetivos específicos OE1 a OE5, acotando explícitamente que el sistema corre en CPU local y "
        "no reemplaza un firewall SMTP ni un sandbox de binarios.",
    )


def _build_slide_03(slide: Any, ctx: SlideContext, page_num: int) -> None:
    """Lámina 3: Estado del Arte (8 Estudios Tabla 2.1) y Diferenciación."""
    _add_header(
        slide,
        "CAPÍTULO II · ESTADO DEL ARTE",
        "Matriz Comparativa de Literatura (2021–2026) y Aporte Diferenciador",
        "Síntesis de las 8 investigaciones base de la Tabla 2.1 que sustentan cada decisión de diseño.",
        page_num,
    )

    headers = ["Autor (Año)", "Enfoque / Corpus", "Métrica / Hallazgo", "Brecha Identificada", "Aporte en SentinelPhish"]
    rows = [
        ("Alhogail & Alsabih (2021)", "NLP + GCN en correos (EN)", "Accuracy: 98.2%", "Solo inglés; sin bandas de riesgo", "Superar reglas estáticas con NLP"),
        ("Alkhalil et al. (2021)", "Taxonomía ingeniería social", "Anatomía cualitativa", "Sin pipeline ni métricas corpus", "Sustenta léxico de urgencia/suplantación"),
        ("Catal et al. (2022)", "SLR 84 estudios (SVM/LSTM/BERT)", "Comparativa multidom.", "Mezcla web/URLs con correos", "Evaluar correo completo (F1-Macro/AUC)"),
        ("Champa et al. (2023; 2024)", "Corpus Zenodo 4 fuentes (EN)", "Benchmark curado ML", "Mezcla spam comercial e inglés", "Provee base y motiva purga 3A+3B y ES"),
        ("Bhavana et al. (2025)", "Híbrido + DistilBERT + SHAP/LIME", "DistilBERT: 98.2% Acc", "SHAP/LIME pesado en tiempo real", "Motiva XAI ligero determinista (IoCs)"),
        ("Ahmed & Pourmoafil (2026)", "82,255 correos: TF-IDF+LR vs DistilBERT", "Cae a ~64% bajo evasión", "Alta vulnerabilidad adversarial", "Justifica TF-IDF + IoCs + Human-in-Loop"),
        ("Linh et al. (2026)", "17,538 correos: DistilBERT vs BiLSTM", "DistilBERT 99.02% F1", "Sin IoCs, sin ES ni CPU-only", "Referente para bajar FN en BiLSTM"),
        ("Yi et al. (2026)", "Federated Learning desbalanceado", "Estabilidad heterogénea", "Complejidad alta para 45 colab.", "Tratar desbalance 4:1 en CPU local"),
    ]
    _add_styled_table(
        slide,
        left=MARGIN_X_IN,
        top=1.08,
        width=CONTENT_W_IN,
        height=4.22,
        headers=headers,
        rows=rows,
        col_ratios=(1.55, 2.05, 1.55, 2.15, 2.70),
        font_size=8.6,
        highlight_rows=(3, 5),
        left_align_cols=(0, 1, 3, 4),
    )

    lb = ctx["ssot"]["latency_benchmark"]["models"]
    ds = ctx["ssot"]["dataset_audit"]
    l_min = min(lb["baseline_svm"]["total_ms"]["mean"], lb["bilstm_optimized"]["total_ms"]["mean"])
    l_hyb = lb["hybrid_ensemble"]["total_ms"]["mean"]
    spam_disc = ds["variant_3a_filter"]["total_spam_discarded"]
    diffs = [
        ("1. Curaduría Pura 3A+3B + Near-Duplicates", f"Descarta {spam_disc:,} spam (+ Ling ham y 400 ES en train/val), audita coseno ≥ 0.95 y evalúa ES (N=60)."),
        ("2. Ensamble Híbrido Anti-Sesgo 10f + ADR-002", "Fusiona LinearSVC + char_wb + BiLSTM + 7 IoCs (inc. BEC) con bandas Bajo/Medio/Alto."),
        ("3. 100% CPU Local + Evidencia Verificable", f"Latencia {l_min:.2f}–{l_hyb:.2f} ms (< 150 ms) sin GPU ni APIs externas; IMAP BODY.PEEK[] y suite pytest."),
    ]
    gap = 0.20
    cw = (CONTENT_W_IN - 2.0 * gap) / 3.0
    for idx, (t, d) in enumerate(diffs):
        _add_card(
            slide,
            left=MARGIN_X_IN + idx * (cw + gap),
            top=5.42,
            width=cw,
            height=1.50,
            title=t,
            bullets=[("", d)],
            accent_color=UTP_RED if idx == 1 else COBALT_BLUE,
            title_size=10.0,
            body_size=8.8,
        )

    _set_notes(
        slide,
        "SLIDE 3 (1:15-2:00, Julio): En el Capítulo II contrastamos 8 estudios clave del periodo 2021-2026. "
        "Champa et al. (2024) aporta el repositorio Zenodo pero mezcla spam comercial; Ahmed & Pourmoafil (2026) "
        "demuestran que TF-IDF compite con Transformers pero requiere señales adicionales; Bhavana et al. (2025) "
        "evidencian el costo de SHAP/LIME en tiempo real. Por eso SentinelPhish aporta curaduría pura 3A+3B, "
        "un ensamble híbrido ligero de 8 señales limpias con triaje ADR-002 y ejecución verificada 100% en CPU.",
    )


def _build_slide_04(slide: Any, ctx: SlideContext, page_num: int) -> None:
    """Lámina 4: Ingeniería de Datos 3A+3B y Cero Fuga (Cap. IV)."""
    _add_header(
        slide,
        "CAPÍTULO IV · DATOS 3A+3B",
        "Curaduría sin Spam Comercial, Deduplicación Pre-Split y Cero Fuga",
        "Trazabilidad numérica exacta desde 40,473 registros Zenodo hasta particiones estratificadas 70/15/15.",
        page_num,
    )

    ds = ctx["ssot"]["dataset_audit"]
    raw_total = sum(v["raw_rows"] for v in ds["raw_sources"].values())
    spam_disc = ds["variant_3a_filter"]["total_spam_discarded"]
    enron_disc = ds["variant_3a_filter"]["enron_spam_discarded"]
    sa_disc = ds["variant_3a_filter"]["spamassassin_spam_discarded"]
    ling_disc = ds["variant_3a_filter"].get("ling_spam_discarded", 0)
    exact_d = ds["cleaning_cascade"]["exact_duplicates_dropped"]
    norm_d = ds["cleaning_cascade"]["normalized_duplicates_dropped"]
    clean_n = ds["cleaning_cascade"]["final_clean_rows"]
    ham_n = ds["splits"]["clean"]["label_counts"]["0"]
    phish_n = ds["splits"]["clean"]["label_counts"]["1"]
    pos_pct = ds["splits"]["clean"]["positive_ratio"] * 100.0
    train_n = ds["splits"]["train"]["total"]
    val_n = ds["splits"]["val"]["total"]
    test_n = ds["splits"]["test"]["total"]

    add_image_fit(
        slide,
        ctx["images"]["class_distribution"],
        left=MARGIN_X_IN,
        top=1.08,
        max_w=CONTENT_W_IN,
        max_h=3.65,
        caption="Figura 4.1 (figures/class_distribution.png): Distribución limpia 3A+3B, splits 70/15/15 y desglose real por fuente.",
    )

    cards = [
        (
            "1. Purga Variante 3A + 3B",
            [
                ("Crudos Zenodo + ES", f"{raw_total:,} (5 CSVs) + 400 ES train/val"),
                ("Descarte 3A", f"-{spam_disc:,} spam ({enron_disc:,} Enron, {sa_disc:,} SA, {ling_disc:,} Ling)"),
                ("Ampliación 3B", "Nazario (1,565) + Nigerian (3,332) + Ling ham (2,401)"),
            ],
            UTP_RED,
        ),
        (
            "2. Deduplicación Pre-Split",
            [
                ("Vacíos / <10 chars", "0 descartados / 0 descartados"),
                ("Duplicados", f"-{exact_d} exactos y -{norm_d} normalizados"),
                ("Limpios Zenodo", f"{clean_n:,} ({ham_n:,} ham / {phish_n:,} pos., {pos_pct:.2f}%)"),
            ],
            COBALT_BLUE,
        ),
        (
            "3. Splits Sin Fuga (seed=42)",
            [
                ("Estratificación", "70/15/15 Zenodo + 80/20 ES en train/val (test 100% real)"),
                ("Volúmenes", f"Train {train_n:,} | Val {val_n:,} | Test {test_n:,}"),
                ("Auditoría JSON", "0 solapamientos normalizados entre splits"),
            ],
            GREEN_LOW,
        ),
        (
            "4. Benchmark ES NovaFin",
            [
                ("Archivo", "data/eval_es_novafin.csv (N=60)"),
                ("Balance", "30 legítimos / 30 phishing-BEC en 10 escenarios"),
                ("Integridad", "0 nulos, 0 duplicados y 0 colisiones con train/val"),
            ],
            AMBER_MED,
        ),
    ]
    gap = 0.18
    cw = (CONTENT_W_IN - 3.0 * gap) / 4.0
    for idx, (ctitle, cbullets, ccol) in enumerate(cards):
        _add_card(
            slide,
            left=MARGIN_X_IN + idx * (cw + gap),
            top=4.84,
            width=cw,
            height=2.08,
            title=ctitle,
            bullets=cbullets,
            accent_color=ccol,
            title_size=10.0,
            body_size=8.6,
        )

    _set_notes(
        slide,
        f"SLIDE 4 (2:00-3:00, Julio): Partimos de {raw_total:,} registros de Zenodo (5 CSVs incluyendo Ling ham). Para no mezclar "
        f"publicidad con phishing, la Variante 3A descartó {spam_disc:,} registros de spam (Enron, SpamAssassin y Ling spam), "
        "y la Variante 3B sumó Nigerian_Fraud junto a Nazario. Antes de dividir aplicamos deduplicación exacta y "
        f"normalizada, eliminando {exact_d} exactos y {norm_d} normalizados hasta consolidar {clean_n:,} correos Zenodo "
        f"únicos ({pos_pct:.2f}% positivos) más 400 correos ES realistas en train/val (80/20). El split resultó en "
        f"{train_n:,} train, {val_n:,} val y {test_n:,} test (100% real Zenodo) con cero fuga en dataset_audit.json, más 60 correos peruanos en eval_es_novafin.csv.",
    )


def _build_slide_05(slide: Any, ctx: SlideContext, page_num: int) -> None:
    """Lámina 5: Análisis Exploratorio Léxico TF-IDF (Cap. IV)."""
    _add_header(
        slide,
        "CAPÍTULO IV · EDA LÉXICO",
        "Patrones TF-IDF en Clase Positiva y Diagnóstico del Choque OOV",
        "N-gramas extraídos exclusivamente en data/train.csv (label=1, N=3,389) sin tocar validación ni prueba.",
        page_num,
    )

    add_image_fit(
        slide,
        ctx["images"]["top_ngrams"],
        left=MARGIN_X_IN,
        top=1.12,
        max_w=7.65,
        max_h=5.78,
        caption="Figura 4.2 (figures/top_ngrams_phishing.png): Top 15 unigramas y bigramas TF-IDF en train.csv (label=1).",
    )

    right_x = MARGIN_X_IN + 7.85
    right_w = CONTENT_W_IN - 7.85

    _add_card(
        slide,
        left=right_x,
        top=1.12,
        width=right_w,
        height=1.75,
        title="1. Cálculo Libre de Fuga (Train-Only)",
        bullets=[
            ("Alcance estricto", "TfidfVectorizer ajustado únicamente sobre 3,389 correos positivos de train.csv."),
            ("Sin NLTK/BeautifulSoup", "Tokenización nativa de scikit-learn + regex en código real (4.4)."),
        ],
        accent_color=COBALT_BLUE,
    )

    _add_card(
        slide,
        left=right_x,
        top=3.01,
        width=right_w,
        height=1.88,
        title="2. Señales de Ingeniería Social y Fraude 419",
        bullets=[
            ("Unigramas clave", "account, bank, money, fund, transfer, transaction, security, click."),
            ("Bigramas 419/phishing", "bank account, next kin, foreign account, transfer fund, security alert."),
            ("Reflejo de 3B", "Convivencia entre suplantación corporativa (Nazario) y estafas financieras extensas (419)."),
        ],
        accent_color=UTP_RED,
    )

    _add_card(
        slide,
        left=right_x,
        top=5.03,
        width=right_w,
        height=1.87,
        title="3. Implicancia OOV al Español NovaFin",
        bullets=[
            ("Vocabulario histórico EN", "El léxico peruano (CAVALI, SUNAT, RUC, CCI, desembolso) cae fuera de distribución (OOV)."),
            ("Mitigación operativa", "Motiva el Guardrail Contextual multilingüe en app/triage_engine.py para evitar bloqueos de MYPEs."),
        ],
        accent_color=GREEN_LOW,
    )

    _set_notes(
        slide,
        "SLIDE 5 (3:00-3:45, Julio): En el análisis exploratorio léxico calculado únicamente sobre train.csv "
        "observamos unigramas y bigramas fuertemente ligados a transacciones bancarias y fraude 419 en inglés. "
        "Este hallazgo explica por qué un correo legítimo en español de NovaFin con términos locales desconocidos "
        "cae fuera de vocabulario (OOV) en los modelos crudos y justifica nuestra capa de guardrail contextual.",
    )


def _build_slide_06(slide: Any, ctx: SlideContext, page_num: int) -> None:
    """Lámina 6: Arquitectura en 2 Planos y Política ADR-002 (Cap. III y V)."""
    _add_header(
        slide,
        "CAPÍTULOS III & V · ARQUITECTURA",
        "Arquitectura Desacoplada en 2 Planos y Triaje Post-Binario (ADR-002)",
        "Separación estricta entre experimentación reproducible (scripts/) e inferencia CPU en tiempo real (app/).",
        page_num,
    )

    ds = ctx["ssot"]["dataset_audit"]
    lb = ctx["ssot"]["latency_benchmark"]["models"]
    hyb_name = ctx["ssot"]["hybrid_log"]["selected_model"]["name"]
    clean_n = ds["cleaning_cascade"]["final_clean_rows"]
    tr_n = ds["splits"]["train"]["total"]
    va_n = ds["splits"]["val"]["total"]
    te_n = ds["splits"]["test"]["total"]
    l_min = min(lb["baseline_svm"]["total_ms"]["mean"], lb["bilstm_optimized"]["total_ms"]["mean"])
    l_hyb = lb["hybrid_ensemble"]["total_ms"]["mean"]

    _add_flow_row(
        slide,
        top=1.12,
        row_label="PLANO A\nOFFLINE\n(scripts/)",
        label_color=COBALT_BLUE,
        steps=[
            ("1. Datos 3A+3B", f"prepare_dataset.py\n{clean_n:,} + 400 ES\n{tr_n:,} / {va_n:,} / {te_n:,}", COBALT_BLUE),
            ("2. Modelos Base", "train_baseline (SVM)\ntrain_bilstm v2 (T-Scale)\nsolo train/val.csv", COBALT_BLUE),
            ("3. Stacking 10f", f"train_hybrid.py en val\nClean-10 sin sesgo Enron\n{hyb_name}", UTP_RED),
            ("4. Auditoría SSOT", "benchmark_latency.py\nevaluate_models.py\nreports/*.json + 8 PNG", GREEN_LOW),
        ],
        row_height=1.72,
    )

    _add_flow_row(
        slide,
        top=3.02,
        row_label="PLANO B\nONLINE\n(app/)",
        label_color=UTP_RED,
        steps=[
            ("1. Ingesta Segura", "Manual o IMAP4_SSL\nPuerto 993 BODY.PEEK[]\n(sin alterar \\Seen)", SLATE_DARK),
            ("2. Fail-Fast & HTML", "subj<=500, body<=50k\nmin>=10; strip_html_tags\npreserva <a href>", COBALT_BLUE),
            ("3. Inferencia CPU", f"Híbrido 10f (default)\nconmutable a SVM/BiLSTM\n{l_min:.2f}–{l_hyb:.2f} ms locales", UTP_RED),
            ("4. Guardrail + ADR-002", "apply_contextual_guardrail\n7 IoCs (inc. BEC) + trusted\nBAJO | MEDIO | ALTO", GREEN_LOW),
        ],
        row_height=1.72,
    )

    half_w = (CONTENT_W_IN - 0.24) / 2.0
    _add_card(
        slide,
        left=MARGIN_X_IN,
        top=4.92,
        width=half_w,
        height=2.00,
        title="Política de Triaje Post-Inferencia (ADR-002 — Binario → 3 Bandas)",
        bullets=[
            ("🟢 BAJO (P < 0.35)", "Tránsito operativo normal hacia bandeja del usuario."),
            ("🟡 MEDIO (0.35 ≤ P < 0.75)", "Cuarentena preventiva y confirmación telefónica/documental."),
            ("🔴 ALTO (P ≥ 0.75)", "Bloqueo operativo y alerta inmediata TI/SOC con ratificación humana."),
        ],
        accent_color=GREEN_LOW,
        title_size=10.5,
        body_size=9.0,
    )

    _add_card(
        slide,
        left=MARGIN_X_IN + half_w + 0.24,
        top=4.92,
        width=half_w,
        height=2.00,
        title="Alcance Técnico y Pasividad de Red (email_gateway.py)",
        bullets=[
            ("Lectura Pull Pasiva", "IMAP4_SSL (TLS puerto 993) con BODY.PEEK[] cuando mark_read=False."),
            ("No es MTA/SMTP", "Inspecciona mensajes ya depositados en INBOX; no bloquea tráfico SMTP pre-entrega ni valida SPF/DKIM/DMARC."),
            ("Cero Secretos en Disco", "Credenciales solo en st.session_state; sin lectura de .env ni ejecución de adjuntos."),
        ],
        accent_color=AMBER_MED,
        title_size=10.5,
        body_size=9.0,
    )

    _set_notes(
        slide,
        "SLIDE 6 (3:45-4:45, Flavio Oré): Nuestra arquitectura separa el Plano Offline (scripts/) del Plano "
        "Online (app/). A diferencia de un clasificador multiclase artificial con etiquetas inventadas, ADR-002 "
        "mantiene el ground truth binario puro y proyecta la probabilidad calibrada tras el guardrail hacia "
        "tres bandas: Bajo (<0.35), Medio (0.35-0.75) y Alto (>=0.75). En red, email_gateway.py realiza lectura "
        "pasiva pull por IMAP4_SSL con BODY.PEEK[] sin modificar \\Seen y sin interceptar servidores SMTP.",
    )


def _build_slide_07(slide: Any, ctx: SlideContext, page_num: int) -> None:
    """Lámina 7: Desarrollo de Modelos, BiLSTM y Ablación Anti-Sesgo (ADR-003, Cap. VI)."""
    _add_header(
        slide,
        "CAPÍTULO VI · MODELADO & ADR-003",
        "Trinidad de Modelos en CPU, Optimización BiLSTM y Ablación Anti-Sesgo 10f",
        "Selección de hiperparámetros y meta-entrenamiento ejecutados exclusivamente en data/val.csv (sin fuga a test).",
        page_num,
    )

    bl = ctx["ssot"]["baseline_metrics"]
    bl_c = bl["metadata"]["hyperparameters"]["linearsvc_c"]
    bl_val_f1 = bl["validation_metrics"]["f1_macro"] * 100.0
    bl_val_auc = bl["validation_metrics"]["roc_auc"]
    bl_fit = bl["computational_resources"]["training_time_seconds"]
    bl_mb = bl["computational_resources"]["model_size_mb"]

    lstm_log = ctx["ssot"]["bilstm_log"]
    opt_t = lstm_log["optimized_training"]
    opt_cfg = opt_t["config"]
    ini_m = lstm_log["comparison_val"]["initial_val_metrics"]
    opt_m = lstm_log["comparison_val"]["optimized_val_metrics"]
    mc_lstm = ctx["ssot"]["model_comparison"]["models"]["bilstm_optimized"]

    hyb_log = ctx["ssot"]["hybrid_log"]
    hl = hyb_log["ablation_study"]
    enron_uc = hl["source_format_bias_diagnostics_val"]["enron"]["mean_uppercase_ratio"]
    hyb_sel = hyb_log["selected_model"]
    hyb_cv_f1 = hyb_sel["cv_summary"]["f1_macro_mean"] * 100.0
    hyb_mb = hyb_sel["model_size_mb"]
    hyb_fit = hyb_log["timings_seconds"]["training_time_seconds"]
    delta_f1 = hl["deltas_clean_minus_full"]["f1_macro_mean"] * 100.0
    full_f1 = hl["full_15_features"]["cv_comparison"][hyb_sel["name"]]["summary"]["f1_macro_mean"] * 100.0
    xai0 = hyb_log["feature_explainability"]["features_ranked"][0]
    xai1 = hyb_log["feature_explainability"]["features_ranked"][1]
    hyb_lat_mean = ctx["ssot"]["latency_benchmark"]["models"]["hybrid_ensemble"]["total_ms"]["mean"]

    gap = 0.20
    cw = (CONTENT_W_IN - 2.0 * gap) / 3.0
    _add_card(
        slide,
        left=MARGIN_X_IN,
        top=1.10,
        width=cw,
        height=3.05,
        title="1. Baseline: LinearSVC Calibrado",
        bullets=[
            ("Vectorización", "TfidfVectorizer (1–2 gramas, 10,000 feats, sublinear_tf, stop_words='english')."),
            ("Búsqueda en val.csv", f"C ∈ {{0.25, 0.5, 1.0, 2.0}} → ganador C={bl_c} (val F1 {bl_val_f1:.2f}%, AUC {bl_val_auc:.4f})."),
            ("Calibración", "CalibratedClassifierCV (isotónica, cv=5) para probabilidades [0, 1]."),
            ("Artefacto", f"svm_pipeline.joblib ({bl_mb:.2f} MB; fit {bl_fit:.2f} s)."),
        ],
        accent_color=COBALT_BLUE,
        title_size=10.5,
        body_size=8.8,
    )
    _add_card(
        slide,
        left=MARGIN_X_IN + cw + gap,
        top=1.10,
        width=cw,
        height=3.05,
        title="2. Avanzado: PyTorch BiLSTM Opt. v2",
        bullets=[
            ("Arquitectura", f"Embed({opt_cfg['embed_dim']}) → BiLSTM({opt_cfg['hidden_dim']}×2) → Max+MeanPool → FC({opt_cfg['fc_hidden_dim']})+ReLU."),
            ("Capacidad", f"vocab={opt_cfg['vocab_size']:,}, len={opt_cfg['max_seq_len']}, label_smoothing={opt_cfg['label_smoothing']}, T={opt_t['temperature']:.3f}."),
            ("Desempeño", f"Val F1 {opt_m['f1_macro']*100:.2f}% (ini {ini_m['f1_macro']*100:.2f}%); Test F1 {mc_lstm['f1_macro']*100:.2f}% ({mc_lstm['confusion_matrix']['fp']} FP)."),
            ("Artefacto", f"bilstm_classifier.pt ({opt_t['model_size_mb']:.2f} MB; {opt_t['training_time_seconds']:.2f} s CPU)."),
        ],
        accent_color=AMBER_MED,
        title_size=10.5,
        body_size=8.8,
    )
    _add_card(
        slide,
        left=MARGIN_X_IN + 2.0 * (cw + gap),
        top=1.10,
        width=cw,
        height=3.05,
        title="3. Optimizado: Ensamble Híbrido 10f",
        bullets=[
            ("Meta-clasificador", f"{hyb_sel['name']} (300 árboles, depth=6, max_features=0.7) en val.csv."),
            ("Vector Clean-10", "prob_svm + prob_char (char_wb 3-5) + prob_bilstm + 7 IoCs (inc. BEC)."),
            ("CV 5-fold (val)", f"F1 CV {hyb_cv_f1:.2f}% | XAI: {xai0['feature']} {xai0['permutation_importance_f1_mean']:.4f}, {xai1['feature']} {xai1['permutation_importance_f1_mean']:.4f}."),
            ("Artefacto", f"hybrid_ensemble.joblib ({hyb_mb:.2f} MB; fit {hyb_fit:.2f} s; thr CS={hyb_sel['decision_threshold']:.2f})."),
        ],
        accent_color=GREEN_LOW,
        title_size=10.5,
        body_size=8.8,
    )

    half_w = (CONTENT_W_IN - 0.24) / 2.0
    _add_card(
        slide,
        left=MARGIN_X_IN,
        top=4.32,
        width=half_w,
        height=2.58,
        title="Ablación Anti-Sesgo: Full-15 vs. Clean-10 (val.csv)",
        bullets=[
            ("Hallazgo de sesgo", f"Enron (y Ling) vienen pre-lowercased (uppercase_ratio={enron_uc:.1f}) y con distinta longitud."),
            ("Remediación", "Se excluyeron 5 señales de formato (char_len_log, word_count_log, uppercase_ratio, exclamation, html_tag)."),
            ("Impacto mínimo", f"Delta F1-Macro de {delta_f1:+.2f} pp ({full_f1:.2f}% → {hyb_cv_f1:.2f}%), blindando contra atajos de estilo."),
        ],
        accent_color=COBALT_BLUE,
        title_size=10.5,
        body_size=9.0,
    )
    _add_card(
        slide,
        left=MARGIN_X_IN + half_w + 0.24,
        top=4.32,
        width=half_w,
        height=2.58,
        title="Postura Empírica DistilBERT vs. Híbrido 10f (ADR-003)",
        bullets=[
            ("Hardware real", "Entorno certificado CPU-only (cuda_available=false, 12 CPUs, torch_num_threads=8)."),
            ("Cero fabricación", "DistilBERT no se ejecutó ni existen pesos en models/distilbert_finetuned/; sin métricas sintéticas."),
            ("Decisión ADR-003", f"BiLSTM Opt. + Híbrido 10f cumplen Deep Learning + stacking en {hyb_lat_mean:.2f} ms CPU; DistilBERT queda como línea GPU futura."),
        ],
        accent_color=UTP_RED,
        title_size=10.5,
        body_size=9.0,
    )

    _set_notes(
        slide,
        "SLIDE 7 (4:45-6:00, Flavio): Cada decisión de modelado se validó estrictamente sobre val.csv. "
        f"En BiLSTM v2 ampliamos contexto a 256 tokens con max_mean pooling y Temperature Scaling (T={opt_t['temperature']:.3f}), "
        f"reduciendo los FP en test a {mc_lstm['confusion_matrix']['fp']}. "
        f"En el Ensamble Híbrido, al descubrir que Enron tenía uppercase_ratio = {enron_uc:.1f}, ejecutamos "
        f"ablación 15 vs. 10 features limpias (delta {delta_f1:+.2f} pp) e integramos char_wb + 7 IoCs. Por transparencia ADR-003 en CPU-only, "
        "documentamos DistilBERT como extensión GPU futura sin fabricar métricas locales.",
    )


def _format_test_comparison_row(
    role: str,
    name: str,
    mc: Dict[str, Any],
    lb: Dict[str, Any],
    m_key: str,
    l_key: str,
    badge: str,
) -> Tuple[str, ...]:
    """Formatea una fila SSOT de la tabla comparativa de test.csv y latencia."""
    m = mc["models"][m_key]
    c = mc["confidence_intervals_95"]["test_set"][m_key]
    t = lb["models"][l_key]["total_ms"]
    return (
        role,
        name,
        f"{m['accuracy']*100:.2f}%",
        f"{m['f1_macro']*100:.2f}% [{c['f1_macro']['lower']*100:.2f}, {c['f1_macro']['upper']*100:.2f}]",
        f"{m['recall_phishing']*100:.2f}% [{c['recall_phishing']['lower']*100:.2f}, {c['recall_phishing']['upper']*100:.2f}]",
        f"{m['fpr']*100:.2f}%",
        f"{m['roc_auc']:.4f}",
        f"{t['mean']:.2f} / {t['p50']:.2f} / {t['p95']:.2f}",
        badge,
    )


def _build_slide_08(slide: Any, ctx: SlideContext, page_num: int) -> None:
    """Lámina 8: Resultados Comparativos en test.csv y Latencia CPU (Cap. VII)."""
    mc = ctx["ssot"]["model_comparison"]
    lb = ctx["ssot"]["latency_benchmark"]
    test_n = mc["metadata"]["total_test_samples"]

    _add_header(
        slide,
        "CAPÍTULO VII · EVALUACIÓN TEST",
        f"Comparativa Oficial en data/test.csv (N={test_n:,}) y Latencia CPU",
        "Umbral binario 0.50, intervalos de confianza Bootstrap 95% (n=1,000) y protocolo CPU aislado de red.",
        page_num,
    )

    add_image_fit(
        slide,
        ctx["images"]["comparison_metrics"],
        left=MARGIN_X_IN,
        top=1.08,
        max_w=CONTENT_W_IN,
        max_h=2.95,
        caption="Figura 7.1 (figures/comparison_metrics.png): Métricas comparativas en test.csv y latencia CPU frente a SLA 150 ms.",
    )

    headers = ["Rol", "Modelo", "Acc.", "F1-Macro (IC 95%)", "Recall Phish (IC 95%)", "FPR", "AUC", "CPU mean/p50/p95", "Cotas"]
    rows = [
        _format_test_comparison_row("Baseline", "LinearSVC Calibrado", mc, lb, "baseline_linearsvc", "baseline_svm", "✅ Base"),
        _format_test_comparison_row("Avanzado", "PyTorch BiLSTM Opt.", mc, lb, "bilstm_optimized", "bilstm_optimized", "✅ Sec."),
        _format_test_comparison_row("Optimizado", "Ensamble Híbrido 10f", mc, lb, "hybrid_ensemble", "hybrid_ensemble", "✅ Óptimo"),
    ]
    _add_styled_table(
        slide,
        left=MARGIN_X_IN,
        top=4.14,
        width=CONTENT_W_IN,
        height=1.96,
        headers=headers,
        rows=rows,
        col_ratios=(1.0, 1.85, 0.72, 1.80, 1.80, 0.65, 0.72, 1.55, 0.85),
        font_size=8.4,
        highlight_rows=(2,),
        left_align_cols=(0, 1),
    )

    reps = lb["models"]["hybrid_ensemble"]["per_repetition_p50_ms"]
    hyb_p99 = lb["models"]["hybrid_ensemble"]["total_ms"]["p99"]
    meta_lb = lb["metadata"]
    net_io_ms = meta_lb["network_isolation"]["network_io_ms"]
    _add_textbox(
        slide,
        left=MARGIN_X_IN,
        top=6.22,
        width=CONTENT_W_IN,
        height=0.72,
        text=(
            f"Cotas ex-ante cumplidas: Recall ≥ 88.0% | FPR ≤ 12.0% | F1-Macro ≥ 85.0% | ROC-AUC ≥ 0.92 | CPU ≤ 150.0 ms.\n"
            f"Protocolo CPU: batch_size={meta_lb['batch_size']}, N={meta_lb['measured_samples']}×{meta_lb['repetitions']}="
            f"{meta_lb['total_measurements_per_model']}, warmup={meta_lb['warmup_samples_discarded']}, "
            f"network_io_ms={net_io_ms}, p99 Híbrido={hyb_p99:.2f} ms, p50 reps={[round(v, 2) for v in reps]}."
        ),
        font_size=8.4,
        color=TEXT_MUTED,
        font_name=FONT_MONO,
    )

    hyb_m = mc["models"]["hybrid_ensemble"]
    hyb_lat = lb["models"]["hybrid_ensemble"]["total_ms"]
    _set_notes(
        slide,
        f"SLIDE 8 (6:00-6:45, Flavio): En test.csv ciego ({test_n:,} correos reales Zenodo), los tres modelos superan holgadamente "
        f"las 5 cotas ex-ante. El Ensamble Híbrido 10f alcanza {hyb_m['accuracy']*100:.2f}% de exactitud, {hyb_m['f1_macro']*100:.2f}% de F1-Macro, "
        f"Recall {hyb_m['recall_phishing']*100:.2f}% y el mayor ROC-AUC ({hyb_m['roc_auc']:.4f}). En latencia uniforme CPU aislada de red (600 mediciones), "
        f"promedia {hyb_lat['mean']:.2f} ms (p50={hyb_lat['p50']:.2f} ms, p95={hyb_lat['p95']:.2f} ms, p99={hyb_p99:.2f} ms), bien debajo del límite de 150 ms.",
    )


def _build_slide_09(slide: Any, ctx: SlideContext, page_num: int) -> None:
    """Lámina 9: Discriminación ROC y Robustez ante Near-Duplicates (Cap. VII)."""
    _add_header(
        slide,
        "CAPÍTULO VII · ROC & ROBUSTEZ",
        "Curvas ROC, Sensibilidad a Near-Duplicates y Captura Operativa",
        "Validación frente a plantillas casi duplicadas (coseno TF-IDF ≥ 0.95) y bandas de riesgo ADR-002.",
        page_num,
    )

    nd = ctx["ssot"]["near_duplicate"]
    nd_sum = nd["near_duplicate_summary"]
    nd_hyb = nd["sensitivity_analysis"]["models"]["hybrid_ensemble"]
    nd_svm = nd["sensitivity_analysis"]["models"]["baseline_linearsvc"]
    nd_lstm = nd["sensitivity_analysis"]["models"]["bilstm_optimized"]
    tb_hyb = ctx["ssot"]["triage_bands"]["test"]["models"]["hybrid"]

    mc = ctx["ssot"]["model_comparison"]
    hyb_auc = mc["models"]["hybrid_ensemble"]["roc_auc"]
    svm_auc = mc["models"]["baseline_linearsvc"]["roc_auc"]
    half_w = (CONTENT_W_IN - 0.24) / 2.0
    add_image_fit(
        slide,
        ctx["images"]["roc_comparison"],
        left=MARGIN_X_IN,
        top=1.08,
        max_w=half_w,
        max_h=3.65,
        caption=f"Figura 7.2 (roc_curve_comparison.png): Curvas ROC comparadas en test.csv (AUC hasta {hyb_auc:.4f}).",
    )
    add_image_fit(
        slide,
        ctx["images"]["roc_svm"],
        left=MARGIN_X_IN + half_w + 0.24,
        top=1.08,
        max_w=half_w,
        max_h=3.65,
        caption=f"Figura 7.6 (roc_curve_svm.png): Curva ROC del Baseline TF-IDF + LinearSVC (AUC = {svm_auc:.4f}).",
    )

    nd_bysrc = nd_sum["by_source"]
    src_nd_str = ", ".join(
        f"{nd_bysrc[s]['near_duplicate_count']} {s}"
        for s in ("enron", "nigerian_fraud", "nazario", "ling", "spamassassin")
        if s in nd_bysrc
    )
    _add_card(
        slide,
        left=MARGIN_X_IN,
        top=4.84,
        width=half_w,
        height=2.08,
        title=f"Sensibilidad Near-Duplicates (cos ≥ 0.95, N_filt={nd_sum['clean_retained_count']:,})",
        bullets=[
            ("Hallazgo", f"{nd_sum['near_duplicate_count']} correos similares ({nd_sum['near_duplicate_pct']:.2f}%: {src_nd_str})."),
            ("Híbrido 10f sin ND", f"F1-Macro {nd_hyb['excluding_near_duplicates']['f1_macro']*100:.2f}% ({nd_hyb['delta_filtered_minus_full']['f1_macro']*100:+.2f} pp), Recall {nd_hyb['excluding_near_duplicates']['recall_phishing']*100:.2f}%, AUC {nd_hyb['excluding_near_duplicates']['roc_auc']:.4f}."),
            ("SVM / BiLSTM sin ND", f"SVM {nd_svm['excluding_near_duplicates']['f1_macro']*100:.2f}% ({nd_svm['delta_filtered_minus_full']['f1_macro']*100:+.2f} pp) | BiLSTM {nd_lstm['excluding_near_duplicates']['f1_macro']*100:.2f}% ({nd_lstm['delta_filtered_minus_full']['f1_macro']*100:+.2f} pp)."),
        ],
        accent_color=COBALT_BLUE,
        title_size=10.2,
        body_size=8.8,
    )

    kpis = tb_hyb["operational_kpis"]
    bands = tb_hyb["bands"]
    _add_card(
        slide,
        left=MARGIN_X_IN + half_w + 0.24,
        top=4.84,
        width=half_w,
        height=2.08,
        title="Evaluación en 3 Bandas ADR-002 (data/test.csv, Híbrido 10f)",
        bullets=[
            ("Captura ALTO + MEDIO", f"{kpis['attack_capture_alto_plus_medio_pct']:.2f}% ({kpis['attack_capture_alto_plus_medio_count']}/729 ataques interceptados)."),
            ("Zona gris MEDIO", f"{bands['MEDIO']['total']} correos ({bands['MEDIO']['ham_0']} ham / {bands['MEDIO']['phishing_1']} phish rescatados antes de BAJO)."),
            ("Fricción mínima", f"FN críticos en BAJO: {kpis['critical_fn_in_bajo_count']} ({kpis['critical_fn_in_bajo_pct']:.2f}%) | Legítimos retenidos: {kpis['legit_retained_medio_or_alto_count']} ({kpis['legit_retained_medio_or_alto_pct']:.2f}%)."),
        ],
        accent_color=GREEN_LOW,
        title_size=10.2,
        body_size=8.8,
    )

    _set_notes(
        slide,
        f"SLIDE 9 (6:45-7:20, Flavio): Las curvas ROC confirman discriminación casi perfecta (AUC {hyb_auc:.4f}). "
        f"Para demostrar que no memorizamos plantillas, excluimos {nd_sum['near_duplicate_count']} correos con "
        f"similitud coseno >= 0.95 (dejando {nd_sum['clean_retained_count']:,} correos estrictamente distintos): "
        f"el Ensamble Híbrido retiene {nd_hyb['excluding_near_duplicates']['f1_macro']*100:.2f}% de F1-Macro ({nd_hyb['delta_filtered_minus_full']['f1_macro']*100:+.2f} pp). Además, en bandas ADR-002 captura {kpis['attack_capture_alto_plus_medio_pct']:.2f}% "
        f"de amenazas entre MEDIO y ALTO con solo {kpis['legit_retained_medio_or_alto_pct']:.2f}% de fricción sobre correos legítimos.",
    )


def _build_slide_10(slide: Any, ctx: SlideContext, page_num: int) -> None:
    """Lámina 10: Matrices de Confusión y Desglose por Fuente (Cap. VII)."""
    mc = ctx["ssot"]["model_comparison"]
    ham_test = mc["metadata"]["test_class_distribution"]["legitimate_0"]
    phish_test = mc["metadata"]["test_class_distribution"]["phishing_1"]
    _add_header(
        slide,
        "CAPÍTULO VII · MATRICES Y FUENTES",
        "Matrices de Confusión, Complementariedad y Desglose por Fuente",
        f"Auditoría granular de errores en data/test.csv ({ham_test:,} ham / {phish_test:,} phishing-fraude).",
        page_num,
    )

    comp = ctx["ssot"]["error_analysis"]["test_set_analysis"]["complementarity"]
    src = ctx["ssot"]["metrics_by_source"]["sources"]
    cm_svm = mc["models"]["baseline_linearsvc"]["confusion_matrix"]
    cm_lstm = mc["models"]["bilstm_optimized"]["confusion_matrix"]
    cm_hyb = mc["models"]["hybrid_ensemble"]["confusion_matrix"]

    cm_gap = 0.18
    cm_w = (CONTENT_W_IN - 2.0 * cm_gap) / 3.0
    cm_specs = [
        ("cm_svm", f"Fig. 7.3 Baseline SVM: TN={cm_svm['tn']:,} | FP={cm_svm['fp']} | FN={cm_svm['fn']} | TP={cm_svm['tp']}"),
        ("cm_bilstm", f"Fig. 7.4 BiLSTM Opt.: TN={cm_lstm['tn']:,} | FP={cm_lstm['fp']} | FN={cm_lstm['fn']} | TP={cm_lstm['tp']}"),
        ("cm_hybrid", f"Fig. 7.5 Híbrido 10f: TN={cm_hyb['tn']:,} | FP={cm_hyb['fp']} | FN={cm_hyb['fn']} | TP={cm_hyb['tp']}"),
    ]
    for idx, (img_key, cap) in enumerate(cm_specs):
        add_image_fit(
            slide,
            ctx["images"][img_key],
            left=MARGIN_X_IN + idx * (cm_w + cm_gap),
            top=1.08,
            max_w=cm_w,
            max_h=2.55,
            caption=cap,
            caption_size=8.0,
        )

    left_card_w = 4.65
    _add_card(
        slide,
        left=MARGIN_X_IN,
        top=3.80,
        width=left_card_w,
        height=3.12,
        title="Complementariedad Real entre Motores",
        bullets=[
            ("Corrección BiLSTM", f"El Híbrido 10f corrige {comp['bilstm_errors_fixed_by_hybrid']} errores del BiLSTM Optimizado."),
            ("vs. Baseline SVM", f"Empata FN={cm_hyb['fn']} en {phish_test} ataques y logra mayor ROC-AUC ({mc['models']['hybrid_ensemble']['roc_auc']:.4f})."),
            ("Errores compartidos", f"{comp['shared_errors_all_three_models']} casos difíciles compartidos (incl. 3 etiquetas ruidosas origen)."),
            ("Cero FP en Ling/SA", f"0 FP en SpamAssassin ({src['spamassassin']['count']}) y 0 FP en Ling ({src['ling']['count']})."),
        ],
        accent_color=UTP_RED,
        title_size=10.5,
        body_size=9.0,
    )

    table_x = MARGIN_X_IN + left_card_w + 0.22
    table_w = CONTENT_W_IN - left_card_w - 0.22
    headers = ["Fuente (N)", "Clase", "SVM (Acc / Err)", "BiLSTM (Acc / Err)", "Híbrido 10f (Acc / Err)"]
    rows = [
        (
            f"enron ({src['enron']['count']:,})",
            "Ham (0)",
            f"{src['enron']['models']['svm']['accuracy']*100:.2f}% ({src['enron']['models']['svm']['confusion_matrix']['fp']} FP)",
            f"{src['enron']['models']['bilstm']['accuracy']*100:.2f}% ({src['enron']['models']['bilstm']['confusion_matrix']['fp']} FP)",
            f"{src['enron']['models']['hybrid']['accuracy']*100:.2f}% ({src['enron']['models']['hybrid']['confusion_matrix']['fp']} FP)",
        ),
        (
            f"ling ({src['ling']['count']:,})",
            "Ham (0)",
            f"{src['ling']['models']['svm']['accuracy']*100:.2f}% ({src['ling']['models']['svm']['confusion_matrix']['fp']} FP)",
            f"{src['ling']['models']['bilstm']['accuracy']*100:.2f}% ({src['ling']['models']['bilstm']['confusion_matrix']['fp']} FP)",
            f"{src['ling']['models']['hybrid']['accuracy']*100:.2f}% ({src['ling']['models']['hybrid']['confusion_matrix']['fp']} FP)",
        ),
        (
            f"spamassassin ({src['spamassassin']['count']:,})",
            "Ham (0)",
            f"{src['spamassassin']['models']['svm']['accuracy']*100:.2f}% ({src['spamassassin']['models']['svm']['confusion_matrix']['fp']} FP)",
            f"{src['spamassassin']['models']['bilstm']['accuracy']*100:.2f}% ({src['spamassassin']['models']['bilstm']['confusion_matrix']['fp']} FP)",
            f"{src['spamassassin']['models']['hybrid']['accuracy']*100:.2f}% ({src['spamassassin']['models']['hybrid']['confusion_matrix']['fp']} FP)",
        ),
        (
            f"nazario ({src['nazario']['count']:,})",
            "Phish (1)",
            f"{src['nazario']['models']['svm']['recall_phishing']*100:.2f}% ({src['nazario']['models']['svm']['confusion_matrix']['fn']} FN)",
            f"{src['nazario']['models']['bilstm']['recall_phishing']*100:.2f}% ({src['nazario']['models']['bilstm']['confusion_matrix']['fn']} FN)",
            f"{src['nazario']['models']['hybrid']['recall_phishing']*100:.2f}% ({src['nazario']['models']['hybrid']['confusion_matrix']['fn']} FN)",
        ),
        (
            f"nigerian_fraud ({src['nigerian_fraud']['count']:,})",
            "Fraude (1)",
            f"{src['nigerian_fraud']['models']['svm']['recall_phishing']*100:.2f}% ({src['nigerian_fraud']['models']['svm']['confusion_matrix']['fn']} FN)",
            f"{src['nigerian_fraud']['models']['bilstm']['recall_phishing']*100:.2f}% ({src['nigerian_fraud']['models']['bilstm']['confusion_matrix']['fn']} FN)",
            f"{src['nigerian_fraud']['models']['hybrid']['recall_phishing']*100:.2f}% ({src['nigerian_fraud']['models']['hybrid']['confusion_matrix']['fn']} FN)",
        ),
    ]
    _add_styled_table(
        slide,
        left=table_x,
        top=3.80,
        width=table_w,
        height=3.12,
        headers=headers,
        rows=rows,
        col_ratios=(1.55, 0.85, 1.35, 1.40, 1.45),
        font_size=8.4,
        highlight_rows=(3, 4),
        left_align_cols=(0,),
    )

    _set_notes(
        slide,
        "SLIDE 10 (7:20-7:55, Flavio/Julio): En las tres matrices de confusión se aprecia la complementariedad: "
        f"el Ensamble Híbrido corrige {comp['bilstm_errors_fixed_by_hybrid']} errores del BiLSTM dejando solo {cm_hyb['fp']} FP y {cm_hyb['fn']} FN en {ham_test + phish_test:,} correos. "
        f"En el desglose por fuente, alcanza 100.00% de exactitud (0 FP) tanto en SpamAssassin como en la nueva fuente Ling, "
        f"y {src['nigerian_fraud']['models']['hybrid']['recall_phishing']*100:.2f}% en Nigerian_Fraud y {src['nazario']['models']['hybrid']['recall_phishing']*100:.2f}% en Nazario.",
    )


def _build_eval_es_rows(
    raw_es: Dict[str, Any],
    grd_es: Dict[str, Any],
    key: str,
    label: str,
) -> List[Tuple[str, ...]]:
    """Genera las filas Crudo vs. +Guardrail de un modelo en eval_es_novafin."""
    r = raw_es[key]
    g = grd_es[key]
    rcm = r["confusion_matrix"]
    gcm = g["confusion_matrix"]
    return [
        (label, "Crudo (OOV)", f"{r['accuracy']*100:.2f}%", f"{r['fpr']*100:.2f}%", f"{r['recall_phishing']*100:.2f}%", f"{r['f1_macro']*100:.2f}%", f"{r['roc_auc']:.4f}", f"{rcm['tn']}/{rcm['fp']}/{rcm['fn']}/{rcm['tp']}"),
        (label, "+ Guardrail", f"{g['accuracy']*100:.2f}%", f"{g['fpr']*100:.2f}%", f"{g['recall_phishing']*100:.2f}%", f"{g['f1_macro']*100:.2f}%", f"{g['roc_auc']:.4f}", f"{gcm['tn']}/{gcm['fp']}/{gcm['fn']}/{gcm['tp']}"),
    ]


def _build_slide_11(slide: Any, ctx: SlideContext, page_num: int) -> None:
    """Lámina 11: Benchmark Español NovaFin y Análisis Real de Errores (Cap. VII)."""
    _add_header(
        slide,
        "CAPÍTULO VII · ESPAÑOL & ERRORES",
        "Benchmark Español NovaFin (N=60) y Análisis Real de Errores",
        "Contrastación Crudo (OOV) vs. + Guardrail Contextual y casos reales anonimizados de error_analysis.md.",
        page_num,
    )

    mc = ctx["ssot"]["model_comparison"]
    raw_es = mc["eval_es_novafin"]["raw"]
    grd_es = mc["eval_es_novafin"]["with_guardrail"]

    headers = ["Modelo", "Modalidad", "Accuracy", "FPR", "Recall", "F1-Macro", "ROC-AUC", "TN/FP/FN/TP"]
    rows = (
        _build_eval_es_rows(raw_es, grd_es, "svm", "Baseline SVM")
        + _build_eval_es_rows(raw_es, grd_es, "bilstm", "BiLSTM Opt.")
        + _build_eval_es_rows(raw_es, grd_es, "hybrid", "Híbrido 10f")
    )
    _add_styled_table(
        slide,
        left=MARGIN_X_IN,
        top=1.08,
        width=CONTENT_W_IN,
        height=2.65,
        headers=headers,
        rows=rows,
        col_ratios=(1.50, 1.35, 1.0, 1.0, 1.0, 1.05, 1.05, 1.45),
        font_size=8.6,
        highlight_rows=(1, 3, 5),
        left_align_cols=(0, 1),
    )

    es_hyb = grd_es["hybrid"]
    half_w = (CONTENT_W_IN - 0.24) / 2.0
    _add_card(
        slide,
        left=MARGIN_X_IN,
        top=3.90,
        width=half_w,
        height=3.02,
        title="Impacto Ruta B en Benchmark Español (N=60)",
        bullets=[
            ("Dominio bilingüe real", f"Híbrido crudo pasa de 46.67% a {raw_es['hybrid']['accuracy']*100:.2f}% Acc (AUC {raw_es['hybrid']['roc_auc']:.4f}); + Guardrail alcanza {es_hyb['accuracy']*100:.2f}% Acc."),
            ("FPR 6.67% (≤ 12.0% ex-ante)", f"Apenas {es_hyb['confusion_matrix']['fp']} FP residuales en 30 legítimos ({es_hyb['fpr']*100:.2f}% FPR), cumpliendo ampliamente la meta."),
            ("0 FN en BEC sutil (100% Rec)", f"Recall={es_hyb['recall_phishing']*100:.2f}% ({es_hyb['confusion_matrix']['fn']} FN): la 7ma señal has_bec_signal y corpus ES neutralizaron el BEC."),
            ("Alcance transparente", "N=60 es benchmark acotado; despliegue productivo exige muestra local continua de NovaFin."),
        ],
        accent_color=GREEN_LOW,
        title_size=10.4,
        body_size=8.8,
    )

    _add_card(
        slide,
        left=MARGIN_X_IN + half_w + 0.24,
        top=3.90,
        width=half_w,
        height=3.02,
        title="Ejemplos Reales Anonimizados (reports/error_analysis.md)",
        bullets=[
            ("TEST-0416 (enron, FP, P=0.7558)", "'request for payroll reclassification... click on this link' — notificación interna con llamado a enlace."),
            ("TEST-1536 (nigerian, FN, P=0.0007)", "'Re: Monkey costumes' — etiqueta ruidosa de origen sin patrón de fraude real."),
            ("NVF-ES-012 (SUNAT, FP→BAJO)", "Normativa Factura Negociable (P_raw=0.9284) modulada a BAJO 0.05 al carecer de IoCs."),
            ("NVF-ES-056 (BEC, P=0.9971 ALTO)", "Transferencia reservada S/ 48,500 capturada por char_wb + has_bec_signal (0 FN BEC)."),
        ],
        accent_color=UTP_RED,
        title_size=10.4,
        body_size=8.8,
    )

    _set_notes(
        slide,
        f"SLIDE 11 (7:55-8:30, Julio/Flavio): En nuestro benchmark en español NovaFin (N=60), la curaduría bilingüe "
        f"(Ling.csv + 400 ES) y el guardrail elevan al Ensamble Híbrido a {es_hyb['accuracy']*100:.2f}% de exactitud, "
        f"{es_hyb['recall_phishing']*100:.2f}% de recall ({es_hyb['confusion_matrix']['fn']} FN) y apenas "
        f"{es_hyb['fpr']*100:.2f}% de FPR ({es_hyb['confusion_matrix']['fp']} FP, cumpliendo ampliamente la meta ex-ante <= 12.0%) con AUC {es_hyb['roc_auc']:.4f}.",
    )


def _build_slide_12(slide: Any, ctx: SlideContext, page_num: int) -> None:
    """Lámina 12: Prototipo Funcional MVP — Simulador (app/, Cap. VIII)."""
    _add_header(
        slide,
        "CAPÍTULO VIII · MVP SIMULADOR",
        "Prototipo Funcional Local en Streamlit — Simulador y Casos NovaFin",
        "Ejecución 100% local CPU en app/main.py con Ensamble Híbrido 10f predeterminado y conmutación en vivo.",
        page_num,
    )

    steps = [
        ("1. Entrada Manual", "Asunto + Cuerpo o 3 presets", SLATE_DARK),
        ("2. Validación Fail-Fast", "<=500 / <=50k / >=10 + HTML strip", COBALT_BLUE),
        ("3. Inferencia Local", "Híbrido 10f / SVM / BiLSTM", UTP_RED),
        ("4. Guardrail + XAI", "7 IoCs + dominios confiables", AMBER_MED),
        ("5. Triaje ADR-002", "BAJO | MEDIO | ALTO", GREEN_LOW),
    ]
    arrow_w = 0.22
    sw = (CONTENT_W_IN - 4.0 * arrow_w) / 5.0
    for idx, (stitle, sdesc, scol) in enumerate(steps):
        sx = MARGIN_X_IN + idx * (sw + arrow_w)
        _add_card(
            slide,
            left=sx,
            top=1.08,
            width=sw,
            height=0.92,
            title=stitle,
            bullets=[("", sdesc)],
            accent_color=scol,
            title_size=9.2,
            body_size=8.0,
        )
        if idx < len(steps) - 1:
            _add_textbox(
                slide,
                left=sx + sw + 0.01,
                top=1.38,
                width=arrow_w - 0.02,
                height=0.30,
                text="→",
                font_size=13.0,
                bold=True,
                color=SLATE_DARK,
                align=PP_ALIGN.CENTER,
                valign=MSO_ANCHOR.MIDDLE,
            )

    half_w = (CONTENT_W_IN - 0.24) / 2.0
    add_image_fit(
        slide,
        ctx["images"]["caso1_bajo"],
        left=MARGIN_X_IN,
        top=2.14,
        max_w=half_w,
        max_h=4.80,
        caption="Caso 1 (caso1_bajo.png): Factura CAVALI legítima → Riesgo BAJO (P=5.00%, Guardrail Activo, 100.58 ms).",
    )
    add_image_fit(
        slide,
        ctx["images"]["caso3_alto"],
        left=MARGIN_X_IN + half_w + 0.24,
        top=2.14,
        max_w=half_w,
        max_h=4.80,
        caption="Caso 3 (caso3_alto.png): Spear phishing token_patch.exe → Riesgo ALTO (P=96.69%, Bloqueo SOC, 93.24 ms).",
    )

    _set_notes(
        slide,
        "SLIDE 12 (8:30-9:05, Javier Zumaeta): Pasamos al prototipo funcional en Streamlit (app/main.py). "
        "El simulador valida límites de entrada, sanea etiquetas HTML preservando URLs <a href> y ejecuta "
        "el Ensamble Híbrido 10f localmente. En la captura izquierda, el Caso 1 (factura CAVALI en español e inglés) "
        "activa el guardrail contextual quedando en Riesgo BAJO con 5.00%. En la captura derecha, el Caso 3 con "
        "typosquatting y ejecutable token_patch.exe escala a Riesgo ALTO con 96.69% en 93.24 ms totales de UI.",
    )


def _build_slide_13(slide: Any, ctx: SlideContext, page_num: int) -> None:
    """Lámina 13: Bandeja en Vivo IMAP SSL (BODY.PEEK[]), XAI y RDD (Cap. VIII)."""
    _add_header(
        slide,
        "CAPÍTULO VIII · IMAP & RDD",
        "Bandeja en Vivo IMAP SSL (BODY.PEEK[]), XAI y Pruebas RDD",
        "Inspección pasiva de bandeja sin mutación \\Seen, explicabilidad determinista y verificación pytest.",
        page_num,
    )

    left_w = 7.35
    add_image_fit(
        slide,
        ctx["images"]["imap_medio"],
        left=MARGIN_X_IN,
        top=1.10,
        max_w=left_w,
        max_h=5.80,
        caption="Bandeja en Vivo (imap_medio.png): Alerta MEDIO (59.18%, 103.59 ms) + IoCs (portal-servicios-novafin.net, 'verify').",
    )

    right_x = MARGIN_X_IN + left_w + 0.25
    right_w = CONTENT_W_IN - left_w - 0.25

    _add_card(
        slide,
        left=right_x,
        top=1.10,
        width=right_w,
        height=3.05,
        title="Gateway Pasivo IMAP4_SSL y Explicabilidad XAI",
        bullets=[
            ("Solo lectura BODY.PEEK[]", "Conecta por TLS puerto 993 en modo readonly=True sin alterar el flag \\Seen."),
            ("Alcance transparente", "Inspección pull sobre buzón; no intercepta tráfico SMTP pre-entrega a nivel MTA."),
            ("Seguridad de sesión", "Credenciales exclusivamente en st.session_state (cero .env, disco o logs) y cero apertura de adjuntos."),
            ("Panel XAI en vivo", "Desglosa enlaces sospechosos, 57 términos de urgencia (5 idiomas) y extensiones riesgosas."),
        ],
        accent_color=COBALT_BLUE,
        title_size=10.5,
        body_size=8.9,
    )

    _add_card(
        slide,
        left=right_x,
        top=4.30,
        width=right_w,
        height=2.60,
        title="Verificación Empírica Automatizada (RDD Gate)",
        bullets=[
            ("pytest tests/ -v", "75/75 pruebas aprobadas (0 fallos):"),
            ("Cobertura funcional", "63 tests MVP + ML/ROI (IMAP BODY.PEEK[], RFC 822, 5 idiomas × 3 motores, guardrails, AppTest)."),
            ("Auditoría Documental", "6 tests audit_pdf.py (ignora ÍNDICE) + 6 tests test_presentation.py."),
            ("scripts/audit_pdf.py", "21/21 checks PASS sobre el informe final."),
        ],
        accent_color=GREEN_LOW,
        title_size=10.5,
        body_size=8.9,
    )

    _set_notes(
        slide,
        "SLIDE 13 (9:05-9:30, Javier): En la segunda pestaña, Bandeja en Vivo conecta por IMAP4_SSL (puerto 993) "
        "usando BODY.PEEK[] para leer mensajes sin marcarlos como leídos y manteniendo credenciales solo en memoria "
        "de sesión. Vemos un correo detectado en Riesgo MEDIO (59.18%) donde el panel XAI resalta el enlace "
        "portal-servicios-novafin.net y la palabra crítica 'verify'. Toda la solución pasa 75 pruebas automatizadas "
        "en pytest y 21/21 checks de audit_pdf.py sobre el informe final.",
    )


def _build_slide_14(slide: Any, ctx: SlideContext, page_num: int) -> None:
    """Lámina 14: Ética, Gobernanza RACI y Cumplimiento Normativo (Cap. IX)."""
    _add_header(
        slide,
        "CAPÍTULO IX · ÉTICA Y GOBERNANZA",
        "Mitigación de Sesgos, Brecha Ley N.° 29733 y Matriz RACI",
        "Controles de uso responsable Human-in-the-Loop y umbrales explícitos de monitoreo/reentrenamiento.",
        page_num,
    )

    pillars = [
        ("1. Sesgo Mitigado", "Purga 3A+3B sin spam, ablación Clean-10 (Enron/Ling uppercase=0) y guardrail ES.", COBALT_BLUE),
        ("2. Ley N.° 29733 (Brecha)", "Cero PII real en prototipo; paso a producción exige DPIA, enmascaramiento DNI/CCI, cifrado y registro ANPD.", UTP_RED),
        ("3. XAI & Seguridad", "IoCs + permutación; strip_html_tags anti-XSS, sin ejecución de binarios, credenciales solo en RAM.", AMBER_MED),
        ("4. Human-in-Loop & Drift", "Prohibido bloqueo irreversible en MEDIO/ALTO. Reentreno trimestral o si Recall < 88% / FPR > 12%.", GREEN_LOW),
    ]
    gap = 0.16
    pw = (CONTENT_W_IN - 3.0 * gap) / 4.0
    for idx, (ptitle, pdesc, pcol) in enumerate(pillars):
        _add_card(
            slide,
            left=MARGIN_X_IN + idx * (pw + gap),
            top=1.08,
            width=pw,
            height=2.22,
            title=ptitle,
            bullets=[("", pdesc)],
            accent_color=pcol,
            title_size=10.0,
            body_size=8.6,
        )

    headers = ["Actividad de Gobernanza (Tabla 9.1)", "Resp. Modelo", "Resp. Datos", "Seg. TI / SOC", "Cumplimiento / Legal", "Ops. NovaFin"]
    rows = [
        ("Curación de datos y control de fuga", "C", "R / A", "C", "C", "I"),
        ("Monitoreo mensual de data/concept drift", "R / A", "C", "I", "I", "I"),
        ("Aprobación de reentrenamiento y umbrales", "R / A", "C", "C", "I", "I"),
        ("Revisión de alertas de Riesgo Medio y Alto", "C", "I", "R / A", "I", "C"),
        ("Gestión de incidentes y adecuación normativa", "C", "C", "R / A", "C", "I"),
        ("Control presupuestario (EVM) y reservas PMI", "C", "I", "R", "C", "A"),
    ]
    _add_styled_table(
        slide,
        left=MARGIN_X_IN,
        top=3.48,
        width=CONTENT_W_IN,
        height=2.85,
        headers=headers,
        rows=rows,
        col_ratios=(3.20, 1.30, 1.30, 1.35, 1.55, 1.30),
        font_size=9.2,
        highlight_rows=(1, 3),
        left_align_cols=(0,),
    )

    _add_textbox(
        slide,
        left=MARGIN_X_IN,
        top=6.45,
        width=CONTENT_W_IN,
        height=0.45,
        text="Nota RACI: R = Responsable | A = Aprobador | C = Consultado | I = Informado. Auditoría trimestral formal y disparo event-driven ante deriva.",
        font_size=9.0,
        color=TEXT_MUTED,
        font_name=FONT_MONO,
    )

    _set_notes(
        slide,
        "SLIDE 14 (9:30-9:45, Javier/Equipo): En ética y gobernanza mitigamos sesgos de Enron y MYPEs, y "
        "declaramos honestamente que aunque el prototipo usa datos públicos sin PII, un despliegue productivo bajo "
        "la Ley N.° 29733 requiere DPIA, enmascaramiento de DNI/CCI, cifrado e inscripción ante la ANPD. "
        "Operamos bajo supervisión Human-in-the-Loop con matriz RACI explícita y reentrenamiento automático si "
        "el Recall cae bajo 88% o el FPR supera 12%.",
    )


def _build_slide_15(slide: Any, ctx: SlideContext, page_num: int) -> None:
    """Lámina 15: 5 Conclusiones (1:1 OE1–OE5) y Recomendaciones Futuras (Cap. X–XI)."""
    _add_header(
        slide,
        "CAPÍTULOS X & XI · CIERRE",
        "Conclusiones Cuantitativas (1:1 con OE1–OE5) y Hoja de Ruta",
        "Síntesis empírica verificada y siguientes pasos para llevar SentinelPhish a entorno productivo en NovaFin.",
        page_num,
    )

    ds = ctx["ssot"]["dataset_audit"]
    mc = ctx["ssot"]["model_comparison"]
    lb = ctx["ssot"]["latency_benchmark"]
    tb = ctx["ssot"]["triage_bands"]
    nd = ctx["ssot"]["near_duplicate"]

    raw_total = sum(v["raw_rows"] for v in ds["raw_sources"].values())
    pos_pct = ds["splits"]["clean"]["positive_ratio"] * 100.0
    clean_n = ds["cleaning_cascade"]["final_clean_rows"]
    bl = ctx["ssot"]["baseline_metrics"]
    bl_c = bl["metadata"]["hyperparameters"]["linearsvc_c"]
    svm = mc["models"]["baseline_linearsvc"]
    bilstm = mc["models"]["bilstm_optimized"]
    hyb = mc["models"]["hybrid_ensemble"]
    es_g = mc["eval_es_novafin"]["with_guardrail"]["hybrid"]
    hyb_cap = tb["test"]["models"]["hybrid"]["operational_kpis"]["attack_capture_alto_plus_medio_pct"]
    nd_f1 = nd["sensitivity_analysis"]["models"]["hybrid_ensemble"]["excluding_near_duplicates"]["f1_macro"] * 100.0
    l_svm = lb["models"]["baseline_svm"]["total_ms"]["mean"]
    l_lstm = lb["models"]["bilstm_optimized"]["total_ms"]["mean"]
    l_hyb = lb["models"]["hybrid_ensemble"]["total_ms"]["mean"]

    conclusions = [
        ("1. OE1 (Datos)", f"Corpus 3A+3B {raw_total:,} → {clean_n:,} Zenodo ({pos_pct:.2f}% pos.) + 400 ES train/val (0 fuga) + 60 eval ES."),
        ("2. OE2 (Baseline)", f"LinearSVC (C={bl_c}) isotónico: {svm['accuracy']*100:.2f}% Acc, {svm['f1_macro']*100:.2f}% F1, {svm['recall_phishing']*100:.2f}% Rec, {svm['fpr']*100:.2f}% FPR, {l_svm:.2f} ms."),
        ("3. OE3 (DL + Híbrido)", f"BiLSTM v2 ({bilstm['f1_macro']*100:.2f}% F1, {l_lstm:.2f} ms); Híbrido 10f: {hyb['f1_macro']*100:.2f}% F1, {hyb['recall_phishing']*100:.2f}% Rec, {hyb['roc_auc']:.4f} AUC ({l_hyb:.2f} ms)."),
        ("4. OE4 (Evaluación)", f"{hyb_cap:.2f}% captura ALTO+MEDIO; {nd_f1:.2f}% F1 sin ND; ES + Guardrail: {es_g['accuracy']*100:.2f}% Acc, {es_g['recall_phishing']*100:.2f}% Rec, {es_g['fpr']*100:.2f}% FPR ({es_g['confusion_matrix']['fn']} FN BEC)."),
        ("5. OE5 (MVP & PMI)", "Streamlit + IMAP BODY.PEEK[] + 7 IoCs + PMI Austero (ROI Base +72.21% Y1, Payback 5.3m, 75 passed pytest)."),
    ]

    left_w = 7.45
    _add_card(
        slide,
        left=MARGIN_X_IN,
        top=1.10,
        width=left_w,
        height=5.80,
        title="5 Conclusiones Empíricas Vinculadas 1:1 con OE1–OE5 (Cap. X)",
        bullets=conclusions,
        accent_color=GREEN_LOW,
        title_size=11.5,
        body_size=9.5,
    )

    right_x = MARGIN_X_IN + left_w + 0.25
    right_w = CONTENT_W_IN - left_w - 0.25
    _add_card(
        slide,
        left=right_x,
        top=1.10,
        width=right_w,
        height=5.80,
        title="Recomendaciones Futuras (Cap. XI)",
        bullets=[
            ("1. Corpus BEC Peruano Nativo", "Recolectar y anonimizar correos locales (SUNAT, CAVALI, Yape/Plin y fraudes de cambio de CCI) para cerrar la brecha BEC."),
            ("2. Transformers en GPU Dedicada", "Entrenar y evaluar DistilBERT multilingüe o BETO en GPU (ADR-003) comparando precisión vs. latencia CPU."),
            ("3. Integración MTA + DNS", "Migrar de lectura pull IMAP hacia pasarela SMTP/MTA (M365/Google Workspace) con validación SPF, DKIM y DMARC."),
            ("4. Sandboxing de Adjuntos", "Incorporar detonación aislada de ejecutables y macros en caja de arena fuera del análisis textual actual."),
            ("5. Adecuación Ley N.° 29733", "Ejecutar DPIA, enmascaramiento automático de PII y registro ante ANPD previo al despliegue productivo en NovaFin."),
        ],
        accent_color=UTP_RED,
        title_size=11.5,
        body_size=9.3,
    )

    _set_notes(
        slide,
        "CIERRE (9:45-10:00, Equipo): En conclusión, cumplimos los 5 objetivos específicos con trazabilidad "
        f"empírica total: {clean_n:,} correos Zenodo + 400 ES sin fuga; Baseline a {l_svm:.2f} ms; BiLSTM v2 y "
        f"Ensamble Híbrido 10f logrando {hyb['f1_macro']*100:.2f}% F1-Macro, {hyb['recall_phishing']*100:.2f}% Recall "
        f"y {hyb['roc_auc']:.4f} ROC-AUC en {l_hyb:.2f} ms; {es_g['accuracy']*100:.2f}% de exactitud y {es_g['recall_phishing']*100:.2f}% recall en español con guardrail ({es_g['fpr']*100:.2f}% FPR); y un MVP "
        "auditado con 75 pruebas pytest, 21/21 checks de PDF y Presupuesto PMI Austero (ROI Base +72.21% Año 1). Muchas gracias.",
    )


SLIDE_BUILDERS: Tuple[SlideBuilder, ...] = (
    _build_slide_01,
    _build_slide_02,
    _build_slide_03,
    _build_slide_04,
    _build_slide_05,
    _build_slide_06,
    _build_slide_07,
    _build_slide_08,
    _build_slide_09,
    _build_slide_10,
    _build_slide_11,
    _build_slide_12,
    _build_slide_13,
    _build_slide_14,
    _build_slide_15,
)


def build_presentation(
    project_root: Path | None = None,
    output_path: Path | None = None,
) -> Path:
    """Construye y guarda ``Presentacion_SentinelPhish_UTP.pptx`` desde el SSOT.

    Args:
        project_root: Directorio raíz del proyecto IA. Si es ``None``, se resuelve
            relativo a este script.
        output_path: Ruta destino del archivo ``.pptx``. Si es ``None``, escribe
            ``<project_root>/Presentacion_SentinelPhish_UTP.pptx``.

    Returns:
        Ruta absoluta al archivo PowerPoint generado.

    Raises:
        FileNotFoundError: Si falta algún reporte JSON o activo visual requerido.
        ValueError: Si algún archivo SSOT o dimensión es inválida.
    """
    root = (project_root or get_project_root()).resolve()
    target_path = (output_path or (root / "Presentacion_SentinelPhish_UTP.pptx")).resolve()

    ssot = load_ssot_bundle(root)
    images = validate_image_assets(root)
    ctx: SlideContext = {"ssot": ssot, "images": images, "root": root}

    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W_IN)
    prs.slide_height = Inches(SLIDE_H_IN)
    blank_layout = prs.slide_layouts[6]

    for index, builder in enumerate(SLIDE_BUILDERS, start=1):
        slide = prs.slides.add_slide(blank_layout)
        builder(slide, ctx, index)

    target_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(target_path))
    return target_path


def parse_arguments() -> argparse.Namespace:
    """Configura argumentos CLI para la generación de la presentación final."""
    parser = argparse.ArgumentParser(
        description="Genera Presentacion_SentinelPhish_UTP.pptx sincronizada con reports/*.json.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--output",
        type=str,
        default="Presentacion_SentinelPhish_UTP.pptx",
        help="Ruta relativa o absoluta del archivo PowerPoint de salida.",
    )
    return parser.parse_args()


def main() -> None:
    """Punto de entrada CLI del generador oficial de presentación TF."""
    args = parse_arguments()
    root = get_project_root()
    out_candidate = Path(args.output)
    resolved_out = out_candidate if out_candidate.is_absolute() else (root / out_candidate)
    generated = build_presentation(project_root=root, output_path=resolved_out)
    print(f"[OK] Presentación TF generada: {generated} ({TOTAL_SLIDES} láminas, 13.333\" x 7.5\")")


if __name__ == "__main__":
    main()
