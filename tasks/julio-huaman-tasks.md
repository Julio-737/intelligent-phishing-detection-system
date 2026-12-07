# Plan de Ejecución Documental y Evaluativa — Julio Huaman (`J1` a `J5`)

> **Responsable**: Huaman Franco, Julio Cesar (`U17214595` · `u17214595@utp.edu.pe`)  
> **Rol**: Planteamiento, Estado del Arte, Referencias APA 7ma, Integración SSOT (Cap. III, IV, VI, VII, X, Resumen) y Exportación PDF  
> **Documento Compartido**: Google Doc `sistema_inteligente_de_deteccion_de_phishing-utp` (`1DaS2Gv6-n6xX2a60KCEUhmxI0JFSQwqvbaLxoc2wWXg`)  
> **Corte de Realidad**: **Jueves 19 Nov 2026, 22:35 UTC-5** (~62 horas restantes)  
> **Plazo Máximo Inamovible**: **Domingo 22 Nov 2026, 13:12 (01:12 p.m. UTC-5)**

---

> [!IMPORTANT]
> **PLAN NO BLOQUEANTE (VIE 20 – DOM 22 NOV): EL REPOSITORIO TÉCNICO YA ESTÁ 100% LISTO HOY**  
> 1. **Fase A — 100% Independiente (Vie 20 Nov, `23:59` — CERO dependencia de Flavio)**: Editas directamente en el Google Doc los Capítulos **I, II, III y XII** (`J1`, `J2`, `J3`). Hoy el Google Doc sigue en estado Avance 2 (`5,012` palabras, termina en `2.6.4`, conserva `37,141/37,118/37,117`, `"se entrenarán"`, `2.2–2.6` dentro de Cap. II, doble `2.5.3.` y `Linh et al. (2026)` duplicado).  
> 2. **Fase B — Integración Copy-Paste (Sáb 21 Nov, `22:00` — dependencia puntual única YA ENTREGADA HOY)**: Flavio ya cerró al 100% el repositorio y te comparte **hoy mismo** el paquete listo para copiar y pegar: **`reports/tf_chapters_ssot.md`** (7 Bloques `SSOT-*` redactados) + las **8 figuras PNG vigentes** en `figures/`. Solo copias, pegas y formateas (`J4` y parte 1 de `J5`).  
> 3. **Fase C — Cierre y Subida (Dom 22 Nov, `09:00–11:30`, entrega oficial `< 13:12 p.m.`)**: Exportas el PDF candidato a las `09:00` para que Flavio corra `scripts/audit_pdf.py`, aplicas correcciones puntuales y re-exportas el PDF definitivo antes de las `11:30`.  
> 4. **Regla de Oro (Cero Cifras Heredadas)**: Queda prohibido conservar cifras obsoletas de Avance 2 (`37,118`, `37,117`, `19,874`, `17,243`, `17,235`, `"se entrenarán"`, `BeautifulSoup`, `NLTK`, `lematización`). El corpus real verificado hoy es **`24,407` correos limpios** (`19,564` ham / `4,843` phishing-fraude; splits `17,083 / 3,659 / 3,665`; `0` solapamientos).

---

## 1. Tablero Cronológico por Fases (`J1` a `J5`)

