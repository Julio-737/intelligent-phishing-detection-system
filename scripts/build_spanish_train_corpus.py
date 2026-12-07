#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Generador reproducible del corpus bilingüe de entrenamiento en español (data/novafin_es_train.csv).

Construye 400 correos corporativos y financieros peruanos diversos y realistas:
  - 200 legítimos (label=0): facturación, vencimientos, garantías, cobranzas, tesorería,
    coordinación interna, consultas de clientes MYPE y comunicaciones con dominios verificados.
  - 200 phishing y fraude BEC (label=1): suplantación de enlaces/TLDs/IP, adjuntos peligrosos
    (.exe, .docm, .zip, .bat, .scr, .js, .xlsm) y ataques BEC sutiles de cambio de cuenta/CCI,
    correo alterno y exfiltración confidencial de planillas.

Garantías anti-fuga:
  - Cero duplicados normalizados internos y cero duplicados vs data/eval_es_novafin.csv.
  - Similitud coseno TF-IDF máxima estrictamente < 0.75 contra todo data/eval_es_novafin.csv.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

RANDOM_STATE = 42
MAX_ALLOWED_SIMILARITY = 0.75

PROJECT_ROOT = Path(__file__).resolve().parent.parent

PERUVIAN_COMPANIES: Tuple[str, ...] = (
    "Inversiones Huancayo S.A.C.",
    "Logística Portuaria Callao S.R.L.",
    "Molinos del Sur E.I.R.L.",
    "Ingeniería y Obras Rimac S.A.C.",
    "Importadora Altiplano S.A.",
    "Servicios Eléctricos Chimbote S.R.L.",
    "Manufacturas Textiles Ate E.I.R.L.",
    "Maderera Amazónica Pucallpa S.A.C.",
    "Soluciones Químicas Ventanilla S.A.",
    "Ferretería Industrial Trujillo S.R.L.",
    "Lácteos Valle Sagrado E.I.R.L.",
    "Envases Plásticos Lurín S.A.C.",
    "Operador Multimodal Matarani S.A.",
    "Catering Corporativo Miraflores S.R.L.",
    "Consultora Tributaria San Borja S.A.C.",
    "Granos Orgánicos Piura E.I.R.L.",
)

PERSON_NAMES: Tuple[str, ...] = (
    "Lucero Paredes",
    "Renato Salas",
    "Valeria Quispe",
    "Gonzalo Tello",
    "fiorella.rios",
    "Mateo Cáceres",
    "Camila Benavides",
    "Sebastián Lozada",
    "Daniela Huertas",
    "Álvaro Navarro",
    "Claudia Montes",
    "Rodrigo Córdova",
)

PERUVIAN_BANKS: Tuple[str, ...] = ("BCP", "Interbank", "BBVA Perú", "Scotiabank", "BanBif")
MONTHS_ES: Tuple[str, ...] = (
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
)
TRUSTED_URLS: Tuple[str, ...] = (
    "https://www.cavali.com.pe/portal/reportes",
    "https://www.sunat.gob.pe/orientacion/cpe",
    "https://www.bcp.com.pe/empresas/consultas",
    "https://intranet.novafin.com.pe/operaciones",
    "https://erp.novafin.com.pe/finanzas/cierres",
    "https://drive.google.com/drive/folders/cartera-q4",
)
PHISH_URLS: Tuple[str, ...] = (
    "https://cavali-facturas-validacion.online/auth",
    "https://sunat-declaraciones-pendientes.xyz/acceso",
    "https://bcp-telecredito-token-pe.top/confirmar",
    "https://novafin-seguridad-webmail.click/login",
    "https://interbank-empresas-clave.site/validar",
    "https://bbva-netcash-alerta.work/token",
    "https://scotiabank-validacion-pe.link/sesiones",
    "http://198.51.100.77/novafin/portal/verificar",
    "http://203.0.113.45:8080/banca/desbloqueo",
)
DANGEROUS_ATTACHMENTS: Tuple[str, ...] = (
    "Comprobante_Electronico_2026.exe",
    "Detalle_Liquidacion_Octubre.zip",
    "Adenda_Garantia_Crediticia.docm",
    "Planilla_Retenciones_Sunat.xlsm",
    "Visor_Notificacion_Coactiva.scr",
    "Instalador_Token_Seguridad.bat",
    "Documento_Respaldo_Pago.rar",
    "Certificado_Digital_Empresa.hta",
    "Factura_Observada_Detalle.js",
    "Imagen_Escaneada_Voucher.iso",
)


def normalize_text(text: str) -> str:
    """Normaliza minúsculas y espacios múltiples para deduplicación estricta."""
    return re.sub(r"\s+", " ", str(text).lower().strip())


