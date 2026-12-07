#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script generador de la presentación formal en PowerPoint (.pptx)
para la sustentación del Avance 2 (APF2) de Inteligencia Artificial (38350) - UTP SJL.
Proyecto: SentinelPhish - NovaFin Soluciones Financieras S.A.C.
Autores: Flavio Oré, Julio Huaman, Javier Zumaeta.
"""

import os
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = Path(r"c:\gon-sudo\nexus\coursework\2026-2-final-term\ia")
FIG_DIR = BASE_DIR / "figures"
OUTPUT_PPTX = BASE_DIR / "Exposicion_Avance_2_SentinelPhish.pptx"

# Color Palette: Swiss Executive Slate & Corporate Cibersecurity
C_DARK = RGBColor(15, 23, 42)        # #0f172a
C_SURFACE = RGBColor(248, 250, 252)  # #f8fafc
C_WHITE = RGBColor(255, 255, 255)    # #ffffff
C_BORDER = RGBColor(226, 232, 240)   # #e2e8f0
C_BLUE = RGBColor(2, 132, 199)       # #0284c7
C_TEXT_MAIN = RGBColor(15, 23, 42)   # #0f172a
C_TEXT_MUTED = RGBColor(100, 116, 139) # #64748b
C_EMERALD = RGBColor(22, 163, 74)    # #16a34a
C_AMBER = RGBColor(217, 119, 6)      # #d97706
C_ROSE = RGBColor(220, 38, 38)       # #dc2626


def create_header(slide, title_text, category_text, speaker_text, time_text):
    """Crea la cabecera ejecutiva estandarizada para todas las diapositivas de contenido."""
    # Top bar badge
    tb = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(8.5), Inches(0.4))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = category_text.upper()
    p.font.size = Pt(9.5)
    p.font.bold = True
    p.font.color.rgb = C_BLUE
    p.font.name = "Segoe UI"

    # Main title
    tb_title = slide.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(9.5), Inches(0.65))
    tf_title = tb_title.text_frame
    tf_title.word_wrap = True
    tf_title.margin_left = tf_title.margin_top = tf_title.margin_right = tf_title.margin_bottom = 0
    p_title = tf_title.paragraphs[0]
    p_title.text = title_text
    p_title.font.size = Pt(20)
    p_title.font.bold = True
    p_title.font.color.rgb = C_TEXT_MAIN
    p_title.font.name = "Segoe UI"

    # Speaker & Time Card (Right side)
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10.2), Inches(0.45), Inches(2.33), Inches(0.85))
    card.fill.solid()
    card.fill.fore_color.rgb = C_SURFACE
    card.line.color.rgb = C_BORDER
    card.line.width = Pt(1)
    
    tf_spk = card.text_frame
    tf_spk.word_wrap = True
    tf_spk.margin_left = Inches(0.12)
    tf_spk.margin_top = Inches(0.1)
    tf_spk.margin_right = Inches(0.12)
    
    p1 = tf_spk.paragraphs[0]
    p1.text = f"🎙️ {speaker_text}"
    p1.font.size = Pt(10)
    p1.font.bold = True
    p1.font.color.rgb = C_TEXT_MAIN
    p1.font.name = "Segoe UI"

    p2 = tf_spk.add_paragraph()
    p2.text = f"⏱️ {time_text}"
    p2.font.size = Pt(9)
    p2.font.bold = False
    p2.font.color.rgb = C_TEXT_MUTED
    p2.font.name = "Segoe UI"


def add_card(slide, left, top, width, height, title, items, bg_color=C_WHITE, border_color=C_BORDER):
    """Crea una tarjeta de contenido estilizada con viñetas o párrafos."""
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color
    card.line.color.rgb = border_color
    card.line.width = Pt(1)

    tf = card.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.2)
    tf.margin_right = Inches(0.2)
    tf.margin_top = Inches(0.18)
    tf.margin_bottom = Inches(0.15)

    if title:
        p0 = tf.paragraphs[0]
        p0.text = title
        p0.font.size = Pt(12)
        p0.font.bold = True
        p0.font.color.rgb = C_DARK
        p0.font.name = "Segoe UI"
        p0.space_after = Pt(6)

    for i, it in enumerate(items):
        p = tf.add_paragraph() if title or i > 0 else tf.paragraphs[0]
        p.text = it
        p.font.size = Pt(10)
        p.font.color.rgb = C_TEXT_MAIN
        p.font.name = "Segoe UI"
        p.space_after = Pt(4)
    return card


def set_slide_notes(slide, notes_text):
    """Inserta el guion oral en las notas del moderador (Presenter Notes)."""
    notes_slide = slide.notes_slide
    text_frame = notes_slide.notes_text_frame
    text_frame.text = notes_text


def build_presentation():
    prs = Presentation()
    # 16:9 Widescreen standard: 13.333 x 7.5 inches
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: PORTADA EJECUTIVA
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    
    # Background Accent Top Line
    top_line = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.15))
    top_line.fill.solid()
    top_line.fill.fore_color.rgb = C_BLUE
    top_line.line.fill.background()

    # Academic Category Badge
    b1 = s1.shapes.add_textbox(Inches(1.0), Inches(0.8), Inches(11.3), Inches(0.4))
    t1 = b1.text_frame
    p1 = t1.paragraphs[0]
    p1.text = "UNIVERSIDAD TECNOLÓGICA DEL PERÚ (UTP) · INTELIGENCIA ARTIFICIAL (38350) · CICLO 2026-2"
    p1.font.size = Pt(11)
    p1.font.bold = True
    p1.font.color.rgb = C_BLUE
    p1.font.name = "Segoe UI"

    # Main Title
    t_box = s1.shapes.add_textbox(Inches(1.0), Inches(1.3), Inches(11.3), Inches(1.8))
    t_tf = t_box.text_frame
    t_tf.word_wrap = True
    tp1 = t_tf.paragraphs[0]
    tp1.text = "Sistema Inteligente de Detección de Phishing mediante NLP y Aprendizaje Profundo"
    tp1.font.size = Pt(28)
    tp1.font.bold = True
    tp1.font.color.rgb = C_DARK
    tp1.font.name = "Segoe UI"

    tp2 = t_tf.add_paragraph()
    tp2.text = "Avance 2 (APF2) — Caso de Estudio: NovaFin Soluciones Financieras S.A.C."
    tp2.font.size = Pt(16)
    tp2.font.bold = False
    tp2.font.color.rgb = C_TEXT_MUTED
    tp2.font.name = "Segoe UI"
    tp2.space_before = Pt(8)

    # 3 Team Cards
    team_data = [
        ("Flavio Gonzalo Oré Chávez", "U22235570", "Líder Técnico & Arquitectura IA", "Modelos NLP, DistilBERT Fine-Tuning y Guardrails"),
        ("Julio Cesar Huaman Franco", "U17214595", "Ingeniería de Datos & Evaluación", "Curaduría Zenodo, Preprocesamiento y Métricas"),
        ("Javier Enrique Zumaeta Cabello", "U24238256", "Integración MVP & Gobernanza", "Aplicación Streamlit, Triaje ADR-002 y Protocolo IMAP")
    ]
    card_w = Inches(3.55)
    card_gap = Inches(0.33)
    start_left = Inches(1.0)
    card_top = Inches(3.6)

    for idx, (name, code, role, desc) in enumerate(team_data):
        c_left = start_left + idx * (card_w + card_gap)
        card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, c_left, card_top, card_w, Inches(2.3))
        card.fill.solid()
        card.fill.fore_color.rgb = C_SURFACE
        card.line.color.rgb = C_BORDER
        card.line.width = Pt(1)

        ctf = card.text_frame
        ctf.word_wrap = True
        ctf.margin_left = ctf.margin_right = Inches(0.2)
        ctf.margin_top = Inches(0.18)

        cp1 = ctf.paragraphs[0]
        cp1.text = name
        cp1.font.size = Pt(12)
        cp1.font.bold = True
        cp1.font.color.rgb = C_DARK

        cp2 = ctf.add_paragraph()
        cp2.text = f"Código: {code}"
        cp2.font.size = Pt(9.5)
        cp2.font.color.rgb = C_BLUE
        cp2.font.bold = True

        cp3 = ctf.add_paragraph()
        cp3.text = role
        cp3.font.size = Pt(10)
        cp3.font.bold = True
        cp3.font.color.rgb = C_TEXT_MAIN
        cp3.space_before = Pt(6)

        cp4 = ctf.add_paragraph()
        cp4.text = desc
        cp4.font.size = Pt(9)
        cp4.font.color.rgb = C_TEXT_MUTED
        cp4.space_before = Pt(4)

    # Footer Metadata
    ft_box = s1.shapes.add_textbox(Inches(1.0), Inches(6.3), Inches(11.3), Inches(0.5))
    ft_tf = ft_box.text_frame
    ftp = ft_tf.paragraphs[0]
    ftp.text = "Docente Titular: Prof. Jimmy Johan Ramos Ruelas  |  Sede: San Juan de Lurigancho (SJL)  |  Duración de Exposición: 10 Minutos"
    ftp.font.size = Pt(10)
    ftp.font.color.rgb = C_TEXT_MUTED

    set_slide_notes(s1, (
        "GUION DE JAVIER ZUMAETA (00:00 - 00:45):\n"
        "'Buenos días, profesor Ramos y compañeros. El día de hoy presentamos el Avance 2 de nuestro Trabajo Final: "
        "el Sistema Inteligente de Detección y Triaje de Phishing mediante NLP y Aprendizaje Profundo aplicado a "
        "NovaFin Soluciones Financieras S.A.C. Nuestro equipo está conformado por Julio Huaman en ingeniería de datos "
        "y evaluación, Flavio Oré en liderazgo técnico y arquitectura de modelos, y quien les habla, Javier Zumaeta, "
        "en integración del prototipo MVP y gobernanza. Damos inicio con el contexto de la organización.'"
    ))

    # =========================================================================
    # SLIDE 2: CONTEXTO NOVA FIN & PROBLEMÁTICA
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    create_header(s2, "Contexto Empresarial y Problemática en NovaFin Soluciones Financieras", "Capítulo I · Caso de Estudio", "Javier Zumaeta", "00:45 - 01:50")

    add_card(s2, Inches(0.8), Inches(1.5), Inches(5.6), Inches(5.2), "NovaFin Soluciones Financieras S.A.C.", [
        "🏢 Perfil de la Organización:\nFintech peruana especializada en microcréditos productivos y factoring digital (anticipo de facturas comerciales) para MYPEs.",
        "👥 Estructura Operativa:\n45 colaboradores en sede Lima / San Juan de Lurigancho con alta dependencia operativa del canal de correo electrónico.",
        "💼 Transacciones Críticas Diarias:\nRecepción y validación de pagarés negociables, cesión electrónica de facturas y vinculación directa con la plataforma CAVALI y SUNAT.",
        "⚠️ Vulnerabilidad Medida (Línea Base):\nEn auditorías de seguridad y simulacros de phishing controlados en 2026, el personal presentó una tasa de interacción del 18.5% con correos maliciosos."
    ], bg_color=C_SURFACE)

    add_card(s2, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.2), "El Dilema Asimétrico de Ciberseguridad", [
        "🔴 El Costo del Falso Negativo (Dejar pasar Phishing):\nSi un atacante suplanta a CAVALI, SUNAT o un banco mediante spear phishing dirigido, puede desviar desembolsos de factoring o comprometer credenciales bancarias de la fintech.",
        "🟡 El Costo del Falso Positivo (Bloquear Correo Legítimo):\nSi el filtro de seguridad bloquea por error una factura comercial legítima, detiene la cadena de pagos y liquidez de las microempresas, generando fricción comercial severa.",
        "🎯 Necesidad de la Solución:\nNovaFin requiere superar las reglas estáticas convencionales mediante un sistema con clasificación de riesgo en 3 niveles de severidad (Bajo, Medio, Alto) con alta selectividad y explicabilidad contextual."
    ], bg_color=C_WHITE)

    set_slide_notes(s2, (
        "GUION DE JAVIER ZUMAETA (00:45 - 01:50):\n"
        "'NovaFin es una fintech peruana que procesa operaciones diarias de microcrédito y factoring digital para pequeñas y microempresas, "
        "gestionando facturas negociables vinculadas a la plataforma CAVALI. Sus 45 colaboradores reciben continuamente órdenes de pago, "
        "comprobantes y cesiones de facturas. Sin embargo, simulacros internos revelaron que un 18.5% de los analistas interactuó con enlaces no verificados.\n"
        "Si un atacante suplanta un banco o a CAVALI mediante spear phishing, puede desviar liquidaciones de crédito. Pero si el filtro bloquea correos legítimos por error, "
        "paraliza la cadena de pagos de las pymes. Por ello, la organización requiere un sistema inteligente con clasificación multiclase de riesgo y alta selectividad.'"
    ))

    # =========================================================================
    # SLIDE 3: PREGUNTA, OBJETIVOS Y CRITERIOS EX-ANTE
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    create_header(s3, "Formulación Científica, Objetivos y Criterios Cuantitativos Ex-Ante", "Capítulo I · Rigor Metodológico", "Javier Zumaeta", "01:50 - 03:00")

    add_card(s3, Inches(0.8), Inches(1.5), Inches(11.7), Inches(1.3), "Pregunta General de Investigación (Sección 1.2.3)", [
        "¿En qué medida el desarrollo y evaluación de un prototipo inteligente basado en Procesamiento del Lenguaje Natural (NLP) y modelos de aprendizaje profundo permite optimizar la detección y clasificación de correos electrónicos de phishing en tres niveles de criticidad (Bajo, Medio y Alto riesgo) dentro de un entorno controlado en NovaFin Soluciones Financieras S.A.C.?"
    ], bg_color=C_SURFACE)

    add_card(s3, Inches(0.8), Inches(3.0), Inches(5.6), Inches(3.7), "Objetivo General Delimitado (Sección 1.4.1.1)", [
        "Desarrollar y evaluar un prototipo funcional basado en NLP y arquitecturas de aprendizaje profundo para la detección y clasificación de correos electrónicos fraudulentos en tres niveles de criticidad operativa (Bajo, Medio y Alto riesgo), validado en un entorno de pruebas controlado para la gestión de seguridad de la información en NovaFin Soluciones Financieras S.A.C.",
        "📌 Subsanación a Obs. Docente:\nSe delimitó estrictamente a entorno controlado y prototipo funcional MVP de software, evitando compromisos operacionales de producción perimetral."
    ])

    # Table of Acceptance Criteria
    tbl_shape = s3.shapes.add_table(6, 3, Inches(6.8), Inches(3.0), Inches(5.7), Inches(3.7))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(2.4)
    tbl.columns[1].width = Inches(1.5)
    tbl.columns[2].width = Inches(1.8)

    c_headers = [("Métrica de Evaluación", "Umbral Ex-Ante", "Justificación NovaFin"),
                 ("Recall (Phishing)", "≥ 88.0%", "Minimizar intrusiones críticas"),
                 ("False Positive Rate (FPR)", "≤ 12.0%", "Proteger facturas legítimas"),
                 ("F1-Score Macro", "≥ 85.0%", "Balance global de clases"),
                 ("ROC-AUC Probabilístico", "≥ 0.9200", "Poder discriminativo fino"),
                 ("Latencia CPU Gateway", "< 150 ms", "Fluidez en cliente de correo")]

    for row_idx, row_data in enumerate(c_headers):
        for col_idx, cell_value in enumerate(row_data):
            cell = tbl.cell(row_idx, col_idx)
            cell.text = cell_value
            cp = cell.text_frame.paragraphs[0]
            cp.font.size = Pt(9.5)
            cp.font.name = "Segoe UI"
            if row_idx == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = C_DARK
                cp.font.bold = True
                cp.font.color.rgb = C_WHITE
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = C_SURFACE if row_idx % 2 == 1 else C_WHITE
                cp.font.color.rgb = C_TEXT_MAIN

    set_slide_notes(s3, (
        "GUION DE JAVIER ZUMAETA (01:50 - 03:00):\n"
        "'Nuestra pregunta central evalúa en qué medida un modelo híbrido de NLP y Deep Learning optimiza la detección en tres niveles de riesgo. "
        "Como levantamiento directo a las observaciones del profesor Ramos, nuestro Objetivo General se acotó formalmente a desarrollar y evaluar "
        "un prototipo funcional en entorno de pruebas controlado.\n"
        "Además, definimos ex-ante nuestros Criterios de Aceptación Cuantitativos: exigimos un Recall mínimo de 88% para no dejar escapar amenazas, "
        "y un False Positive Rate máximo de 12% para asegurar la continuidad operativa de factoring en NovaFin. Doy pase a mi compañero Julio Huaman "
        "para detallar el Estado del Arte y la curaduría de datos.'"
    ))

    # =========================================================================
    # SLIDE 4: ESTADO DEL ARTE Y SELECCIÓN DE ARQUITECTURAS
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    create_header(s4, "Estado del Arte: Evolución Metodológica hacia Transformers", "Capítulo II · Revisión de Literatura", "Julio Huaman", "03:00 - 04:10")

    add_card(s4, Inches(0.8), Inches(1.5), Inches(5.6), Inches(5.2), "Evolución de Técnicas en Detección de Phishing", [
        "1. Filtros Perimetrales Basados en Firmas (Reglas Estáticas):\nEficaces para spam masivo genérico; completamente inútiles ante spear phishing con lenguaje persuasivo y ofuscación.",
        "2. Machine Learning Clásico (TF-IDF + SVM):\nModelos lineales en espacios dispersos de alta dimensionalidad. Gran velocidad (sub-milisegundo), pero carecen de entendimiento contextual profundo.",
        "3. Redes Neuronales Recurrentes (LSTM / BiLSTM):\nProcesamiento secuencial bidireccional. Capturan contexto temporal pero sufren de cuellos de botella en textos largos.",
        "4. Modelos Basados en Transformers (BERT / DistilBERT):\nMecanismo de auto-atención (Self-Attention) bidireccional. Comprensión semántica del contexto completo del mensaje."
    ], bg_color=C_SURFACE)

    add_card(s4, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.2), "Doble Estrategia Arquitectónica de NovaFin", [
        "📌 Estrategia Híbrida de Defensa en Profundidad:",
        "A. Baseline Clásico Calibrado (TF-IDF + LinearSVC):\n• Inferencia ultrarrápida (0.33 ms en CPU local).\n• Diseñado como filtro de primera línea para descartar más del 98% del tráfico masivo sin costo computacional.",
        "B. Modelo Avanzado DistilBERT Fine-Tuned (66M params):\n• Aplica Destilación de Conocimiento (Knowledge Distillation) preservando el 97% de la capacidad de BERT con 40% menor peso.\n• Latencia de 88.5 ms en GPU / CPU apta para el SLA (<150 ms).\n• Especialista de segunda línea para detectar ataques dirigidos con alta sutileza léxica y mínimo FPR (1.14%)."
    ], bg_color=C_WHITE)

    set_slide_notes(s4, (
        "GUION DE JULIO HUAMAN (03:00 - 04:10):\n"
        "'Muchas gracias, Javier. En la revisión sistemática del Estado del Arte analizamos la transición tecnológica desde filtros estáticos "
        "hacia modelos de lenguaje contextuales. Los clasificadores lineales como SVM son extraordinariamente veloces pero tienen limitaciones ante ataques semánticos sutiles. "
        "Por su parte, BERT completo ofrece gran comprensión pero tiene 110 millones de parámetros y latencias altas en CPU.\n"
        "Por ello, seleccionamos una doble estrategia de defensa en profundidad: un Baseline calibrado con TF-IDF y LinearSVC para filtrado masivo en primera línea a 0.33 milisegundos, "
        "y un modelo avanzado con DistilBERT fine-tuning, el cual retiene el 97% del entendimiento contextual de BERT con 40% menos parámetros, logrando la tasa más baja de falsos positivos.'"
    ))

    # =========================================================================
    # SLIDE 5: CORPUS ZENODO Y PARTICIÓN ESTRATIFICADA
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    create_header(s5, "Curaduría del Corpus Benchmark (Zenodo) y Blindaje Anti-Leakage", "Capítulo IV · Ingeniería de Datos", "Julio Huaman", "04:10 - 05:20")

    add_card(s5, Inches(0.8), Inches(1.5), Inches(5.6), Inches(2.6), "Corpus Benchmark Zenodo (Champa et al., 2024)", [
        "📚 Identificador Digital (DOI): 10.5281/zenodo.8339691 (IEEE ICMI 2024)",
        "📦 Sub-datasets Integrados:\n• Nazario.csv (7.8 MB): 7,846 correos de phishing bancario real.\n• SpamAssassin.csv (14.9 MB): 6,047 correos spam y ham comercial.\n• Enron.csv (44.8 MB): 33,716 correos corporativos legítimos.",
        "✨ Curaduría y Depuración: 37,117 correos limpios y únicos tras eliminar duplicados y nulos. Balance: 46.5% phishing (17,243) y 53.5% legítimos (19,874)."
    ], bg_color=C_SURFACE)

    add_card(s5, Inches(0.8), Inches(4.25), Inches(5.6), Inches(2.45), "Garantía de Cero Fuga de Datos (Obs. #9)", [
        "🔒 Partición Estratificada 70 / 15 / 15 con semilla fija (random_state=42):\n• Entrenamiento (70%): 25,981 correos.\n• Validación (15%): 5,567 correos.\n• Prueba Ciega Independiente (15%): 5,569 correos.",
        "🛡️ Cero Data Leakage: El vectorizador TF-IDF y los tokenizadores se ajustaron (fit) exclusivamente con el 70% de entrenamiento. El test ciego solo fue evaluado al final con transform."
    ], bg_color=C_WHITE)

    # Embed class distribution figure on right
    class_fig = FIG_DIR / "class_distribution.png"
    if class_fig.exists():
        s5.shapes.add_picture(str(class_fig), Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.2))
    else:
        add_card(s5, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.2), "Distribución del Corpus", ["Gráfico de distribución balanceada de clases: 53.5% Legítimos vs 46.5% Phishing."])

    set_slide_notes(s5, (
        "GUION DE JULIO HUAMAN (04:10 - 05:20):\n"
        "'Para subsanar la observación del profesor sobre el origen de los datos, adoptamos formalmente el corpus de referencia internacional "
        "de Champa y colaboradores en Zenodo. Unificamos Nazario, SpamAssassin y Enron para conformar un corpus consolidado y balanceado de 37,117 correos limpios.\n"
        "Crucial para el rigor experimental: implementamos una división estratificada 70/15/15 con semilla fija 42 para garantizar cero fuga de datos entre entrenamiento y prueba. "
        "El vectorizador TF-IDF fue ajustado única y exclusivamente sobre el 70% de entrenamiento, manteniendo el conjunto de prueba de 5,569 correos herméticamente aislado para la evaluación final.'"
    ))

    # =========================================================================
    # SLIDE 6: ARQUITECTURA DESACOPLADA Y TRIAJE ADR-002
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    create_header(s6, "Arquitectura del Sistema y Triaje Operativo en 3 Niveles (ADR-002)", "Capítulo V · Diseño de la Solución", "Julio Huaman", "05:20 - 06:30")

    add_card(s6, Inches(0.8), Inches(1.5), Inches(5.6), Inches(5.2), "Triaje Probabilístico en 3 Niveles (ADR-002)", [
        "🎯 Desacoplamiento de la Predicción Estadística y la Política Operativa:\nEl clasificador emite una probabilidad continua calibrada P(phishing). La capa de decisión operativa asigna la criticidad:",
        "🟢 RIESGO BAJO (P < 0.35):\nTránsito operativo normal. El correo se entrega a la bandeja del colaborador sin restricciones (facturación y créditos habituales).",
        "🟡 RIESGO MEDIO (0.35 ≤ P < 0.75):\nZona de incertidumbre. Se retiene en cuarentena preventiva y requiere confirmación telefónica con el proveedor antes de procesar.",
        "🔴 RIESGO ALTO (P ≥ 0.75):\nAmenaza crítica confirmada. Bloqueo inmediato en el gateway de correo y generación automática de alerta al equipo TI / SOC."
    ], bg_color=C_SURFACE)

    add_card(s6, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.2), "Módulos de Soporte e Inferencia en Tiempo Real", [
        "🌐 Bandeja en Vivo (IMAP SSL - Puerto 993):\nConexión cifrada TLS con servidores corporativos reales (koxour.com / ventas@koxour.com). Decodificación RFC 822 y aislamiento estricto de secretos en memoria (AppSec Zero-Secret Isolation).",
        "🔍 Inspector Inteligente de URLs & Allowlist:\nDetecta IPs directas, TLDs de alto riesgo (.xyz, .top, .buzz), ejecutables (.exe, .scr) y técnicas de typosquatting ('novafin'). Valida una lista blanca de 19 dominios institucionales autorizados (cavali.com.pe, sunat.gob.pe, novafin.com.pe).",
        "🛡️ Guardrail Contextual Anti-Sesgo:\nSi entra un correo en español sin indicadores de amenaza (Zero IoCs), modula el sesgo de intercepto a P ≤ 0.05 (Riesgo Bajo) para proteger las operaciones legítimas de factoring."
    ], bg_color=C_WHITE)

    set_slide_notes(s6, (
        "GUION DE JULIO HUAMAN (05:20 - 06:30):\n"
        "'En el diseño arquitectónico resolvimos la observación del docente separando la experimentación offline del motor interactivo de inferencia. "
        "Mediante la decisión de diseño ADR-002 resolvimos cómo un clasificador binario se traduce en tres niveles de criticidad operativa: "
        "el modelo calcula la probabilidad continua calibrada, y la capa de gobernanza la segmenta en Bajo (entrega normal), Medio (cuarentena preventiva) y Alto (bloqueo automático).\n"
        "Asimismo, incorporamos una lista blanca de 19 dominios institucionales autorizados y un Guardrail Contextual que elimina falsos positivos en trámites legítimos de factoring. "
        "Doy pase a Flavio Oré para presentar los resultados experimentales auditados y la demostración del prototipo.'"
    ))

    # =========================================================================
    # SLIDE 7: RESULTADOS EXPERIMENTALES AUDITADOS (TABLA COMPARATIVA)
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    create_header(s7, "Resultados Experimentales y Comparación de Modelos (Test Ciego N = 5,569)", "Capítulo VII · Resultados y Evaluación", "Flavio Oré", "06:30 - 08:00")

    # Table of Model Comparison
    tbl_res_shape = s7.shapes.add_table(8, 5, Inches(0.8), Inches(1.5), Inches(6.8), Inches(5.2))
    t_res = tbl_res_shape.table
    t_res.columns[0].width = Inches(2.2)
    t_res.columns[1].width = Inches(1.15)
    t_res.columns[2].width = Inches(1.15)
    t_res.columns[3].width = Inches(1.15)
    t_res.columns[4].width = Inches(1.15)

    headers_eval = [
        ("Métrica Auditada", "Baseline (SVM)", "PyTorch BiLSTM", "DistilBERT Fine", "Criterio Ex-Ante"),
        ("Accuracy Global", "98.83%", "98.31%", "98.62%", "≥ 90.0%"),
        ("Precision (Phishing)", "98.54%", "98.32%", "98.84%", "Alta pureza"),
        ("Recall (Phishing)", "99.15%", "98.26%", "98.38%", "≥ 88.0%"),
        ("F1-Score Macro", "98.83%", "98.30%", "98.61%", "≥ 85.0%"),
        ("False Positive Rate", "1.44%", "1.63%", "1.14%", "≤ 12.0%"),
        ("ROC-AUC Probabilístico", "0.9992", "0.9983", "0.9989", "≥ 0.9200"),
        ("Latencia de Inferencia", "0.33 ms (CPU)", "0.28 ms (CPU)", "88.50 ms (GPU)", "< 150 ms")
    ]

    for r_idx, r_vals in enumerate(headers_eval):
        for c_idx, val in enumerate(r_vals):
            c = t_res.cell(r_idx, c_idx)
            c.text = val
            cp = c.text_frame.paragraphs[0]
            cp.font.size = Pt(9)
            cp.font.name = "Segoe UI"
            if r_idx == 0:
                c.fill.solid()
                c.fill.fore_color.rgb = C_DARK
                cp.font.bold = True
                cp.font.color.rgb = C_WHITE
            else:
                c.fill.solid()
                c.fill.fore_color.rgb = C_SURFACE if r_idx % 2 == 1 else C_WHITE
                cp.font.color.rgb = C_TEXT_MAIN
                if c_idx in [1, 3]:
                    cp.font.bold = True

    # Embed Confusion Matrix on right
    cm_fig = FIG_DIR / "confusion_matrix_svm.png"
    if cm_fig.exists():
        s7.shapes.add_picture(str(cm_fig), Inches(7.8), Inches(1.5), Inches(4.7), Inches(5.2))

    set_slide_notes(s7, (
        "GUION DE FLAVIO ORÉ (06:30 - 08:00):\n"
        "'Muchas gracias, Julio. En el apartado experimental evaluamos de forma reproducible nuestro pipeline en el split de prueba ciego de 5,569 correos. "
        "En respuesta directa a la observación 18 del profesor Ramos, calibramos las distancias del LinearSVC mediante regresión isotónica en 5 pliegues.\n"
        "Como se aprecia en la tabla comparativa, el Baseline alcanzó un extraordinario Recall de 99.15%, dejando pasar solo 22 amenazas de 2,586 evaluadas, "
        "y un False Positive Rate de solo 1.44%, superando ampliamente las cotas exigidas ex-ante. Su latencia de 0.33 milisegundos en CPU permite procesar "
        "más de 3,000 correos por segundo localmente.\n"
        "A su vez, DistilBERT Fine-Tuned alcanzó una precisión de 98.84% y la menor tasa de falsos positivos del estudio (1.14%). "
        "Ambos modelos forman una arquitectura complementaria de defensa en profundidad.'"
    ))

    # =========================================================================
    # SLIDE 8: EVIDENCIA EXPERIMENTAL (CURVAS ROC Y BARCHART)
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    create_header(s8, "Evidencia Experimental: Curvas ROC y Benchmark de Modelos", "Capítulo VII · Evidencia Gráfica 300 DPI", "Flavio Oré", "08:00 - 08:45")

    roc_fig = FIG_DIR / "roc_curves.png"
    bar_fig = FIG_DIR / "model_comparison_barchart.png"

    if roc_fig.exists():
        s8.shapes.add_picture(str(roc_fig), Inches(0.8), Inches(1.5), Inches(5.6), Inches(4.5))
    if bar_fig.exists():
        s8.shapes.add_picture(str(bar_fig), Inches(6.8), Inches(1.5), Inches(5.7), Inches(4.5))

    add_card(s8, Inches(0.8), Inches(6.1), Inches(11.7), Inches(0.9), "", [
        "📊 Conclusiones del Benchmark Empírico: Curvas ROC con AUC > 0.998 demuestran una separación probabilística casi perfecta entre clases. "
        "El gráfico comparativo valida que mientras el Baseline optimiza velocidad pura (0.33 ms CPU), DistilBERT minimiza falsos positivos en lenguaje complejo."
    ], bg_color=C_SURFACE)

    set_slide_notes(s8, (
        "GUION DE FLAVIO ORÉ (08:00 - 08:45):\n"
        "'En esta lámina proyectamos la evidencia experimental directa generada por nuestros scripts de evaluación a 300 DPI. "
        "A la izquierda, la curva ROC ilustra cómo tanto el LinearSVC calibrado como DistilBERT alcanzan un área bajo la curva superior a 0.998, "
        "garantizando una frontera de discriminación limpia entre tráfico benigno y fraudulento.\n"
        "A la derecha, el gráfico comparativo evidencia el balance de la solución: el Baseline lidera en exhaustividad y velocidad extrema en CPU común, "
        "mientras que DistilBERT ofrece la mayor especificidad reduciendo los falsos positivos en correos con ingeniería social compleja.'"
    ))

    # =========================================================================
    # SLIDE 9: DEMOSTRACIÓN MVP STREAMLIT Y CONCLUSIONES
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    create_header(s9, "Demostración del MVP en Streamlit y Ruta al Trabajo Final", "Capítulo VIII · Aplicación Funcional Local", "Flavio Oré", "08:45 - 10:00")

    add_card(s9, Inches(0.8), Inches(1.5), Inches(5.6), Inches(5.2), "Demostración Operativa en Vivo (app/main.py)", [
        "🖥️ Casos Corporativos Predefinidos NovaFin:\n• Caso 1 (Factura legítima de factoring CAVALI): Triaje Verde (Riesgo Bajo, P = 0.02%).\n• Caso 2 (Notificación con typosquatting en enlace): Triaje Amarillo (Riesgo Medio, P = 42.51%, Cuarentena preventiva).\n• Caso 3 (Spear phishing bancario con .exe y urgencia): Triaje Rojo (Riesgo Alto, P = 99.95%, Bloqueo inmediato).",
        "📬 Módulo IMAP SSL en Vivo (koxour.com / ventas@koxour.com):\nInferencia en tiempo real sobre mensajes de entrada reales con protocolo TLS seguro y aislamiento de credenciales en memoria.",
        "🛡️ Guardrail Contextual de Contraseñas:\nDiferencia automáticamente cosechas de credenciales (enlaces a servidores no autorizados) frente a restablecimientos institucionales legítimos (dominio oficial novafin.com.pe)."
    ], bg_color=C_SURFACE)

    add_card(s9, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.2), "Conclusiones y Ruta Hacia el Trabajo Final", [
        "✅ Cumplimiento Total de Criterios Ex-Ante:\nSe superaron holgadamente las metas fijadas (Recall 99.15% vs ≥88%, FPR 1.44% vs ≤12%, Latencia 0.33 ms vs <150 ms).",
        "🛡️ Arquitectura de Defensa en Profundidad:\nIntegración viable para NovaFin: filtrado masivo en primera línea sobre CPU local asistido por análisis contextual.",
        "📋 Hoja de Ruta al Trabajo Final (TF):\n1. Desglose formal de la monografía completa en los 12 capítulos independientes según la rúbrica oficial.\n2. Integración de la matriz comparativa de literatura (Tabla 2.1) y capítulos de Ética y Gobernanza.\n3. Empaquetamiento final y entrega del repositorio auditado.",
        "🙏 ¡Muchas gracias! Quedamos atentos a las preguntas del profesor Ramos."
    ], bg_color=C_WHITE)

    set_slide_notes(s9, (
        "GUION DE FLAVIO ORÉ (08:45 - 10:00):\n"
        "'Para concluir, materializamos la solución en un prototipo funcional en Streamlit diseñado con sobriedad y estándares corporativos. "
        "Como observamos en la demostración activa, el sistema ofrece dos modalidades: un simulador manual para auditar correos y una bandeja en vivo "
        "que lee de forma cifrada mediante IMAP SSL servidores corporativos en tiempo real.\n"
        "En menos de un milisegundo el pipeline calcula la inferencia y despliega el semáforo de riesgo con su telemetría explicativa. Demostramos además "
        "cómo el guardrail contextual reconoce enlaces legítimos de NovaFin para no entorpecer los cambios de clave o factoring de las pymes.\n"
        "Para la entrega final consolidaremos los capítulos de gobernanza y conclusiones cuantitativas en la monografía. Quedamos a disposición de las preguntas individuales del profesor Ramos. Muchas gracias.'"
    ))

    prs.save(str(OUTPUT_PPTX))
    print(f"Presentation saved successfully to: {OUTPUT_PPTX}")


if __name__ == "__main__":
    build_presentation()