| ID | Fase | Fecha y Hora Límite (UTC-5) | Capítulos en Google Doc | Acción Principal | Dependencia |
| :---: | :---: | :--- | :--- | :--- | :---: |
| **`J1`** | **Fase A** | **Vie 20 Nov 2026, `23:59`** | Cap. I (`1.1–1.4`, Objetivos, Alcance) | Fuentes verificadas en `1.3` (Fortinet / Check Point / CNSD-PCM), `OE1–OE5` medibles ligados 1:1 a entregables, alcance/idioma honesto | **CERO dependencia** |
| **`J2`** | **Fase A** | **Vie 20 Nov 2026, `23:59`** | Cap. II (Estado del Arte) | Sacar `2.2–2.6` fuera de Cap. II, quitar doble `2.5.3.`, insertar **Tabla 2.1 ($\ge 8$ artículos 2021–2026 con DOIs verificados)** + párrafo de diferenciación | **CERO dependencia** |
| **`J3`** | **Fase A** | **Vie 20 Nov 2026, `23:59`** | Cap. XII (Referencias APA) + Cap. III (Fundamentos IA) | Quitar duplicado `Linh et al. (2026)` (pág. 30), orden alfabético A–Z, validar DOIs 1:1 + Cap. III solo con tecnologías reales (guiado por `BLOQUE 2: SSOT-CAP3`) | **CERO dependencia** *(apoyo opcional `BLOQUE 2` ya disponible hoy)* |
| **`J4`** | **Fase B** | **Sáb 21 Nov 2026, `22:00`** | Cap. IV, Cap. VI y Cap. VII | Copiar y pegar desde `reports/tf_chapters_ssot.md` los bloques `SSOT-CAP4`, `SSOT-CAP6` y `SSOT-CAP7` + insertar las **8 figuras PNG** de `figures/` | `tf_chapters_ssot.md` + 8 PNGs *(ya entregados HOY)* |
| **`J5`** | **Fase B + C** | **Sáb 21 Nov, `22:00`** *(pegado + purga)*<br>**Dom 22 Nov, `09:00`** *(PDF candidato)*<br>**Dom 22 Nov, `11:30`** *(PDF definitivo)* | Resumen / Abstract + Cap. X + Todo el Doc → PDF | Pegar `BLOQUE 1: SSOT-RESUMEN-Y-CAP10`, purgar `37,118`/`19,874`/`17,243`/`se entrenarán`, exportar PDF candidato `09:00` para `audit_pdf.py` y re-exportar definitivo `< 11:30` | `tf_chapters_ssot.md` + `V4` (Cap. VIII) + `audit_pdf.py` (Dom `09:00`) |

---

## 2. Fase A — 100% Independiente (Vie 20 Nov, `23:59` — CERO Dependencia)

### `J1` — Corrección Integral del Capítulo I en Google Doc
- **Deadline**: **Vie 20 Nov 2026, `23:59` (UTC-5)**
- **Ubicación**: Capítulo I (Planteamiento del Problema) — secciones `1.2`, `1.3`, Objetivos y Alcance.
- **Pasos exactos**:
  1. **Fuentes verificadas en `1.3` (Evidencia del Problema)**:
     - El borrador actual cita cifras atribuidas a **Fortinet**, **Check Point** y **CNSD-PCM** sin referencia verificable.
     - Busca los reportes oficiales reales (título exacto, año, entidad y URL oficial), verifica el dato literal y corrige el texto para que coincida 100% con la fuente. Anota las 3 referencias para agregarlas en `J3` (Cap. XII).
     - Mantén aclarado explícitamente que la tasa de fallo de **`18.5%`** corresponde al **escenario de estudio interno de NovaFin Soluciones Financieras S.A.C.**, no a una estadística pública externa.
  2. **Redactar `OE1` a `OE5` medibles y ligados 1:1 a entregables**:
     - **`OE1` (Curaduría sin fuga 3A+3B y evaluación bilingüe)**: Depurar el corpus histórico (descartando spam comercial de Enron/SpamAssassin, ampliando con fraude de ingeniería social del mismo Zenodo y aplicando deduplicación normalizada previa al split 70/15/15) e incorporar un conjunto independiente de evaluación en español para NovaFin (`60` correos).
     - **`OE2` (Modelo Baseline calibrado)**: Entrenar y calibrar un modelo lineal TF-IDF + `LinearSVC` con calibración isotónica como línea base reproducible en CPU.
     - **`OE3` (Modelo Avanzado y Ensamble Híbrido)**: Entrenar una red `BiLSTM` optimizada con validación (`val.csv`) y *early stopping*, y construir un **Ensamble Híbrido de 8 features** (probabilidades SVM + BiLSTM + señales heurísticas estructurales) calibrado en `val.csv`.
     - **`OE4` (Evaluación integral, latencia y análisis de errores)**: Evaluar comparativamente Baseline SVM, BiLSTM Optimizado y Ensamble Híbrido con IC 95% Bootstrap (`n=1000`), desglose por fuente, umbrales (`0.50` / 3 bandas `0.35–0.75`), desempeño en español (`eval_es_novafin.csv`), latencia CPU uniforme (`3` reps × `200` muestras) y Análisis de Errores (FP/FN).
     - **`OE5` (MVP funcional local y gobernanza ética)**: Implementar y verificar mediante pruebas automatizadas (`pytest`) un prototipo local en Streamlit con lectura pasiva `IMAP SSL` (`BODY.PEEK[]`), saneamiento HTML, guardrail contextual y marco de gobernanza ética.
  3. **Alcance e Idioma Honesto**:
     - Declara explícitamente que el corpus público de entrenamiento es histórico y mayoritariamente en **inglés**, mientras que la validación en **español financiero peruano (NovaFin)** se realiza sobre un conjunto controlado de `60` correos con apoyo del guardrail contextual, sin afirmar generalización productiva masiva no medida.
