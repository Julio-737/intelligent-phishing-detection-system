# Análisis de Errores (Falsos Positivos y Falsos Negativos) — SentinelPhish

> **Split de prueba (`data/test.csv`)**: N = 4,026 correos | **Benchmark español (`data/eval_es_novafin.csv`)**: N = 60 correos

## 1. Conteo Real de Errores en `data/test.csv` por Modelo y Fuente

| Modelo | FP Totales | FN Totales | Errores Totales | FP `enron` | FP `spamassassin` | FN `nazario` | FN `nigerian_fraud` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Baseline (TF-IDF + LinearSVC) | 2 | 5 | 7 | 2 | 0 | 4 | 1 |
| Modelo Avanzado (BiLSTM Optimizado) | 9 | 16 | 25 | 8 | 0 | 9 | 7 |
| Modelo Optimizado (Ensamble Híbrido v2 10f) | 3 | 5 | 8 | 3 | 0 | 4 | 1 |

- **Errores SVM corregidos por el Ensamble Híbrido**: `0`
- **Errores BiLSTM corregidos por el Ensamble Híbrido**: `20`
- **Errores compartidos por los 3 modelos**: `4`

### Ejemplos Anonimizados en `data/test.csv` (Ensamble Híbrido)

**Falsos Positivos (Ham marcado como Phishing):**
- **`TEST-3615`** (`enron`, real=`0`, pred=`1`, P=`0.9166`, banda=`ALTO`): `investment to all whom it may concern : i keep receiving such unsolicited messages ( please , see below ) that represent an obvious scam . is there any way to block out the mess...`
- **`TEST-0416`** (`enron`, real=`0`, pred=`1`, P=`0.7558`, banda=`ALTO`): `request for payroll reclassification the following payroll reclassification request has been submitted for your approval . click on this link to view document - - >`
- **`TEST-1006`** (`enron`, real=`0`, pred=`1`, P=`0.5418`, banda=`MEDIO`): `payroll distribution notice a delay has been experienced in the receipt of payroll direct deposit advices for today ' s payday . your payroll direct deposit advice will be avail...`

**Falsos Negativos (Phishing/Fraude no detectado):**
- **`TEST-1536`** (`nigerian_fraud`, real=`1`, pred=`0`, P=`0.0007`, banda=`BAJO`): `Re: Monkey costumes No luck this weekend with light colored or brown sweats. We looked in the mall, target and kohl's and only some dark colored sweats. There are lots of clothe...`
- **`TEST-0742`** (`nazario`, real=`1`, pred=`0`, P=`0.0014`, banda=`BAJO`): `DON'T DELETE THIS MESSAGE -- FOLDER INTERNAL DATA This text is part of the internal format of your mail folder, and is not a real message. It is created automatically by the mai...`
- **`TEST-2988`** (`nazario`, real=`1`, pred=`0`, P=`0.1291`, banda=`BAJO`): `RE: Maintenance Services. To All, Due to routine maintenance and enhancements, the following programs or systems access will not be available for use. Network Systems Access fro...`
- **`TEST-2230`** (`nazario`, real=`1`, pred=`0`, P=`0.1335`, banda=`BAJO`): `someone has your password Security Alert Dear [EMAIL], [EMAIL], [EMAIL], [EMAIL], [EMAIL], [EMAIL], [EMAIL], [EMAIL], [EMAIL], [EMAIL], [EMAIL], [EMAIL], [EMAIL], [EMAIL], [EMAI...`

## 2. Evaluación en Español NovaFin (`data/eval_es_novafin.csv`, N=60): Crudo vs. Guardrail Contextual

| Modelo | FP Crudo | FN Crudo | Acc Crudo | FPR Crudo | FP + Guardrail | FN + Guardrail | Acc + Guardrail | FPR + Guardrail |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Baseline (TF-IDF + LinearSVC) | 4 | 6 | 83.33% | 13.33% | 1 | 2 | 95.00% | 3.33% |
| Modelo Avanzado (BiLSTM Optimizado) | 19 | 3 | 63.33% | 63.33% | 3 | 0 | 95.00% | 10.00% |
| Modelo Optimizado (Ensamble Híbrido v2 10f) | 6 | 2 | 86.67% | 20.00% | 2 | 0 | 96.67% | 6.67% |

### Ejemplos Anonimizados en `data/eval_es_novafin.csv` (Híbrido Crudo)