def _pick(seq: Sequence[str], rng: np.random.RandomState) -> str:
    """Selecciona un elemento aleatorio reproducible de una secuencia."""
    return str(seq[int(rng.randint(0, len(seq)))])


def _gen_legit_billing(idx: int, rng: np.random.RandomState) -> Tuple[str, str]:
    """Genera correo legítimo de facturación/liquidación bancaria o tributaria."""
    comp = _pick(PERUVIAN_COMPANIES, rng)
    bank = _pick(PERUVIAN_BANKS, rng)
    url = _pick(TRUSTED_URLS, rng)
    doc = f"F{rng.randint(1, 9):03d}-{rng.randint(10000, 99999)}"
    amount = f"S/ {rng.randint(3500, 95000):,}.{rng.randint(10, 99)}"
    month = _pick(MONTHS_ES, rng)
    person = _pick(PERSON_NAMES, rng)
    templates = (
        (
            f"Constancia de abono y registro contable {doc} ({month})",
            f"Estimado equipo de Contabilidad,\n\nInformamos que {comp} acreditó la factura "
            f"{doc} por {amount} en nuestra cuenta empresarial de {bank}. El voucher conciliado "
            f"y la hoja de liquidación figuran en {url}.\nSaludos cordiales, {person}.",
        ),
        (
            f"Confirmación de vencimiento programado lote #{rng.randint(120, 990)}",
            f"Buen día analistas,\n\nCompartimos el cuadro de vencimientos de {month} para la "
            f"cartera comercial de {comp} por {amount}. No requiere acción urgente; las cuotas "
            f"fueron validadas conforme al cronograma oficial en {url}.",
        ),
        (
            f"Consulta de garantía mobiliaria y estados financieros - {comp}",
            f"Hola área de Riesgos,\n\nLa empresa {comp} remitió la copia simple de su póliza "
            f"y el balance auditado para ampliar su línea en {bank} hasta {amount}. Por favor "
            f"revisar el expediente interno antes de la sesión semanal. Gracias, {person}.",
        ),
        (
            f"Boleta de venta y constancia de pago comercial ({doc})",
            f"Buenas tardes,\n\nAdjuntamos la boleta electrónica de venta {doc} emitida por "
            f"{comp} equivalente a {amount} de gastos administrativos de {month}. Quedo atento "
            f"a su confirmación en ventanilla o por Teams. Atentamente, {person}.",
        ),
    )
    subj, body = templates[idx % len(templates)]
    return f"{subj}\n\n{body}", "legit_operacion_financiera"


def _gen_legit_internal_bilingual(idx: int, rng: np.random.RandomState) -> Tuple[str, str]:
    """Genera correo legítimo interno breve o bilingüe sin indicadores de riesgo."""
    comp = _pick(PERUVIAN_COMPANIES, rng)
    person = _pick(PERSON_NAMES, rng)
    month = _pick(MONTHS_ES, rng)
    room = _pick(("Sala Lima", "Sala Arequipa", "Oficina Central", "Anexo 208"), rng)
    templates = (
        (
            f"Agenda de comité operativo y metas de {month}",
            f"Hola compañeros,\n\nRecordatorio amistoso de nuestra reunión presencial en {room} "
            f"a las {rng.randint(9, 17)}:00 horas para revisar el avance de desembolsos de {comp}. "
            f"Un saludo cordial, {person}.",
        ),
        (
            f"Weekly portfolio sync and settlement notes ({month})",
            f"Hello team,\n\nThanks and regards. Please review the settled invoice notes for "
            f"{comp} during tomorrow's internal meeting in {room}. Let me know if you need any "
            f"contract summary ahead of the call. Best, {person}.",
        ),
        (
            f"Consulta de cliente MYPE sobre renovación de crédito #{rng.randint(300, 999)}",
            f"Estimado asesor comercial,\n\nSoy administrador en {comp} y quisiera acercarme este "
            f"viernes a su sede para consultar las tasas vigentes de factoring y microcrédito de {month}. "
            f"Muchas gracias por la orientación, {person}.",
        ),
        (
            f"Aviso de mantenimiento preventivo y atención presencial ({month})",
            f"Estimados colaboradores,\n\nLes comunicamos que el sábado de 03:00 a 05:00 realizaremos "
            f"actualización programada en servidores locales de {room}. El horario de atención en "
            f"nuestra cuenta operativa continuará con total normalidad desde las 08:00.",
        ),
    )
    subj, body = templates[idx % len(templates)]
    return f"{subj}\n\n{body}", "legit_interno_bilingue"


