#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Generador de la Versión Definitiva del PPTX de Exposición (Avance 2)
Basado en el sistema visual de Javier (Claude) con corrección de placeholders,
datos 100% verídicos y figuras reales de alta resolución.
"""

import sys
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = Path(r"c:\gon-sudo\nexus\coursework\2026-2-final-term\ia")
FIG_DIR = BASE_DIR / "figures"
OUTPUT_PPTX = BASE_DIR / "Exposicion_Avance_2_SentinelPhish.pptx"

# Color Palette (Matching Claude / Javier Visual Design)
C_DARK_BG = RGBColor(18, 22, 32)       # #121620 (Dark Title Background)
C_DARK_CARD = RGBColor(35, 42, 59)     # #232a3b (Dark Slide Card)
C_CARD_BG = RGBColor(244, 245, 247)    # #f4f5f7 (Light Slide Card Gray)
C_CARD_DARK = RGBColor(30, 36, 48)     # #1e2430 (Dark Card in Light Slide)
C_WHITE = RGBColor(255, 255, 255)
C_TEXT_DARK = RGBColor(18, 22, 32)     # #121620
C_TEXT_MUTED = RGBColor(100, 116, 139) # #64748b
C_RED = RGBColor(220, 38, 38)          # #dc2626 (UTP Red / Threat Red)
C_GREEN = RGBColor(22, 163, 74)        # #16a34a (Success / Low Risk)
C_AMBER = RGBColor(217, 119, 6)        # #d97706 (Warning / Medium Risk)
C_BORDER_LIGHT = RGBColor(226, 232, 240)


def add_footer(slide, current_page):
    """Agrega el pie de página discreto característico del diseño de Javier."""
    tb = slide.shapes.add_textbox(Inches(0.8), Inches(7.05), Inches(10), Inches(0.35))
    tf = tb.text_frame
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = "NovaFin · Avance 2 · Inteligencia Artificial (38350) · UTP"
    p.font.size = Pt(8.5)
    p.font.color.rgb = C_TEXT_MUTED
    p.font.name = "Segoe UI"

    tb_num = slide.shapes.add_textbox(Inches(12.0), Inches(7.05), Inches(0.6), Inches(0.35))
    tf_num = tb_num.text_frame
    tf_num.margin_left = tf_num.margin_top = tf_num.margin_right = tf_num.margin_bottom = 0
    pn = tf_num.paragraphs[0]
    pn.alignment = PP_ALIGN.RIGHT
    pn.text = str(current_page)
    pn.font.size = Pt(8.5)
    pn.font.color.rgb = C_TEXT_MUTED
    pn.font.name = "Segoe UI"


def add_slide_title(slide, title_text):
    """Agrega el título limpio en sans-serif de las diapositivas interiores."""
    tb = slide.shapes.add_textbox(Inches(0.8), Inches(0.6), Inches(11.7), Inches(0.7))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = C_TEXT_DARK
    p.font.name = "Segoe UI"


def set_notes(slide, notes_text):
    """Configura las notas del moderador (Presenter Notes)."""
    slide.notes_slide.notes_text_frame.text = notes_text


def build_definitive_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: PORTADA DARK (CLONADA DEL ESTILO DE JAVIER, SIN PLACEHOLDERS)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    bg1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = C_DARK_BG
    bg1.line.fill.background()

    # Logo UTP (Red box with white bold text)
    utp_box = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(0.8), Inches(1.8), Inches(0.85))
    utp_box.fill.solid()
    utp_box.fill.fore_color.rgb = C_RED
    utp_box.line.fill.background()
    utp_tf = utp_box.text_frame
    utp_tf.margin_left = utp_tf.margin_top = utp_tf.margin_right = utp_tf.margin_bottom = 0
    utp_p = utp_tf.paragraphs[0]
    utp_p.alignment = PP_ALIGN.CENTER
    utp_p.text = "U T P"
    utp_p.font.size = Pt(24)
    utp_p.font.bold = True
    utp_p.font.color.rgb = C_WHITE
    utp_p.font.name = "Arial Black"

    # Top Right Brand Badge (REEMPLAZA AL PLACEHOLDER)
    novafin_box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(9.8), Inches(0.8), Inches(2.7), Inches(0.85))
    novafin_box.fill.solid()
    novafin_box.fill.fore_color.rgb = C_DARK_CARD
    novafin_box.line.color.rgb = RGBColor(60, 70, 95)
    novafin_tf = novafin_box.text_frame
    novafin_tf.margin_left = Inches(0.15)
    novafin_tf.margin_top = Inches(0.15)
    np1 = novafin_tf.paragraphs[0]
    np1.text = "🛡️ NovaFin Soluciones"
    np1.font.size = Pt(11)
    np1.font.bold = True
    np1.font.color.rgb = C_WHITE
    np2 = novafin_tf.add_paragraph()
    np2.text = "Gateway de Ciberseguridad"
    np2.font.size = Pt(9.5)
    np2.font.color.rgb = RGBColor(148, 163, 184)

    # Title & Subtitle
    tb_title = s1.shapes.add_textbox(Inches(0.8), Inches(2.1), Inches(11.7), Inches(1.8))
    tf_t = tb_title.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = tf_t.margin_top = tf_t.margin_right = tf_t.margin_bottom = 0

    p_t1 = tf_t.paragraphs[0]
    p_t1.text = "Sistema Inteligente de Detección de Phishing"
    p_t1.font.size = Pt(36)
    p_t1.font.bold = True
    p_t1.font.color.rgb = C_WHITE
    p_t1.font.name = "Segoe UI"

    p_t2 = tf_t.add_paragraph()
    p_t2.text = "mediante NLP y Aprendizaje Profundo"
    p_t2.font.size = Pt(24)
    p_t2.font.bold = True
    p_t2.font.color.rgb = C_RED
    p_t2.font.name = "Segoe UI"
    p_t2.space_before = Pt(8)

    p_t3 = tf_t.add_paragraph()
    p_t3.text = "Avance 2 — Proyecto Aplicado de Inteligencia Artificial (38350) · UTP San Juan de Lurigancho · Caso NovaFin Soluciones Financieras S.A.C."
    p_t3.font.size = Pt(12)
    p_t3.font.color.rgb = RGBColor(148, 163, 184)
    p_t3.space_before = Pt(14)

    # 3 Member Cards (Dark Theme)
    members = [
        ("Flavio Gonzalo Oré Chávez", "Líder Técnico & Arquitectura IA"),
        ("Julio Cesar Huaman Franco", "Ingeniería de Datos & Evaluación"),
        ("Javier Enrique Zumaeta Cabello", "Integración MVP & Gobernanza")
    ]
    card_w = Inches(3.64)
    card_gap = Inches(0.39)
    for i, (name, role) in enumerate(members):
        c_left = Inches(0.8) + i * (card_w + card_gap)
        m_card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, c_left, Inches(4.5), card_w, Inches(1.3))
        m_card.fill.solid()
        m_card.fill.fore_color.rgb = C_DARK_CARD
        m_card.line.fill.background()

        mtf = m_card.text_frame
        mtf.word_wrap = True
        mtf.margin_left = Inches(0.2)
        mtf.margin_top = Inches(0.22)
        
        mp1 = mtf.paragraphs[0]
        mp1.text = name
        mp1.font.size = Pt(12)
        mp1.font.bold = True
        mp1.font.color.rgb = C_WHITE

        mp2 = mtf.add_paragraph()
        mp2.text = role
        mp2.font.size = Pt(10)
        mp2.font.color.rgb = RGBColor(148, 163, 184)
        mp2.space_before = Pt(4)

    # Teacher Footer
    tb_doc = s1.shapes.add_textbox(Inches(0.8), Inches(6.3), Inches(8), Inches(0.4))
    tf_doc = tb_doc.text_frame
    tf_doc.margin_left = tf_doc.margin_top = 0
    p_doc = tf_doc.paragraphs[0]
    p_doc.text = "Docente: Prof. Jimmy Johan Ramos Ruelas"
    p_doc.font.size = Pt(12)
    p_doc.font.color.rgb = RGBColor(148, 163, 184)

    set_notes(s1, (
        "GUION DE JAVIER ZUMAETA (00:00 - 00:45):\n"
        "'Buenos días, profesor Ramos y compañeros. El día de hoy presentamos el Avance 2 de nuestro proyecto: "
        "Sistema Inteligente de Detección de Phishing mediante NLP y Aprendizaje Profundo aplicado a NovaFin Soluciones Financieras S.A.C. "
        "Nuestro equipo está conformado por Julio Huaman en ingeniería de datos y evaluación, Flavio Oré en liderazgo técnico y arquitectura, "
        "y quien les habla, Javier Zumaeta, en integración MVP y gobernanza. Damos inicio con el contexto de la organización.'"
    ))

    # =========================================================================
    # SLIDE 2: NOVAFIN Y EL DESAFÍO DEL SPEAR-PHISHING (LIGHT THEME)
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    add_slide_title(s2, "NovaFin y el desafío del spear-phishing")

    # Left Box: NovaFin details
    c_left = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.5), Inches(5.6), Inches(2.7))
    c_left.fill.solid()
    c_left.fill.fore_color.rgb = C_CARD_BG
    c_left.line.fill.background()
    ctf = c_left.text_frame
    ctf.word_wrap = True
    ctf.margin_left = ctf.margin_top = Inches(0.25)
    
    cp0 = ctf.paragraphs[0]
    cp0.text = "NovaFin Soluciones Financieras S.A.C."
    cp0.font.size = Pt(13)
    cp0.font.bold = True
    cp0.font.color.rgb = C_TEXT_DARK
    cp0.space_after = Pt(8)

    for item in [
        "•  Fintech peruana en Lima Metropolitana (Sede SJL)",
        "•  Microcréditos productivos y factoring digital para MYPEs",
        "•  ≈45 colaboradores: Operaciones, Atención, Riesgos y TI",
        "•  El correo es el canal de contratos, cesión en CAVALI y comprobantes"
    ]:
        p = ctf.add_paragraph()
        p.text = item
        p.font.size = Pt(10.5)
        p.font.color.rgb = C_TEXT_DARK
        p.space_after = Pt(4)

    # Right Box: Giant 18.5%
    c_right = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.5), Inches(5.7), Inches(2.7))
    c_right.fill.solid()
    c_right.fill.fore_color.rgb = C_CARD_DARK
    c_right.line.fill.background()
    rtf = c_right.text_frame
    rtf.word_wrap = True
    rtf.margin_left = rtf.margin_top = Inches(0.3)

    rp1 = rtf.paragraphs[0]
    rp1.text = "18.5%"
    rp1.font.size = Pt(56)
    rp1.font.bold = True
    rp1.font.color.rgb = C_RED
    rp1.font.name = "Segoe UI"

    rp2 = rtf.add_paragraph()
    rp2.text = "de los colaboradores interactuó con enlaces no verificados o archivos sospechosos en los simulacros de seguridad internos."
    rp2.font.size = Pt(12)
    rp2.font.color.rgb = C_WHITE
    rp2.space_before = Pt(4)

    # Vector de Ataque Horizontal Flow
    tb_vec = s2.shapes.add_textbox(Inches(0.8), Inches(4.5), Inches(6), Inches(0.4))
    tb_vec.text_frame.margin_left = tb_vec.text_frame.margin_top = 0
    vp = tb_vec.text_frame.paragraphs[0]
    vp.text = "Vector de ataque"
    vp.font.size = Pt(14)
    vp.font.bold = True
    vp.font.color.rgb = C_TEXT_DARK

    boxes = [
        ("Remitente fraudulento", C_CARD_DARK, C_WHITE),
        ("Falso comprobante de factoring", C_CARD_DARK, C_WHITE),
        ("Colaborador vulnerable", C_CARD_DARK, C_WHITE),
        ("Exposición de credenciales", C_RED, C_WHITE)
    ]
    b_w = Inches(2.55)
    b_h = Inches(1.0)
    arrow_w = Inches(0.4)
    start_x = Inches(0.8)

    for i, (b_text, b_bg, b_fg) in enumerate(boxes):
        cur_x = start_x + i * (b_w + arrow_w)
        bx = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cur_x, Inches(5.0), b_w, b_h)
        bx.fill.solid()
        bx.fill.fore_color.rgb = b_bg
        bx.line.fill.background()
        
        bxtf = bx.text_frame
        bxtf.word_wrap = True
        bxp = bxtf.paragraphs[0]
        bxp.alignment = PP_ALIGN.CENTER
        bxp.text = b_text
        bxp.font.size = Pt(11)
        bxp.font.bold = True
        bxp.font.color.rgb = b_fg

        if i < 3:
            arr_box = s2.shapes.add_textbox(cur_x + b_w, Inches(5.2), arrow_w, Inches(0.6))
            arr_tf = arr_box.text_frame
            arr_tf.margin_left = arr_tf.margin_top = 0
            arr_p = arr_tf.paragraphs[0]
            arr_p.alignment = PP_ALIGN.CENTER
            arr_p.text = "➔"
            arr_p.font.size = Pt(16)
            arr_p.font.color.rgb = C_TEXT_MUTED

    # Bottom note
    tb_bot = s2.shapes.add_textbox(Inches(0.8), Inches(6.3), Inches(11.7), Inches(0.4))
    bot_tf = tb_bot.text_frame
    bot_tf.margin_left = bot_tf.margin_top = 0
    bot_p = bot_tf.paragraphs[0]
    bot_p.text = "Los filtros por listas negras y reglas estáticas no discriminan la ingeniería social dirigida."
    bot_p.font.size = Pt(10.5)
    bot_p.font.italic = True
    bot_p.font.color.rgb = C_TEXT_MUTED

    add_footer(s2, 2)
    set_notes(s2, (
        "GUION DE JAVIER ZUMAETA (00:45 - 01:50):\n"
        "'NovaFin es una fintech peruana que procesa operaciones de microcrédito y factoring digital para pequeñas y microempresas, "
        "gestionando facturas negociables vinculadas a la plataforma CAVALI. Sus 45 colaboradores reciben continuamente órdenes de pago y cesiones de facturas. "
        "Sin embargo, simulacros internos revelaron que un 18.5% de los analistas interactuó con enlaces no verificados.\n"
        "Si un atacante suplanta un banco o a CAVALI mediante spear phishing, puede desviar liquidaciones de crédito. Pero si el filtro bloquea correos legítimos por error, "
        "paraliza la cadena de pagos de las pymes. Por ello, la organización requiere un sistema inteligente con clasificación multiclase de riesgo y alta selectividad.'"
    ))

    # =========================================================================
    # SLIDE 3: PREGUNTA DE INVESTIGACIÓN Y CRITERIOS DE ÉXITO
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    add_slide_title(s3, "Pregunta de investigación y criterios de éxito")

    # Dark Banner with Research Question
    q_card = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.5), Inches(11.7), Inches(1.3))
    q_card.fill.solid()
    q_card.fill.fore_color.rgb = C_CARD_DARK
    q_card.line.fill.background()
    qtf = q_card.text_frame
    qtf.word_wrap = True
    qtf.margin_left = qtf.margin_right = Inches(0.3)
    qtf.margin_top = Inches(0.2)
    qp = qtf.paragraphs[0]
    qp.text = "¿En qué medida un prototipo inteligente basado en NLP y aprendizaje profundo optimiza la detección y clasificación de correos de phishing en tres niveles de criticidad (Bajo, Medio y Alto) dentro de un entorno controlado en NovaFin?"
    qp.font.size = Pt(13.5)
    qp.font.italic = True
    qp.font.color.rgb = C_WHITE

    # Left: Objetivo General
    tb_og = s3.shapes.add_textbox(Inches(0.8), Inches(3.1), Inches(5.6), Inches(0.4))
    og_p = tb_og.text_frame.paragraphs[0]
    og_p.text = "Objetivo general"
    og_p.font.size = Pt(16)
    og_p.font.bold = True
    og_p.font.color.rgb = C_RED

    tb_og_desc = s3.shapes.add_textbox(Inches(0.8), Inches(3.6), Inches(5.6), Inches(2.8))
    og_tf = tb_og_desc.text_frame
    og_tf.word_wrap = True
    og_tf.margin_left = og_tf.margin_top = 0

    items_og = [
        "•  Desarrollar y evaluar un prototipo funcional de NLP y aprendizaje profundo para detectar phishing",
        "•  Clasificar cada correo en tres niveles de criticidad operativa (Bajo, Medio y Alto)",
        "•  Validar en entorno controlado para la seguridad de la información de NovaFin"
    ]
    for idx, item in enumerate(items_og):
        p = og_tf.add_paragraph() if idx > 0 else og_tf.paragraphs[0]
        p.text = item
        p.font.size = Pt(11)
        p.font.color.rgb = C_TEXT_DARK
        p.space_after = Pt(10)

    # Right: Acceptance Criteria Table
    tbl_shape = s3.shapes.add_table(6, 2, Inches(6.8), Inches(3.1), Inches(5.7), Inches(3.4))
    t3 = tbl_shape.table
    t3.columns[0].width = Inches(3.2)
    t3.columns[1].width = Inches(2.5)

    crit_rows = [
        ("Métrica", "Criterio de aceptación"),
        ("Recall (phishing)", "≥ 88.0%"),
        ("False Positive Rate", "≤ 12.0%"),
        ("F1-Score macro", "≥ 85.0%"),
        ("ROC-AUC", "≥ 0.92"),
        ("Latencia de inferencia (CPU)", "≤ 150 ms")
    ]
    for r_idx, (col1, col2) in enumerate(crit_rows):
        c1 = t3.cell(r_idx, 0)
        c2 = t3.cell(r_idx, 1)
        c1.text = col1
        c2.text = col2
        
        p_c1 = c1.text_frame.paragraphs[0]
        p_c2 = c2.text_frame.paragraphs[0]
        p_c1.font.size = Pt(11)
        p_c2.font.size = Pt(11)
        p_c1.font.name = p_c2.font.name = "Segoe UI"

        if r_idx == 0:
            c1.fill.solid()
            c1.fill.fore_color.rgb = C_CARD_DARK
            c2.fill.solid()
            c2.fill.fore_color.rgb = C_CARD_DARK
            p_c1.font.bold = p_c2.font.bold = True
            p_c1.font.color.rgb = p_c2.font.color.rgb = C_WHITE
        else:
            c1.fill.solid()
            c1.fill.fore_color.rgb = C_CARD_BG if r_idx % 2 == 1 else C_WHITE
            c2.fill.solid()
            c2.fill.fore_color.rgb = C_CARD_BG if r_idx % 2 == 1 else C_WHITE
            p_c1.font.color.rgb = C_TEXT_DARK
            p_c2.font.bold = True
            p_c2.font.color.rgb = C_RED

    add_footer(s3, 3)
    set_notes(s3, (
        "GUION DE JAVIER ZUMAETA (01:50 - 03:00):\n"
        "'Nuestra pregunta central evalúa en qué medida un modelo híbrido de NLP y Deep Learning optimiza la detección en tres niveles de riesgo. "
        "Como levantamiento directo a las observaciones del profesor, nuestro Objetivo General se delimita a desarrollar y evaluar un prototipo funcional en entorno controlado.\n"
        "Asimismo, establecimos ex-ante nuestros Criterios de Aceptación Cuantitativos: exigimos un Recall mínimo de 88% para no dejar pasar ataques críticos, "
        "y un False Positive Rate máximo de 12% para no interrumpir el flujo legítimo de factoring en NovaFin. Doy pase a mi compañero Julio Huaman para el Estado del Arte y los datos.'"
    ))

    # =========================================================================
    # SLIDE 4: ESTADO DEL ARTE: DE REGLAS ESTÁTICAS A TRANSFORMERS
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    add_slide_title(s4, "Estado del arte: de reglas estáticas a Transformers")

    # 3 Top Columns
    col_w = Inches(3.64)
    col_gap = Inches(0.39)
    col_data = [
        ("1", "Tradicional", [
            "•  TF-IDF + SVM / Regresión Logística",
            "•  Rápidos: línea base del proyecto",
            "•  Vulnerables a la ofuscación léxica"
        ]),
        ("2", "Recurrente", [
            "•  LSTM y RCNN (Fang et al., 2019)",
            "•  Capturan la secuencia de palabras",
            "•  Contexto global limitado"
        ]),
        ("3", "Atención (Transformers)", [
            "•  BERT (Devlin 2019; Li & Xiao 2020)",
            "•  DistilBERT (Sanh 2019; Linh 2026)",
            "•  Estado del arte contextual"
        ])
    ]

    for i, (num_str, header_str, bullet_list) in enumerate(col_data):
        c_x = Inches(0.8) + i * (col_w + col_gap)
        c_box = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, c_x, Inches(1.5), col_w, Inches(2.7))
        c_box.fill.solid()
        c_box.fill.fore_color.rgb = C_CARD_BG
        c_box.line.fill.background()

        # Circle Badge with Number
        cir = s4.shapes.add_shape(MSO_SHAPE.OVAL, c_x + Inches(0.25), Inches(1.75), Inches(0.45), Inches(0.45))
        cir.fill.solid()
        cir.fill.fore_color.rgb = C_RED
        cir.line.fill.background()
        cir_tf = cir.text_frame
        cir_tf.margin_left = cir_tf.margin_top = 0
        cir_p = cir_tf.paragraphs[0]
        cir_p.alignment = PP_ALIGN.CENTER
        cir_p.text = num_str
        cir_p.font.size = Pt(12)
        cir_p.font.bold = True
        cir_p.font.color.rgb = C_WHITE

        # Header Text
        th_box = s4.shapes.add_textbox(c_x + Inches(0.8), Inches(1.78), col_w - Inches(0.9), Inches(0.4))
        th_p = th_box.text_frame.paragraphs[0]
        th_p.text = header_str
        th_p.font.size = Pt(13)
        th_p.font.bold = True
        th_p.font.color.rgb = C_TEXT_DARK

        # Bullets
        bl_box = s4.shapes.add_textbox(c_x + Inches(0.25), Inches(2.4), col_w - Inches(0.5), Inches(1.6))
        bl_tf = bl_box.text_frame
        bl_tf.word_wrap = True
        bl_tf.margin_left = bl_tf.margin_top = 0
        for b_idx, b_text in enumerate(bullet_list):
            p = bl_tf.add_paragraph() if b_idx > 0 else bl_tf.paragraphs[0]
            p.text = b_text
            p.font.size = Pt(10.5)
            p.font.color.rgb = C_TEXT_DARK
            p.space_after = Pt(4)

    # Bottom Dark Banner with 97%, 40%, 66M
    bot_card = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(4.5), Inches(11.7), Inches(2.1))
    bot_card.fill.solid()
    bot_card.fill.fore_color.rgb = C_CARD_DARK
    bot_card.line.fill.background()

    # Left note in banner
    dec_box = s4.shapes.add_textbox(Inches(1.1), Inches(4.8), Inches(3.5), Inches(1.4))
    dec_tf = dec_box.text_frame
    dec_tf.word_wrap = True
    dec_p1 = dec_tf.paragraphs[0]
    dec_p1.text = "Decisión del equipo"
    dec_p1.font.size = Pt(12)
    dec_p1.font.bold = True
    dec_p1.font.color.rgb = C_RED

    dec_p2 = dec_tf.add_paragraph()
    dec_p2.text = "Baseline TF-IDF + LinearSVC calibrado vs. DistilBERT fine-tuned"
    dec_p2.font.size = Pt(11)
    dec_p2.font.color.rgb = C_WHITE
    dec_p2.space_before = Pt(4)

    # 3 Big Metrics in banner
    stat_cols = [
        ("97%", "del entendimiento de BERT"),
        ("40%", "menos peso computacional"),
        ("66M", "parámetros: ágil en CPU")
    ]
    stat_start_x = Inches(4.9)
    stat_w = Inches(2.4)
    for i, (big_num, sub_desc) in enumerate(stat_cols):
        s_box = s4.shapes.add_textbox(stat_start_x + i * stat_w, Inches(4.7), stat_w, Inches(1.5))
        s_tf = s_box.text_frame
        s_tf.word_wrap = True
        s_tf.margin_left = s_tf.margin_top = 0
        
        sp1 = s_tf.paragraphs[0]
        sp1.text = big_num
        sp1.font.size = Pt(36)
        sp1.font.bold = True
        sp1.font.color.rgb = C_WHITE

        sp2 = s_tf.add_paragraph()
        sp2.text = sub_desc
        sp2.font.size = Pt(9.5)
        sp2.font.color.rgb = RGBColor(148, 163, 184)
        sp2.space_before = Pt(2)

    add_footer(s4, 4)
    set_notes(s4, (
        "GUION DE JULIO HUAMAN (03:00 - 04:10):\n"
        "'Gracias, Javier. En la revisión sistemática del Estado del Arte construimos una matriz comparativa de antecedentes. "
        "Vimos que los clasificadores lineales con TF-IDF son rápidos pero vulnerables a la ofuscación léxica. Por otro lado, BERT puro ofrece alta precisión "
        "pero tiene 110 millones de parámetros y es pesado para despliegue ágil.\n"
        "Por ello, seleccionamos una doble estrategia: un Baseline sólido con TF-IDF y LinearSVC calibrado, y un modelo avanzado con DistilBERT fine-tuning, "
        "el cual retiene el 97% del entendimiento del lenguaje requiriendo 40% menos recursos y operando en CPU local.'"
    ))

    # =========================================================================
    # SLIDE 5: CORPUS ZENODO Y PIPELINES DE PREPROCESAMIENTO
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    add_slide_title(s5, "Corpus Zenodo y pipelines de preprocesamiento")

    # Top Left Card
    c_zen = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.5), Inches(5.6), Inches(2.4))
    c_zen.fill.solid()
    c_zen.fill.fore_color.rgb = C_CARD_BG
    c_zen.line.fill.background()
    ztf = c_zen.text_frame
    ztf.word_wrap = True
    ztf.margin_left = ztf.margin_top = Inches(0.2)

    zp0 = ztf.paragraphs[0]
    zp0.text = "Phishing Email Curated Datasets"
    zp0.font.size = Pt(13)
    zp0.font.bold = True
    zp0.font.color.rgb = C_TEXT_DARK
    zp0.space_after = Pt(6)

    for it in [
        "•  Champa et al. (IEEE ICMI 2024) · CC-BY 4.0",
        "•  DOI 10.5281/zenodo.8339691",
        "•  Nazario 7.8 MB · SpamAssassin 14.9 MB · Enron 44.8 MB",
        "•  37,117 correos únicos (23 duplicados exactos eliminados)"
    ]:
        p = ztf.add_paragraph()
        p.text = it
        p.font.size = Pt(10)
        p.font.color.rgb = C_TEXT_DARK
        p.space_after = Pt(3)

    # Top Right: Real Embedded Figure (class_distribution.png)
    c_fig = FIG_DIR / "class_distribution.png"
    if c_fig.exists():
        s5.shapes.add_picture(str(c_fig), Inches(6.8), Inches(1.5), Inches(5.7), Inches(2.4))

    # Middle Banner: Split bar
    tb_sp_title = s5.shapes.add_textbox(Inches(0.8), Inches(4.05), Inches(11.7), Inches(0.35))
    tb_sp_title.text_frame.margin_left = tb_sp_title.text_frame.margin_top = 0
    sp_p = tb_sp_title.text_frame.paragraphs[0]
    sp_p.text = "División estratificada (random_state = 42), sin fuga de datos"
    sp_p.font.size = Pt(12)
    sp_p.font.bold = True
    sp_p.font.color.rgb = C_TEXT_DARK

    # 3 Segments of Split Bar
    bar_y = Inches(4.45)
    bar_h = Inches(0.65)
    
    # Train 70% (8.2 inches)
    b_train = s5.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), bar_y, Inches(8.2), bar_h)
    b_train.fill.solid()
    b_train.fill.fore_color.rgb = C_CARD_DARK
    b_train.line.fill.background()
    bt_p = b_train.text_frame.paragraphs[0]
    bt_p.alignment = PP_ALIGN.CENTER
    bt_p.text = "Train 70% · 25,981"
    bt_p.font.size = Pt(11)
    bt_p.font.bold = True
    bt_p.font.color.rgb = C_WHITE

    # Val 15% (1.75 inches)
    b_val = s5.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(9.0), bar_y, Inches(1.75), bar_h)
    b_val.fill.solid()
    b_val.fill.fore_color.rgb = RGBColor(71, 85, 105)
    b_val.line.fill.background()
    bv_p = b_val.text_frame.paragraphs[0]
    bv_p.alignment = PP_ALIGN.CENTER
    bv_p.text = "Val 15% · 5,567"
    bv_p.font.size = Pt(10)
    bv_p.font.bold = True
    bv_p.font.color.rgb = C_WHITE

    # Test 15% (1.75 inches)
    b_test = s5.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(10.75), bar_y, Inches(1.75), bar_h)
    b_test.fill.solid()
    b_test.fill.fore_color.rgb = C_RED
    b_test.line.fill.background()
    bte_p = b_test.text_frame.paragraphs[0]
    bte_p.alignment = PP_ALIGN.CENTER
    bte_p.text = "Test 15% · 5,569"
    bte_p.font.size = Pt(10)
    bte_p.font.bold = True
    bte_p.font.color.rgb = C_WHITE

    # Bottom 3 Pipeline Cards
    p_w = Inches(3.64)
    p_gap = Inches(0.39)
    p_data = [
        ("Pipeline A", "TF-IDF (baseline)\n10,000 unigramas y bigramas, sublinear TF"),
        ("Pipeline B", "WordPiece (DistilBERT)\nTokenización subléxica, max_length = 512"),
        ("Pipeline C", "Features estructurales\nURLs, dominio, allowlist institucional y urgencia")
    ]
    for i, (p_title, p_desc) in enumerate(p_data):
        c_x = Inches(0.8) + i * (p_w + p_gap)
        c_p = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, c_x, Inches(5.3), p_w, Inches(1.4))
        c_p.fill.solid()
        c_p.fill.fore_color.rgb = C_CARD_BG
        c_p.line.fill.background()

        ptf = c_p.text_frame
        ptf.word_wrap = True
        ptf.margin_left = ptf.margin_top = Inches(0.18)

        pp1 = ptf.paragraphs[0]
        pp1.text = p_title
        pp1.font.size = Pt(12)
        pp1.font.bold = True
        pp1.font.color.rgb = C_RED

        pp2 = ptf.add_paragraph()
        pp2.text = p_desc
        pp2.font.size = Pt(9.5)
        pp2.font.color.rgb = C_TEXT_DARK
        pp2.space_before = Pt(3)

    add_footer(s5, 5)
    set_notes(s5, (
        "GUION DE JULIO HUAMAN (04:10 - 05:20):\n"
        "'Para subsanar la observación sobre el origen de datos, formalizamos la adopción del benchmark de Champa y colaboradores en Zenodo. "
        "Unificamos Nazario, SpamAssassin y Enron para conformar un corpus balanceado de 37,117 correos limpios.\n"
        "Muy importante: implementamos una división estricta 70/15/15 estratificada con semilla 42 para garantizar cero fuga de datos entre entrenamiento y prueba. "
        "Diseñamos tres flujos de preprocesamiento independientes: Pipeline A para el baseline, Pipeline B para la tokenización WordPiece de DistilBERT "
        "y Pipeline C para extraer metadatos estructurales como detección de URLs engañosas y puntuación de urgencia.'"
    ))

    # =========================================================================
    # SLIDE 6: ARQUITECTURA DESACOPLADA Y TRIAJE DE RIESGO (ADR-002)
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    add_slide_title(s6, "Arquitectura desacoplada y triaje de riesgo (ADR-002)")

    # Left: Two Stacked Dark Cards
    c_env_a = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.5), Inches(4.5), Inches(2.2))
    c_env_a.fill.solid()
    c_env_a.fill.fore_color.rgb = C_CARD_DARK
    c_env_a.line.fill.background()
    atf = c_env_a.text_frame
    atf.word_wrap = True
    atf.margin_left = atf.margin_top = Inches(0.2)
    ap1 = atf.paragraphs[0]
    ap1.text = "Entorno A · Experimentación offline"
    ap1.font.size = Pt(12)
    ap1.font.bold = True
    ap1.font.color.rgb = C_WHITE
    ap1.space_after = Pt(6)
    for it in [
        "•  Entrenamiento local y en Google Colab (T4 GPU)",
        "•  Baseline TF-IDF + LinearSVC y DistilBERT fine-tuned"
    ]:
        p = atf.add_paragraph()
        p.text = it
        p.font.size = Pt(10)
        p.font.color.rgb = RGBColor(203, 213, 225)
        p.space_after = Pt(4)

    # Downward Arrow
    tb_down = s6.shapes.add_textbox(Inches(2.8), Inches(3.75), Inches(0.8), Inches(0.4))
    d_tf = tb_down.text_frame
    d_tf.margin_left = d_tf.margin_top = 0
    dp = d_tf.paragraphs[0]
    dp.alignment = PP_ALIGN.CENTER
    dp.text = "⬇"
    dp.font.size = Pt(18)
    dp.font.color.rgb = C_TEXT_MUTED

    # Bottom Dark Card
    c_env_b = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(4.2), Inches(4.5), Inches(2.2))
    c_env_b.fill.solid()
    c_env_b.fill.fore_color.rgb = C_CARD_DARK
    c_env_b.line.fill.background()
    btf = c_env_b.text_frame
    btf.word_wrap = True
    btf.margin_left = btf.margin_top = Inches(0.2)
    bp1 = btf.paragraphs[0]
    bp1.text = "Entorno B · Inferencia online (MVP)"
    bp1.font.size = Pt(12)
    bp1.font.bold = True
    bp1.font.color.rgb = C_WHITE
    bp1.space_after = Pt(6)
    for it in [
        "•  Streamlit en CPU local",
        "•  Lectura IMAP SSL en vivo (puerto 993 en koxour.com)",
        "•  Latencia por correo: 0.33 ms (SLA < 150 ms)"
    ]:
        p = btf.add_paragraph()
        p.text = it
        p.font.size = Pt(10)
        p.font.color.rgb = RGBColor(203, 213, 225)
        p.space_after = Pt(4)

    # Right: 3 Semantic Traffic Light Cards
    triages = [
        ("BAJO · P < 0.35", "Entrega normal de la factura de factoring y microcrédito.", C_GREEN, Inches(1.5)),
        ("MEDIO · 0.35 ≤ P < 0.75", "Cuarentena preventiva y confirmación telefónica al proveedor.", C_AMBER, Inches(3.2)),
        ("ALTO · P ≥ 0.75", "Bloqueo automático del mensaje y alerta inmediata a TI / SOC.", C_RED, Inches(4.9))
    ]
    for (t_title, t_desc, color, top_y) in triages:
        # Card
        t_card = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.8), top_y, Inches(6.7), Inches(1.5))
        t_card.fill.solid()
        t_card.fill.fore_color.rgb = C_CARD_BG
        t_card.line.fill.background()

        # Circle Badge
        cir_s = s6.shapes.add_shape(MSO_SHAPE.OVAL, Inches(6.1), top_y + Inches(0.35), Inches(0.8), Inches(0.8))
        cir_s.fill.solid()
        cir_s.fill.fore_color.rgb = color
        cir_s.line.fill.background()

        # Text
        tt_box = s6.shapes.add_textbox(Inches(7.2), top_y + Inches(0.25), Inches(5.1), Inches(1.0))
        tt_tf = tt_box.text_frame
        tt_tf.word_wrap = True
        tt_tf.margin_left = tt_tf.margin_top = 0
        
        tp1 = tt_tf.paragraphs[0]
        tp1.text = t_title
        tp1.font.size = Pt(14)
        tp1.font.bold = True
        tp1.font.color.rgb = color

        tp2 = tt_tf.add_paragraph()
        tp2.text = t_desc
        tp2.font.size = Pt(11)
        tp2.font.color.rgb = C_TEXT_DARK
        tp2.space_before = Pt(3)

    add_footer(s6, 6)
    set_notes(s6, (
        "GUION DE JULIO HUAMAN (05:20 - 06:30):\n"
        "'En la arquitectura resolvimos la observación del docente separando claramente la fase de experimentación offline del motor de inferencia interactivo. "
        "Además, mediante el ADR-002 formalizamos cómo la probabilidad continua se traduce en tres niveles de criticidad operativa: "
        "Verde (Bajo riesgo, entrega normal), Amarillo (Medio riesgo, cuarentena preventiva) o Rojo (Alto riesgo con bloqueo inmediato y alerta al SOC).\n"
        "Asimismo, incorporamos un Guardrail Contextual con lista blanca de 19 dominios corporativos autorizados para evitar falsos positivos en recuperaciones de contraseña y factoring. "
        "Doy pase a Flavio Oré para presentar los resultados experimentales y la demostración del prototipo.'"
    ))

    # =========================================================================
    # SLIDE 7: RESULTADOS EXPERIMENTALES: CUMPLE TODOS LOS UMBRALES
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    add_slide_title(s7, "Resultados del baseline: cumple todos los umbrales")

    # Embed Confusion Matrix and Barchart side by side
    cm_img = FIG_DIR / "confusion_matrix_svm.png"
    bar_img = FIG_DIR / "model_comparison_barchart.png"

    if cm_img.exists():
        s7.shapes.add_picture(str(cm_img), Inches(0.8), Inches(1.4), Inches(5.6), Inches(2.8))
    if bar_img.exists():
        s7.shapes.add_picture(str(bar_img), Inches(6.8), Inches(1.4), Inches(5.7), Inches(2.8))

    # Captions for images
    cap1 = s7.shapes.add_textbox(Inches(0.8), Inches(4.25), Inches(5.6), Inches(0.3))
    cap1.text_frame.margin_left = cap1.text_frame.margin_top = 0
    cp1 = cap1.text_frame.paragraphs[0]
    cp1.text = "Figura 03: Matriz de confusión – Baseline (N = 5,569)"
    cp1.font.size = Pt(8.5)
    cp1.font.color.rgb = C_TEXT_MUTED

    cap2 = s7.shapes.add_textbox(Inches(6.8), Inches(4.25), Inches(5.7), Inches(0.3))
    cap2.text_frame.margin_left = cap2.text_frame.margin_top = 0
    cp2 = cap2.text_frame.paragraphs[0]
    cp2.text = "Figura 04: Evaluación de rendimiento y latencia"
    cp2.font.size = Pt(8.5)
    cp2.font.color.rgb = C_TEXT_MUTED

    # 5 Clean Metric Stat Cards (Matching Javier's layout with official figures)
    metrics_5 = [
        ("Recall phishing", "99.15%", "Umbral ≥ 88.0% ✓"),
        ("False Positive Rate", "1.44%", "Umbral ≤ 12.0% ✓"),
        ("F1-Score macro", "98.8%", "Umbral ≥ 85.0% ✓"),
        ("ROC-AUC", "0.9992", "Umbral ≥ 0.92 ✓"),
        ("Latencia (CPU)", "0.33 ms", "Umbral ≤ 150 ms ✓")
    ]
    card_5_w = Inches(2.18)
    card_5_gap = Inches(0.2)
    card_5_y = Inches(4.65)
    card_5_h = Inches(1.4)

    for i, (m_lbl, m_val, m_umb) in enumerate(metrics_5):
        cx = Inches(0.8) + i * (card_5_w + card_5_gap)
        c_m = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, card_5_y, card_5_w, card_5_h)
        c_m.fill.solid()
        c_m.fill.fore_color.rgb = C_CARD_BG
        c_m.line.fill.background()

        mtf = c_m.text_frame
        mtf.word_wrap = True
        mtf.margin_left = mtf.margin_top = Inches(0.12)
        
        mp1 = mtf.paragraphs[0]
        mp1.text = m_lbl
        mp1.font.size = Pt(9.5)
        mp1.font.color.rgb = C_TEXT_MUTED

        mp2 = mtf.add_paragraph()
        mp2.text = m_val
        mp2.font.size = Pt(20)
        mp2.font.bold = True
        mp2.font.color.rgb = C_GREEN
        mp2.space_before = Pt(1)

        mp3 = mtf.add_paragraph()
        mp3.text = m_umb
        mp3.font.size = Pt(8.5)
        mp3.font.color.rgb = C_TEXT_MUTED
        mp3.space_before = Pt(2)

    # Bottom DistilBERT note banner
    tb_db_note = s7.shapes.add_textbox(Inches(0.8), Inches(6.2), Inches(11.7), Inches(0.5))
    db_tf = tb_db_note.text_frame
    db_tf.margin_left = db_tf.margin_top = 0
    dbp = db_tf.paragraphs[0]
    dbp.text = "DistilBERT fine-tuned: precisión 98.84% · FPR 1.14% · latencia 88.5 ms (GPU) · Calibración isotónica (cv = 5) · BiLSTM: 98.31% Acc"
    dbp.font.size = Pt(10)
    dbp.font.bold = True
    dbp.font.color.rgb = C_TEXT_DARK

    add_footer(s7, 7)
    set_notes(s7, (
        "GUION DE FLAVIO ORÉ (06:30 - 08:00):\n"
        "'Muchas gracias, Julio. En el apartado experimental hemos auditado nuestro pipeline sobre el split de prueba independiente de 5,569 correos. "
        "Siguiendo la observación 18 del profesor, calibramos las probabilidades del Support Vector Machine utilizando regresión isotónica con validación cruzada en 5 pliegues.\n"
        "El baseline alcanzó un Recall de 99.15%, superando ampliamente el 88% exigido, y un False Positive Rate de solo 1.44%, muy por debajo de la cota máxima del 12%. "
        "El F1-macro se situó en 98.83% con una latencia de apenas 0.33 milisegundos en CPU, lo que permite procesar más de 3,000 correos por segundo localmente.\n"
        "A su vez, DistilBERT alcanzó una tasa de falsos positivos de solo 1.14%, estableciendo una defensa en profundidad de primer nivel.'"
    ))

    # =========================================================================
    # SLIDE 8: DEMOSTRACIÓN DEL MVP Y RUTA AL TRABAJO FINAL (SIN PLACEHOLDERS)
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    add_slide_title(s8, "Demostración del MVP y ruta al trabajo final")

    # 3 Real Triage Result Cards (REEMPLAZA A LAS 3 CAJAS VACÍAS CON PLACEHOLDERS)
    mvp_cases = [
        ("VERDE · Bajo riesgo (P = 0.02%)", C_GREEN, "Caso 1: Factura de factoring", [
            "Constancia de liquidación y transferencia de factura F001-492 a CAVALI.",
            "• P(Phishing): 0.02% (Confianza: 99.98%)",
            "• Latencia: 0.33 ms en CPU local",
            "• Veredicto: Tránsito normal aprobado",
            "• Guardrail: Zero IoCs validado"
        ]),
        ("AMARILLO · Medio riesgo (P = 42.5%)", C_AMBER, "Caso 2: Notificación dudosa", [
            "Actualización de términos con enlace a portal-servicios-novafin.net.",
            "• P(Phishing): 42.51% (Confianza: 57.49%)",
            "• Latencia: 0.35 ms en CPU local",
            "• Veredicto: Cuarentena preventiva",
            "• Alerta URL: Typosquatting ('novafin')"
        ]),
        ("ROJO · Alto riesgo (P = 99.95%)", C_RED, "Caso 3: Spear phishing crítico", [
            "Amenaza de suspensión de cuenta en 15 min y descarga de token_patch.exe.",
            "• P(Phishing): 99.95% (Confianza: 99.95%)",
            "• Latencia: 0.33 ms en CPU local",
            "• Veredicto: Bloqueo inmediato en gateway",
            "• Extensión peligrosa detectada (.exe)"
        ])
    ]

    c_mvp_w = Inches(3.64)
    c_mvp_gap = Inches(0.39)
    top_mvp_y = Inches(1.5)
    h_mvp = Inches(3.4)

    for i, (tag_text, tag_color, case_title, bullets) in enumerate(mvp_cases):
        cx = Inches(0.8) + i * (c_mvp_w + c_mvp_gap)
        
        # Main Card
        c_box = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, top_mvp_y, c_mvp_w, h_mvp)
        c_box.fill.solid()
        c_box.fill.fore_color.rgb = C_CARD_BG
        c_box.line.color.rgb = tag_color
        c_box.line.width = Pt(1.5)

        # Header Pill on Card
        pill = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx + Inches(0.2), top_mvp_y + Inches(0.2), c_mvp_w - Inches(0.4), Inches(0.45))
        pill.fill.solid()
        pill.fill.fore_color.rgb = tag_color
        pill.line.fill.background()
        pill_tf = pill.text_frame
        pill_tf.margin_left = pill_tf.margin_top = 0
        pill_p = pill_tf.paragraphs[0]
        pill_p.alignment = PP_ALIGN.CENTER
        pill_p.text = tag_text
        pill_p.font.size = Pt(9.5)
        pill_p.font.bold = True
        pill_p.font.color.rgb = C_WHITE

        # Case Content
        ctf = c_box.text_frame
        ctf.word_wrap = True
        ctf.margin_left = Inches(0.22)
        ctf.margin_right = Inches(0.22)
        ctf.margin_top = Inches(0.75)

        p_t = ctf.paragraphs[0]
        p_t.text = case_title
        p_t.font.size = Pt(12)
        p_t.font.bold = True
        p_t.font.color.rgb = C_TEXT_DARK
        p_t.space_after = Pt(4)

        for b_text in bullets:
            p = ctf.add_paragraph()
            p.text = b_text
            p.font.size = Pt(9)
            p.font.color.rgb = C_TEXT_DARK
            p.space_after = Pt(2)

    # Bottom Section: Ruta al trabajo final (ACTUALIZADA: IMAP SSL YA ESTÁ HECHO)
    tb_rf = s8.shapes.add_textbox(Inches(0.8), Inches(5.1), Inches(6), Inches(0.35))
    tb_rf.text_frame.margin_left = tb_rf.text_frame.margin_top = 0
    rf_p = tb_rf.text_frame.paragraphs[0]
    rf_p.text = "Ruta al trabajo final"
    rf_p.font.size = Pt(14)
    rf_p.font.bold = True
    rf_p.font.color.rgb = C_RED

    steps_rf = [
        ("1", "Consolidación de pesos fine-tuned de DistilBERT y optimización para inferencia local"),
        ("2", "Análisis de interpretabilidad léxica (XAI) y evaluación cruzada con correos en español"),
        ("3", "Informe final monográfico: Capítulos III a XII con Gobernanza, Sesgos e Impacto Ético")
    ]
    step_w = Inches(3.64)
    step_gap = Inches(0.39)
    step_y = Inches(5.55)

    for i, (num_s, text_s) in enumerate(steps_rf):
        sx = Inches(0.8) + i * (step_w + step_gap)
        
        # Circle Number
        scir = s8.shapes.add_shape(MSO_SHAPE.OVAL, sx, step_y + Inches(0.05), Inches(0.4), Inches(0.4))
        scir.fill.solid()
        scir.fill.fore_color.rgb = C_CARD_DARK
        scir.line.fill.background()
        sctf = scir.text_frame
        sctf.margin_left = sctf.margin_top = 0
        scp = sctf.paragraphs[0]
        scp.alignment = PP_ALIGN.CENTER
        scp.text = num_s
        scp.font.size = Pt(11)
        scp.font.bold = True
        scp.font.color.rgb = C_WHITE

        # Step Text
        stb = s8.shapes.add_textbox(sx + Inches(0.5), step_y, step_w - Inches(0.55), Inches(0.8))
        stf = stb.text_frame
        stf.word_wrap = True
        stf.margin_left = stf.margin_top = 0
        stp = stf.paragraphs[0]
        stp.text = text_s
        stp.font.size = Pt(9.5)
        stp.font.color.rgb = C_TEXT_DARK

    add_footer(s8, 8)
    set_notes(s8, (
        "GUION DE FLAVIO ORÉ (08:45 - 10:00):\n"
        "'Para cerrar, hemos materializado la arquitectura en un prototipo funcional en Streamlit con un diseño sobrio y profesional bajo estándares corporativos. "
        "Como observamos en los tres casos de prueba corporativos, el sistema clasifica en tiempo real: el Caso 1 de factura legítima en Verde, "
        "el Caso 2 de notificación con typosquatting en Amarillo para cuarentena, y el Caso 3 de spear phishing con ejecutable en Rojo con bloqueo inmediato.\n"
        "Además, el prototipo ya cuenta con el módulo de conexión en vivo IMAP SSL por puerto 993 y el guardrail de dominios verificados. "
        "Para la entrega final consolidaremos los capítulos de gobernanza e impacto ético en la monografía. Quedamos atentos a las preguntas del profesor Ramos. Muchas gracias.'"
    ))

    prs.save(str(OUTPUT_PPTX))
    print(f"Definitive presentation created successfully at: {OUTPUT_PPTX}")


if __name__ == "__main__":
    build_definitive_deck()