**Falsos Positivos Crudos (resueltos por Guardrail cuando Zero-IoCs/Trusted):**
- **`NVF-ES-012`** (`sunat_comprobante_legitimo`, real=`0`, pred=`1`, P=`0.9284`, banda=`ALTO`): `Actualización Normativa sobre Factura Negociable (Ley N° 29623) Estimados participantes del sistema financiero, Publicamos las precisiones técnicas del formato UBL 2.1 para el r...`
- **`NVF-ES-013`** (`novafin_portal_interno_legitimo`, real=`0`, pred=`1`, P=`0.8880`, banda=`ALTO`): `Restablecimiento de acceso al Portal de Analistas NovaFin Hola, Recibimos una solicitud de cambio de acceso desde tu sesión corporativa para el usuario [EMAIL]. Si fuiste tú, co...`
- **`NVF-ES-027`** (`borde_legitimo_palabras_sensibles`, real=`0`, pred=`1`, P=`0.7572`, banda=`ALTO`): `Verificar estado de cuenta recaudadora antes del corte Buen día Tesorería, Favor de verificar el saldo en nuestra cuenta corriente de BCP ingresando a [URL:www.bcp.com.pe] para...`

**Falsos Negativos Crudos (spear-phishing/BEC en español):**
- **`NVF-ES-046`** (`adjunto_ejecutable_o_comprimido`, real=`1`, pred=`0`, P=`0.0920`, banda=`BAJO`): `Anexo de Adenda Contractual - Línea de Crédito Aprobada Estimado analista, Enviamos el formato editable con macros habilitadas Adenda_Garantia_NovaFin.docm para que habilite con...`
- **`NVF-ES-041`** (`enlace_tld_riesgo_o_ip_directa`, real=`1`, pred=`0`, P=`0.2574`, banda=`BAJO`): `Acceso al visor directo de expedientes crediticios SBS Por disposición normativa, debe validar su reporte de central de riesgos ingresando directamente a [URL:45.134.26.19] ante...`

## 3. Diagnóstico de Causas Raíz y Mitigaciones

### 1. Sesgo de formato Enron (lowercase y longitud corta)
- **Alcance**: data/test.csv (enron vs nazario/nigerian_fraud)
- **Causa raíz**: Enron (79.1% de ham) viene pre-lowercased en Zenodo (uppercase_ratio=0.0000) y presenta menor longitud media que nazario/nigerian_fraud.
- **Mitigación**: Ablación anti-sesgo en train_hybrid.py: exclusión de uppercase_ratio, char_len_log, word_count_log, exclamation_count y html_tag_count del meta-clasificador.

### 2. Falsos Positivos en español legítimo fuera de distribución (OOV)
- **Alcance**: data/eval_es_novafin.csv (cavali, sunat, novafin, mype, borde_legitimo)
- **Causa raíz**: Aunque Ling.csv y novafin_es_train.csv reducen el sesgo léxico, ciertos correos legítimos corporativos en español con vocabulario financiero/regulatorio denso disparan alertas crudas.
- **Mitigación**: Guardrail contextual (apply_contextual_guardrail) en app/triage_engine.py: modula a P<=0.05 cuando has_zero_iocs o has_trusted_workflow se cumple, reduciendo FPR a 6.67%.

### 3. Detección de BEC sutil en español sin URL ni urgencia explícita
- **Alcance**: data/eval_es_novafin.csv (borde_spear_phishing_sutil_bec)
- **Causa raíz**: Ataques BEC conversacionales de cambio de CCI/cuenta bancaria redactados con cortesía corporativa carecen de URLs maliciosas o adjuntos ejecutables.
- **Mitigación**: Incorporación de la 7ma señal limpia has_bec_signal (cambio de CCI/cuenta recaudadora) y corpus bilingüe novafin_es_train.csv: eleva Recall ES a 100.00% (0 FN en eval_es_novafin.csv).

### 4. Falsos Negativos residuales en fraude 419 / spear-phishing largo sin URL
- **Alcance**: data/test.csv (nigerian_fraud y nazario)
- **Causa raíz**: Correos conversacionales extensos (o etiquetas ruidosas de origen como Monkey costumes / FOLDER INTERNAL DATA) diluyen la densidad TF-IDF y truncan secuencias más allá de max_seq_len=256.
- **Mitigación**: Combinación SVM (word 1-2) + char_wb (3-5) + BiLSTM (max_mean, T=0.455) + 7 señales IoC limpias en el Ensamble Híbrido v2.