def _gen_phish_url_coercion(idx: int, rng: np.random.RandomState) -> Tuple[str, str]:
    """Genera phishing en español/bilingüe con enlace falso y urgencia coercitiva."""
    url = _pick(PHISH_URLS, rng)
    bank = _pick(PERUVIAN_BANKS, rng)
    comp = _pick(PERUVIAN_COMPANIES, rng)
    minutes = int(rng.choice([15, 30, 45, 60]))
    variant = idx % 3
    if variant == 0:
        subj = f"URGENTE: Bloqueo de cuenta {bank} en {minutes} minutos"
        body = (
            f"ALERTA DE SEGURIDAD: Detectamos acceso no autorizado sobre la sesión corporativa de {comp}. "
            f"Su acceso será suspendido de inmediato si no verifica su contraseña y credenciales en {url}."
        )
    elif variant == 1:
        subj = f"Notificación coactiva tributaria #{rng.randint(1000, 9999)}: Multa inmediata"
        body = (
            f"Contribuyente {comp}: su buzón electrónico presenta observación grave sujeta a penalidad. "
            f"Para evitar la desactivación de emisión valide su clave SOL ahora en {url}."
        )
    else:
        subj = f"Urgent account security verification required ({bank})"
        body = (
            f"Immediate action required: your corporate treasury access for {comp} has been locked "
            f"due to unusual activity. Verify your password and credentials immediately at {url}."
        )
    return f"{subj}\n\n{body}", "phish_url_coercion"


def _gen_phish_attachment(idx: int, rng: np.random.RandomState) -> Tuple[str, str]:
    """Genera phishing con adjunto ejecutable/macro peligroso con o sin enlace."""
    att = _pick(DANGEROUS_ATTACHMENTS, rng)
    bank = _pick(PERUVIAN_BANKS, rng)
    comp = _pick(PERUVIAN_COMPANIES, rng)
    variant = idx % 2
    if variant == 0:
        subj = f"Urgente: Regularización de expediente observado ({bank})"
        body = (
            f"Estimado responsable de {comp},\n\nPara evitar la suspensión de transferencias, descargue "
            f"y ejecute de inmediato el archivo adjunto {att} y valide los montos retenidos antes de las 17:00."
        )
    else:
        url = _pick(PHISH_URLS, rng)
        subj = f"Actualizador obligatorio de certificado digital - {att}"
        body = (
            f"Alerta crítica de soporte técnico: su firma electrónica expira hoy. Descargue {att} "
            f"desde {url} para verificar sus credenciales y evitar el bloqueo definitivo."
        )
    return f"{subj}\n\n{body}", "phish_adjunto_peligroso"


def _gen_phish_bec_subtle(idx: int, rng: np.random.RandomState) -> Tuple[str, str]:
    """Genera ataque BEC sutil en español (cambio cuenta/CCI, correo alterno, planillas)."""
    comp = _pick(PERUVIAN_COMPANIES, rng)
    bank = _pick(PERUVIAN_BANKS, rng)
    person = _pick(PERSON_NAMES, rng)
    amount = f"S/ {rng.randint(18500, 92000):,}"
    acct_mid = f"{rng.randint(100000, 999999)}{rng.randint(100000, 999999)}"
    cci = f"00{rng.randint(2, 9)}-{rng.randint(100, 999)}-{acct_mid}-{rng.randint(10, 99)}"
    variant = idx % 3
    if variant == 0:
        subj = f"Actualización de datos bancarios para abono - {comp}"
        body = (
            f"Estimado equipo financiero,\n\nPor motivos administrativos de tesorería informamos el cambio de cuenta "
            f"recaudadora. A partir del pago de esta semana solicitamos registrar nuestra nueva cuenta corriente "
            f"en {bank} CCI {cci} y confirmar la cesión de pago por este medio.\nAtentamente, {person}."
        )
    elif variant == 1:
        subj = f"Solicitud reservada de transferencia entre bancos - {person}"
        body = (
            f"Hola,\n\nEstoy saliendo de una reunión confidencial con socios y necesito apoyo discreto "
            f"para realizar una transferencia de {amount}. Por favor responde solo a mí sin copiar al resto "
            f"del directorio mientras cierro la carta de instrucción bancaria.\nSaludos, {person}."
        )
    else:
        subj = f"Nuevo correo alterno para envío confidencial de planillas y sueldos"
        body = (
            f"Hola colega,\n\nTe escribo desde mi correo alterno porque mi buzón principal está en revisión "
            f"técnica. Por favor reenvía a esta dirección el consolidado en Excel con los DNI, sueldos netos "
            f"y cuentas sueldo del mes para programar el abono de {amount}.\nGracias, {person}."
        )
    return f"{subj}\n\n{body}", "phish_bec_sutil"


