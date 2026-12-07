# Data Card: Phishing Email Curated Datasets (Variante 3A + 3B) y Benchmark NovaFin ES

> Formato basado en Google Model Cards for Datasets · Fuente única de verdad: [`reports/dataset_audit.json`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/dataset_audit.json).

---

## 1. Identificación del Dataset Base

| Campo | Valor |
| :--- | :--- |
| **Nombre** | Phishing Email Curated Datasets |
| **Versión / Variante Aplicada** | v2 (Ruta B) · **Variante 3A + 3B + Ling + ES** (`3A_no_commercial_spam_with_ling_3B_nigerian_fraud_plus_es_train`) |
| **DOI** | `10.5281/zenodo.8339691` |
| **URL** | <https://zenodo.org/records/8339691> |
| **Licencia** | Open Access (Zenodo) |
| **Idioma predominante** | Inglés (Zenodo real) + Español (`novafin_es_train.csv` en `train`/`val` + benchmark independiente `eval_es_novafin.csv`) |
| **Periodo cubierto** | 1995 – 2022 (sub-datasets seleccionados: 1999 – 2007+) |
| **Semilla y Partición** | `random_state = 42` · Estratificada 70% / 15% / 15% por `(source, label)` (`test.csv` 100% Zenodo real) |

---

## 2. Autores y Cita Requerida

**Autores**: Champa, Arifa I.; Rabbi, Md Fazle; Zibran, Minhaz F.

```
Champa, A. I., Rabbi, M. F., & Zibran, M. F. (2024). Curated datasets and feature analysis
for phishing email detection with machine learning. En 3rd IEEE International Conference
on Computing and Machine Intelligence (ICMI) (pp. 1–7). IEEE.
https://doi.org/10.5281/zenodo.8339691
```

---

## 3. Sub-datasets Crudos y Curaduría Variante 3A + 3B + Ling