- **Check rápido**: `1.3` con 3 citas oficiales verificadas + `OE1–OE5` medibles + alcance bilingüe honesto.

---

### `J2` — Limpieza Estructural del Capítulo II + Tabla 2.1 ($\ge 8$ Artículos) + Diferenciación
- **Deadline**: **Vie 20 Nov 2026, `23:59` (UTC-5)**
- **Ubicación**: Capítulo II (Estado del Arte).
- **Pasos exactos**:
  1. **Sacar `2.2–2.6` fuera del Cap. II y eliminar el doble `2.5.3.`**:
     - En el Google Doc actual (`5,012` palabras), el Cap. II termina en `2.6.4` absorbiendo indebidamente dataset, preprocesamiento, entrenamiento y resultados, y presenta doble numeración `2.5.3.`.
     - Retira completamente las secciones `2.2` a `2.6.4` del Cap. II (ese contenido será reemplazado por los bloques verificados de Cap. IV, VI y VII en Fase B) y elimina cualquier `2.5.3.` duplicado.
  2. **Insertar Tabla 2.1 Comparativa Sistemática ($\ge 8$ artículos de los últimos 5 años, 2021–2026)**:
     - Selecciona al menos **8 artículos reales** (Google Scholar, IEEE Xplore, ACM, Springer, Elsevier o arXiv) sobre detección de phishing en correos electrónicos cubriendo enfoques clásicos (TF-IDF/SVM), secuenciales (BiLSTM/CNN), Transformers (BERT/DistilBERT) e híbridos/ensambles con heurísticas.
     - Verifica que cada **DOI (`https://doi.org/...`)** o enlace arXiv abra el artículo real (prohibido inventar DOIs).
     - Columnas obligatorias (7):
       `Autor y Año | Problema Abordado | Corpus e Idioma | Arquitectura / Técnica | Métricas Reportadas | Limitación Identificada | Aporte / Diferenciación para Nuestro TF`
  3. **Redactar párrafo de diferenciación con brecha verificable (cierre del Cap. II)**:
     - Sintetiza en 3 ejes concretos la brecha que cubre nuestro TF:
       1. **Curaduría sin fuga y sin spam comercial (3A+3B)** con auditoría de *near-duplicates* y desglose por fuente, evitando métricas infladas por mezcla de spam.
       2. **Ensamble Híbrido (8 features) + triaje operativo en 3 bandas (`<0.35`, `0.35–0.75`, `>=0.75`)** con evaluación controlada en español financiero (`eval_es_novafin.csv`) y guardrail contextual.
       3. **Ejecución local auditable en CPU** con protocolo uniforme de latencia (`p50`/`p95`/`p99`) sin enviar correos corporativos a APIs externas en la nube.
- **Check rápido**: Cap. II sin `2.2–2.6` ni doble `2.5.3.`, Tabla 2.1 con $\ge 8$ estudios 2021–2026 con DOIs reales, y párrafo de diferenciación cerrado.

---