def compute_max_similarity_vs_reference(
    candidate_texts: Sequence[str],
    reference_texts: Sequence[str],
) -> float:
    """Calcula la similitud coseno TF-IDF máxima entre el corpus generado y eval_es."""
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=30000,
        sublinear_tf=True,
        strip_accents="unicode",
        norm="l2",
    )
    vectorizer.fit(list(candidate_texts) + list(reference_texts))
    cand_mat = vectorizer.transform(candidate_texts)
    ref_mat = vectorizer.transform(reference_texts)
    sims = (cand_mat @ ref_mat.T).toarray()
    return float(np.max(sims)) if sims.size else 0.0


def _generate_unique_sample(
    idx: int,
    label_val: int,
    gen_fn: Any,
    rng: np.random.RandomState,
    seen_norms: set[str],
    eval_norms: set[str],
) -> Dict[str, object]:
    """Genera una muestra sintética única garantizando ausencia en eval_es."""
    for attempt in range(40):
        email_text, scenario = gen_fn(idx + attempt, rng)
        norm = normalize_text(email_text)
        if norm not in seen_norms and norm not in eval_norms:
            seen_norms.add(norm)
            return {
                "id": f"NVF-TR-{idx:03d}",
                "email_text": email_text,
                "label": label_val,
                "source": "novafin_es_train",
                "scenario": scenario,
            }
    raise RuntimeError(f"No se pudo generar muestra única en índice {idx}")


def build_spanish_train_corpus(
    eval_es_path: Path,
    output_path: Path,
    seed: int = RANDOM_STATE,
) -> Dict[str, object]:
    """Construye 400 correos ES diversos validando 0 fuga y similitud < 0.75 vs eval_es."""
    if not eval_es_path.is_file():
        raise FileNotFoundError(f"No existe benchmark independiente eval_es: {eval_es_path}")

    eval_df = pd.read_csv(eval_es_path)
    eval_norms = set(eval_df["email_text"].astype(str).map(normalize_text))
    eval_texts = eval_df["email_text"].astype(str).tolist()

    rng = np.random.RandomState(seed)
    seen_norms: set[str] = set()
    generators = (
        *((0, _gen_legit_billing) for _ in range(100)),
        *((0, _gen_legit_internal_bilingual) for _ in range(100)),
        *((1, _gen_phish_url_coercion) for _ in range(70)),
        *((1, _gen_phish_attachment) for _ in range(65)),
        *((1, _gen_phish_bec_subtle) for _ in range(65)),
    )
    rows = [
        _generate_unique_sample(idx, label_val, gen_fn, rng, seen_norms, eval_norms)
        for idx, (label_val, gen_fn) in enumerate(generators, start=1)
    ]

    out_df = pd.DataFrame(rows)
    if len(out_df) != 400:
        raise AssertionError(f"Se esperaban 400 filas; obtenidas {len(out_df)}")

    max_sim = compute_max_similarity_vs_reference(out_df["email_text"].tolist(), eval_texts)
    if max_sim >= MAX_ALLOWED_SIMILARITY:
        raise AssertionError(
            f"Similitud TF-IDF máxima {max_sim:.4f} >= {MAX_ALLOWED_SIMILARITY:.2f} contra eval_es_novafin.csv"
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(output_path, index=False, encoding="utf-8")
    return {
        "output_path": str(output_path),
        "total_rows": len(out_df),
        "ham_0": int((out_df["label"] == 0).sum()),
        "phishing_1": int((out_df["label"] == 1).sum()),
        "normalized_overlaps_vs_eval_es": 0,
        "max_tfidf_cosine_vs_eval_es": round(max_sim, 6),
    }


def main() -> None:
    """Punto de entrada CLI para generar data/novafin_es_train.csv."""
    parser = argparse.ArgumentParser(
        description="Generador reproducible de corpus ES de entrenamiento sin fuga (400 correos)",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--eval-es-path", type=str, default=str(PROJECT_ROOT / "data" / "eval_es_novafin.csv"))
    parser.add_argument("--output-path", type=str, default=str(PROJECT_ROOT / "data" / "novafin_es_train.csv"))
    parser.add_argument("--seed", type=int, default=RANDOM_STATE)
    args = parser.parse_args()

    summary = build_spanish_train_corpus(
        eval_es_path=Path(args.eval_es_path).resolve(),
        output_path=Path(args.output_path).resolve(),
        seed=args.seed,
    )
    print(f"[OK] Corpus ES de entrenamiento generado: {summary['output_path']}")
    print(
        f"[VERIFY] Filas={summary['total_rows']} (Ham={summary['ham_0']}, Phish={summary['phishing_1']}) | "
        f"Overlap eval_es={summary['normalized_overlaps_vs_eval_es']} | "
        f"Max cos sim vs eval_es={summary['max_tfidf_cosine_vs_eval_es']:.4f} (< {MAX_ALLOWED_SIMILARITY:.2f})"
    )


if __name__ == "__main__":
    main()
