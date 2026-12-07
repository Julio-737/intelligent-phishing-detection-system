#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Suite Pytest: Verificación geométrica, visual y SSOT de Presentacion_SentinelPhish_UTP.pptx.
Valida:
  1. Existencia, 15 láminas, dimensiones 13.333" x 7.5" y notas en las 15 láminas.
  2. Todos los shapes dentro de los límites físicos de la lámina.
  3. Presencia de los 12 activos gráficos embebidos y aspect ratio exacto (rel_diff < 0.025).
  4. Cero superposiciones no intencionales entre shapes hermanos.
  5. Consistencia SSOT del texto extraído y ausencia total de cifras obsoletas.
  6. Comportamiento fail-fast de load_ssot_bundle y validate_image_assets.
"""

from __future__ import annotations

import hashlib
import io
import sys
from pathlib import Path
from typing import Any, List, Tuple

import pytest
from PIL import Image
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.build_presentation import (  # noqa: E402
    REQUIRED_IMAGES,
    TOTAL_SLIDES,
    load_ssot_bundle,
    validate_image_assets,
)

EMU_PER_INCH = 914400.0
PPTX_PATH = ROOT_DIR / "Presentacion_SentinelPhish_UTP.pptx"


def _load_presentation() -> Presentation:
    """Carga la presentación generada desde la raíz del proyecto."""
    assert PPTX_PATH.is_file(), f"No existe el entregable PPTX: {PPTX_PATH}"
    return Presentation(str(PPTX_PATH))


def _extract_all_slide_text(prs: Presentation) -> str:
    """Extrae todo el texto de cuadros, formas y tablas en todas las láminas."""
    chunks: List[str] = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                chunks.append(shape.text_frame.text)
            if shape.has_table:
                for row in shape.table.rows:
                    for cell in row.cells:
                        chunks.append(cell.text)
    return "\n".join(chunks)


def _shape_bounds_in(shape: Any) -> Tuple[float, float, float, float]:
    """Convierte las coordenadas (left, top, right, bottom) de un shape a pulgadas."""
    left = shape.left / EMU_PER_INCH
    top = shape.top / EMU_PER_INCH
    right = (shape.left + shape.width) / EMU_PER_INCH
    bottom = (shape.top + shape.height) / EMU_PER_INCH
    return left, top, right, bottom


def test_presentation_exists_slide_count_dimensions_and_notes() -> None:
    """Verifica existencia, 15 láminas 16:9 (13.333" x 7.5") y notas en todas."""
    prs = _load_presentation()
    assert len(prs.slides) == TOTAL_SLIDES == 15

    width_in = prs.slide_width / EMU_PER_INCH
    height_in = prs.slide_height / EMU_PER_INCH
    assert width_in == pytest.approx(13.333, abs=0.01)
    assert height_in == pytest.approx(7.500, abs=0.01)

    for idx, slide in enumerate(prs.slides, start=1):
        notes_text = slide.notes_slide.notes_text_frame.text.strip()
        assert len(notes_text) >= 40, f"Notas vacías o insuficientes en lámina {idx}"


def test_all_shapes_within_slide_bounds() -> None:
    """Verifica límites físicos de shapes, píldora de cabecera >= 2.70" y captions >= 0.33"."""
    prs = _load_presentation()
    max_w_in = prs.slide_width / EMU_PER_INCH
    max_h_in = prs.slide_height / EMU_PER_INCH

    for slide_idx, slide in enumerate(prs.slides, start=1):
        pill_checked = False
        for shape in slide.shapes:
            left, top, right, bottom = _shape_bounds_in(shape)
            assert left >= -0.001, f"Lámina {slide_idx} shape '{shape.name}' left={left:.3f} < 0"
            assert top >= -0.001, f"Lámina {slide_idx} shape '{shape.name}' top={top:.3f} < 0"
            assert right <= max_w_in + 0.002, (
                f"Lámina {slide_idx} shape '{shape.name}' right={right:.3f} > {max_w_in:.3f}"
            )
            assert bottom <= max_h_in + 0.002, (
                f"Lámina {slide_idx} shape '{shape.name}' bottom={bottom:.3f} > {max_h_in:.3f}"
            )
            if slide_idx >= 2 and shape.has_text_frame and shape.text_frame.text.startswith("CAPÍTULO"):
                assert (shape.width / EMU_PER_INCH) >= 2.69, (
                    f"Píldora estrecha en lámina {slide_idx}: {shape.width / EMU_PER_INCH:.2f}\""
                )
                pill_checked = True
            if shape.has_text_frame and shape.text_frame.text.startswith(("Figura ", "Fig. ", "Caso ", "Bandeja en Vivo")):
                assert (shape.height / EMU_PER_INCH) >= 0.32, (
                    f"Caption insuficiente en lámina {slide_idx}: {shape.height / EMU_PER_INCH:.2f}\""
                )
        if slide_idx >= 2:
            assert pill_checked, f"Falta píldora de capítulo en lámina {slide_idx}"


def test_embedded_images_count_and_aspect_ratio() -> None:
    """Valida los 12 activos embebidos únicos y relación de aspecto < 2.5% error."""
    prs = _load_presentation()
    expected_hashes = {
        hashlib.sha1((ROOT_DIR / rel_path).read_bytes()).hexdigest()
        for rel_path in REQUIRED_IMAGES.values()
    }
    assert len(expected_hashes) == 12

    embedded_hashes = set()
    picture_count = 0
    for slide_idx, slide in enumerate(prs.slides, start=1):
        for shape in slide.shapes:
            if shape.shape_type != MSO_SHAPE_TYPE.PICTURE:
                continue
            picture_count += 1
            blob = shape.image.blob
            embedded_hashes.add(hashlib.sha1(blob).hexdigest())
            with Image.open(io.BytesIO(blob)) as img:
                px_w, px_h = img.size
            native_ratio = px_w / px_h
            disp_ratio = shape.width / shape.height
            rel_diff = abs(disp_ratio - native_ratio) / native_ratio
            assert rel_diff < 0.025, (
                f"Distorsión de aspect ratio en lámina {slide_idx} ({shape.name}): "
                f"rel_diff={rel_diff:.4f}"
            )

    assert picture_count == 12
    assert embedded_hashes == expected_hashes


def test_no_unintentional_sibling_shape_overlaps() -> None:
    """Verifica cero solapamientos geométricos (> 0.01") entre shapes hermanos."""
    prs = _load_presentation()
    tolerance = 0.01

    for slide_idx, slide in enumerate(prs.slides, start=1):
        shapes = list(slide.shapes)
        for i in range(len(shapes)):
            a_l, a_t, a_r, a_b = _shape_bounds_in(shapes[i])
            for j in range(i + 1, len(shapes)):
                b_l, b_t, b_r, b_b = _shape_bounds_in(shapes[j])
                inter_w = min(a_r, b_r) - max(a_l, b_l)
                inter_h = min(a_b, b_b) - max(a_t, b_t)
                has_overlap = inter_w > tolerance and inter_h > tolerance
                assert not has_overlap, (
                    f"Solapamiento en lámina {slide_idx} entre '{shapes[i].name}' "
                    f"({a_l:.2f},{a_t:.2f},{a_r:.2f},{a_b:.2f}) y '{shapes[j].name}' "
                    f"({b_l:.2f},{b_t:.2f},{b_r:.2f},{b_b:.2f}): "
                    f"inter={inter_w:.3f}\"x{inter_h:.3f}\""
                )


def test_ssot_metrics_present_and_zero_obsolete_numbers() -> None:
    """Valida presencia dinámica de cifras SSOT desde reports/*.json y cero cifras obsoletas."""
    prs = _load_presentation()
    full_text = _extract_all_slide_text(prs)
    ssot = load_ssot_bundle(ROOT_DIR)

    ds = ssot["dataset_audit"]
    mc = ssot["model_comparison"]
    lb = ssot["latency_benchmark"]
    hyb = mc["models"]["hybrid_ensemble"]
    es_g = mc["eval_es_novafin"]["with_guardrail"]["hybrid"]

    required_tokens = (
        f"{ds['cleaning_cascade']['final_clean_rows']:,}",
        f"{ds['splits']['train']['total']:,}",
        f"{ds['splits']['val']['total']:,}",
        f"{ds['splits']['test']['total']:,}",
        f"{hyb['f1_macro'] * 100.0:.2f}%",
        f"{hyb['recall_phishing'] * 100.0:.2f}%",
        f"{hyb['roc_auc']:.4f}",
        f"{lb['models']['hybrid_ensemble']['total_ms']['mean']:.2f}",
        f"{es_g['fpr'] * 100.0:.2f}%",
        "BODY.PEEK[]",
        "Figura 7.2",
        "Figura 7.6",
        "Fig. 7.3",
        "Fig. 7.4",
        "Fig. 7.5",
    )
    for token in required_tokens:
        assert token in full_text, f"Falta cifra/término SSOT obligatorio en PPTX: {token}"

    obsolete_tokens = (
        "37,118",
        "19,874",
        "17,243",
        "12.65",
        "28.29",
        "80.54",
        "92.91",
        "24,407",
        "17,083",
        "3,659",
        "3,665",
        "Híbrido 8f",
        "Clean-8",
    )
    for token in obsolete_tokens:
        assert token not in full_text, f"Se detectó cifra/etiqueta obsoleta en PPTX: {token}"


def test_build_presentation_fail_fast_on_missing_ssot(tmp_path: Path) -> None:
    """Verifica rechazo fail-fast cuando faltan reportes JSON o activos gráficos."""
    with pytest.raises(FileNotFoundError):
        load_ssot_bundle(tmp_path)
    with pytest.raises(FileNotFoundError):
        validate_image_assets(tmp_path)


def main() -> None:
    """Ejecución directa vía CLI de las pruebas de presentación."""
    raise SystemExit(pytest.main([__file__, "-v"]))


if __name__ == "__main__":
    main()