### `J3` — Limpieza del Capítulo XII (APA 7ma) + Capítulo III (Solo Tecnologías Reales)
- **Deadline**: **Vie 20 Nov 2026, `23:59` (UTC-5)**
- **Ubicación**: Capítulo XII (Referencias Bibliográficas) y Capítulo III (Fundamentos Teóricos de IA).
- **Pasos exactos**:
  1. **Capítulo XII (Referencias APA 7ma edición)**:
     - **Elimina la entrada duplicada de `Linh et al. (2026)`** que aparece repetida en la página 30 del borrador de Avance 2.
     - Ordena toda la bibliografía en **orden alfabético estricto (A → Z)**.
     - Valida todos los DOIs/URLs e incluye las 3 fuentes verificadas de `J1` (Cap. 1.3), los $\ge 8$ artículos de Tabla 2.1 (`J2`) y el dataset Zenodo oficial (`https://doi.org/10.5281/zenodo.8339691`).
     - Cruza **1:1**: toda cita en el texto tiene entrada en Cap. XII y no quedan referencias huérfanas.
  2. **Capítulo III (Fundamentos Teóricos — Solo Tecnologías Realmente Usadas)**:
     - Apóyate directamente en **`BLOQUE 2: SSOT-CAP3`** de `reports/tf_chapters_ssot.md` (ya disponible hoy) para redactar/estructurar Cap. III cubriendo **únicamente** lo realmente implementado:
       1. **TF-IDF (`n-gramas 1–2`) + `LinearSVC` con calibración isotónica** (`Baseline SVM`).
       2. **Red Neuronal Recurrente Bidireccional (`BiLSTM Optimizado`)** con validación (`val.csv`) y *early stopping*.
       3. **Ensamble Híbrido (8 features)** que combina probabilidades calibradas del SVM y BiLSTM con señales heurísticas estructurales (URLs, IPs literales, urgencia financiera, extensiones riesgosas).
       4. **Métricas de evaluación** (Precision, Recall, F1-macro, ROC-AUC, FPR, IC 95% Bootstrap) y **latencia por percentiles** (`p50`/`p95`/`p99`).
     - **Prohibido mencionar** `BeautifulSoup`, `NLTK`, `lematización` o modelos que no se entrenaron.
- **Check rápido**: `0` duplicados en Cap. XII, orden A–Z verificado, DOIs activos y Cap. III alineado a `BLOQUE 2: SSOT-CAP3`.

---

## 3. Fase B — Integración Copy-Paste SSOT (Sáb 21 Nov, `22:00`)

> **Insumos que Flavio ya te entrega HOY (Jue 19 Nov)**:
> - Archivo **`reports/tf_chapters_ssot.md`** (7 Bloques `SSOT-*` redactados con cifras cerradas).
> - Carpeta **`figures/`** con las **8 figuras PNG vigentes** (ya limpiadas de las 3 figuras antiguas de octubre):
>   1. `class_distribution.png`
>   2. `top_ngrams_phishing.png`
>   3. `comparison_metrics.png`
>   4. `confusion_matrix_svm.png`
>   5. `confusion_matrix_bilstm.png`
>   6. `confusion_matrix_hybrid.png`
>   7. `roc_curve_comparison.png`
>   8. `roc_curve_svm.png`

### `J4` — Pegado SSOT de Capítulos IV, VI y VII + Inserción de las 8 Figuras PNG
- **Deadline**: **Sáb 21 Nov 2026, `22:00` (UTC-5)**
- **Ubicación**: Capítulos IV, VI y VII del Google Doc.
- **Pasos exactos**:
  1. **Capítulo IV (Datos y EDA)** ← copiar y pegar **`BLOQUE 3: SSOT-CAP4`** de `reports/tf_chapters_ssot.md`:
     - Incluye la cascada exacta 3A+3B (`24,407` limpios: `19,564` ham / `4,843` phishing-fraude; splits `17,083 / 3,659 / 3,665`; `0` solapamientos), auditoría de *near-duplicates* (`near_duplicate_audit.json`, sensibilidad `-0.13 pp`) y prosa fiel al código (cero BeautifulSoup/NLTK/lematización).
     - Insertar las **2 figuras EDA**: `class_distribution.png` y `top_ngrams_phishing.png`.
  2. **Capítulo VI (Desarrollo de Modelos)** ← copiar y pegar **`BLOQUE 4: SSOT-CAP6`**:
     - Incluye `6.1` Baseline SVM, `6.2` BiLSTM Optimizado, `6.3` Configuración Experimental completa (hiperparámetros, semilla, hardware, versiones) y `6.4` Ensamble Híbrido (8 features) seleccionado en `val.csv`.
  3. **Capítulo VII (Resultados y Evaluación)** ← copiar y pegar **`BLOQUE 5: SSOT-CAP7`**:
     - Incluye la tabla comparativa obligatoria **`Baseline SVM | BiLSTM Optimizado | Ensamble Híbrido 8f`** con **IC 95% Bootstrap (`n=1000`)**, umbrales explícitos (`0.50` y 3 bandas `0.35–0.75`), desglose por fuente, resultados en `eval_es_novafin.csv` (`60` correos), tabla de **latencia CPU uniforme** (`3` reps × `200` muestras = `600` mediciones, `batch=1`, `warmup=20`, longitudes `char`/`word`, `network_io_ms=0.0`: SVM `p50=4.37 ms`, BiLSTM `p50=3.52 ms`, Híbrido `p50=19.92 ms` / `p99=27.75 ms`), y el **Análisis de Errores real (FP/FN)**.
     - Insertar las **6 figuras de evaluación**: `comparison_metrics.png`, `confusion_matrix_svm.png`, `confusion_matrix_bilstm.png`, `confusion_matrix_hybrid.png`, `roc_curve_comparison.png` y `roc_curve_svm.png`.