El script [`scripts/prepare_dataset.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/prepare_dataset.py) ingesta cinco archivos CSV de Zenodo sumando **`43,332`** registros crudos:

| Archivo | Fuente (`source`) | Filas Crudas | Desglose Crudo (`0` / `1`) | Filtro 3A+3B | Descartados Filtro | Conservados Post-3A |
| :--- | :--- | :---: | :---: | :--- | :---: | :---: |
| `Nazario.csv` | `nazario` | `1,565` | `0` / `1,565` | Conservar `label=1` (3B) | `0` | `1,565` |
| `Nigerian_Fraud.csv` | `nigerian_fraud` | `3,332` | `0` / `3,332` | Conservar `label=1` (3B) | `0` | `3,332` |
| `SpamAssasin.csv` | `spamassassin` | `5,809` | `4,091` / `1,718` | Conservar solo `label=0` (3A) | `1,718` | `4,091` |
| `Enron.csv` | `enron` | `29,767` | `15,791` / `13,976` | Conservar solo `label=0` (3A) | `13,976` | `15,791` |
| `Ling.csv` | `ling` | `2,859` | `2,401` / `458` | Conservar solo `label=0` (3A) | `458` | `2,401` |
| **Total Consolidado** | **5 fuentes** | **`43,332`** | **`22,283` / `21,049`** | **Purga spam comercial** | **`16,152`** | **`27,180`** |

### Cascada de Limpieza, Deduplicación e Inyección ES Pre-Split

1. **Filas post-Variante 3A**: `27,180`
2. **Textos vacíos o nulos eliminados**: `0`
3. **Textos menores a 10 caracteres eliminados**: `0`
4. **Duplicados exactos eliminados**: `14`
5. **Duplicados normalizados eliminados** (`re.sub(r'\s+', ' ', text.lower().strip())`): `358`
6. **Dataset Zenodo real limpio final (`data/phishing_dataset_clean.csv`)**: **`26,808`** registros (`21,965` ham / `4,843` phishing-fraude).
7. **Corpus bilingüe de entrenamiento (`data/novafin_es_train.csv`)**: `400` correos (`200` ham / `200` phishing-BEC) generados por `scripts/build_spanish_train_corpus.py`, divididos 80/20 exclusivamente en `train` (`320`) y `val` (`80`), manteniendo **`test.csv` 100% libre de sintéticos**.

---

## 4. Distribución Final de Clases y Splits Estratificados

| Conjunto | Total | Ham (`label=0`) | Phishing/Fraude (`label=1`) | Ratio Positivo | Desglose por Fuente |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Limpio Zenodo (`clean`)** | **`26,808`** | `21,965` (81.93%) | `4,843` (18.07%) | `0.180655` | Enron `15,474`, SA `4,090`, Ling `2,401`, Nazario `1,552`, Nigerian `3,291` |
| **Train (70% + 80% ES)** | **`19,083`** | `15,534` | `3,549` | `0.185977` | Zenodo (`18,763`: Enron `10,831`, SA `2,863`, Ling `1,680`, Nazario `1,086`, Nig `2,303`) + ES (`320`: `160`/`160`) |
| **Val (15% + 20% ES)** | **`4,099`** | `3,334` | `765` | `0.186631` | Zenodo (`4,019`: Enron `2,321`, SA `613`, Ling `360`, Nazario `232`, Nig `493`) + ES (`80`: `40`/`40`) |
| **Test (15% Zenodo puro)** | **`4,026`** | `3,297` | `729` | `0.181073` | Enron `2,322`, SA `614`, Ling `361`, Nazario `234`, Nigerian `495` (`0` ES sintéticos) |

### Auditoría de Integridad Anti-Fuga (`reports/dataset_audit.json`)
- **Solapamientos normalizados (`train_val`, `train_test`, `val_test`)**: `0` / `0` / `0` (`0` contra `eval_es_novafin.csv`).
- **Registros `label=1` provenientes de Enron/SpamAssassin/Ling**: `0`; **sintéticos en `test.csv`**: `0`.
- **Política de desbalance**: Se preserva el 100% del ham limpio (`81.93%` en Zenodo) y se compensa mediante `class_weight='balanced'` (SVM) y `CrossEntropyLoss(weight=[0.614233, 2.688504])` (BiLSTM v2 Optimizado).

---

## 5. Benchmark Independiente en Español NovaFin (`data/eval_es_novafin.csv`)

Generado determinísticamente por [`scripts/build_eval_es.py`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/scripts/build_eval_es.py):

- **Volumen**: **`60`** correos balanceados (`30` legítimos `label=0` + `30` phishing/BEC `label=1`).
- **Dominio**: Operación real de **NovaFin Soluciones Financieras S.A.C.** (liquidaciones CAVALI FACTRACK, comprobantes SUNAT, avisos MYPE informales, spear-phishing con IPs directas/TLDs de riesgo/adjuntos peligrosos y ataques BEC sutiles).
- **Verificación**: `0` nulos, `0` duplicados internos y `0` colisiones normalizadas contra `train.csv`, `val.csv`, `test.csv` y `novafin_es_train.csv`.

---

## 6. Limitaciones Conocidas y Mitigaciones

| Limitación | Impacto | Mitigación Implementada |
| :--- | :--- | :--- |
| Corpus Zenodo predominantemente en inglés (1999–2007+) | Terminología financiera peruana fuera de vocabulario | `Ling.csv` + `novafin_es_train.csv` (en `train`/`val`) + `apply_contextual_guardrail()` (`FPR ES = 6.67%`, `Recall ES = 100.00%`) |
| Sesgo de formato en `Enron.csv` y `Ling.csv` (`uppercase_ratio=0.0000`) | Meta-clasificadores pueden sobreajustar al estilo del corpus | Ablación anti-sesgo en `train_hybrid.py` excluyendo 5 features de formato/longitud |
| `Nigerian_Fraud.csv` incluye fraudes 419 conversacionales extensos | Mayor longitud y vocabulario narrativo | Ventana ampliada (`max_seq_len=256` en BiLSTM v2) + `char_wb (3-5)` + SVM + 7 IoCs |
| Privacidad | Protección de identidad corporativa | Enron y Ling de dominio público; cero datos reales de clientes NovaFin; ejemplos anonimizados en `error_analysis.md` |