- **Regla estricta**: No redondees ni edites ningún decimal de las tablas SSOT; solo aplica formato visual limpio de tabla y numeración de figuras en Google Docs.

---

### `J5` (Parte 1 — Fase B) — Resumen/Abstract, Cap. X y Purga Total `Ctrl+F`
- **Deadline Parte 1**: **Sáb 21 Nov 2026, `22:00` (UTC-5)**
- **Ubicación**: Preliminares (Resumen / Abstract) y Capítulo X (Conclusiones).
- **Pasos exactos**:
  1. Copiar y pegar **`BLOQUE 1: SSOT-RESUMEN-Y-CAP10`** de `reports/tf_chapters_ssot.md`:
     - Actualizar **Resumen (ES)** y **Abstract (EN)** completamente en **tiempo pasado / presente empírico** (cero `"se entrenarán"`, `"se evaluará"`, `"se implementará"`).
     - Pegar las **5 conclusiones 1:1** ligadas a `OE1–OE5` en el **Capítulo X** con sus cifras reales verificadas.
  2. **Barrido obligatorio de purga (`Ctrl+F` en todo el Google Doc)** — confirmar **`0` coincidencias** de:
     - `37,118` / `37.118` / `37118`
     - `37,117` / `37.117` / `37117`
     - `19,874` / `17,243` / `17,235`
     - `se entrenarán` / `se implementará` (en Resumen/Abstract/Cap. IV–X)
     - `BeautifulSoup` / `NLTK` / `lematización` / `metabólico`
     - `2.5.3.` duplicado / `Linh et al. (2026)` duplicado

---

## 4. Fase C — Cierre, Auditoría PDF y Entrega (Dom 22 Nov, `09:00–11:30`, `< 13:12 p.m.`)

### `J5` (Parte 2 — Fase C) — Export PDF Candidato (`09:00`), Correcciones y PDF Definitivo (`< 11:30`)
- **Deadline Parte 2**:
  - **Export PDF candidato**: **Dom 22 Nov 2026, `09:00` (UTC-5)**
  - **PDF definitivo re-exportado**: **Dom 22 Nov 2026, `< 11:30` (UTC-5)** *(Plazo máximo oficial: **13:12 p.m.**)*
- **Pasos exactos**:
  1. **`08:30–09:00`**: Confirmar que Javier cerró `V4` (Cap. VIII y Apéndice A), actualizar los Índices automáticos del Google Doc (Contenidos, Tablas, Figuras) y exportar el **PDF candidato** a las **`09:00`**, enviándolo inmediatamente a Flavio (para ejecutar `scripts/audit_pdf.py`) y a Javier (revisión cruzada `V5`).
  2. **`10:00–11:00`**: Aplicar en el Google Doc cualquier hallazgo reportado por `scripts/audit_pdf.py` o por la revisión cruzada de Javier (`V5`).
  3. **`11:00–11:30`**: Actualizar nuevamente los índices, re-exportar el **PDF definitivo antes de las `11:30`** y participar en el **ensayo oral cronometrado de 10 minutos** con Javier y Flavio (validando subida oficial antes de **`13:12 p.m.`**).
