# Tablero Maestro del Trabajo Final (TF) — Curso IA (38350)

> **Documento Rector de Coordinación y Control (Trabajo Final)**  
> **Asignatura**: 38350: Inteligencia Artificial · UTP San Juan de Lurigancho (Ciclo 2026-2)  
> **Docente**: Prof. Jimmy Johan Ramos Ruelas  
> **Caso de Estudio**: NovaFin Soluciones Financieras S.A.C.  
> **Corte de Realidad Verificado**: **Jueves 19 Nov 2026, 22:35 UTC-5** (~62 horas restantes)  
> **Plazo Máximo Inamovible**: **Domingo 22 Nov 2026, 13:12 (01:12 p.m. UTC-5)**

---

## 1. Estado Real Verificado Hoy (Jueves 19 Nov 2026, `22:35 UTC-5`)

### A. Repositorio Técnico de Flavio — **100% LISTO Y VERIFICADO HOY** (`FO-01` a `FO-09` + 5 Brechas de Double-Check Cerradas)
- **Corpus 3A+3B sin fuga**: **`24,407` correos limpios** (`19,564` ham / `4,843` phishing-fraude); splits estratificados **`17,083 / 3,659 / 3,665`**; **`0` solapamientos** entre particiones; auditoría de *near-duplicates* (`near_duplicate_audit.json`) comprobando sensibilidad de **`-0.13 pp`**.
- **3 Modelos reales entrenados y seleccionados en `val.csv`**: **`Baseline SVM`**, **`BiLSTM Optimizado`** y **`Ensamble Híbrido 8f`** + **IC 95% Bootstrap (`n=1000`)** + umbral explícito (`0.50` binario / `0.35–0.75` bandas ADR-002) + validación español NovaFin (`eval_es_novafin.csv`, `60` correos) + **Análisis de Errores real (FP/FN)**.
- **Latencia CPU uniforme** (`3` repeticiones × `200` muestras = `600` mediciones, `batch=1`, `warmup=20`, longitudes `char`/`word`, `network_io_ms=0.0`):
  - `Baseline SVM`: **`p50 = 4.37 ms`**
  - `BiLSTM Optimizado`: **`p50 = 3.52 ms`**
  - `Ensamble Híbrido 8f`: **`p50 = 19.92 ms`** (**`p99 = 27.75 ms`**)
- **MVP actualizado y probado**: `app/main.py` y `app/email_gateway.py` (`BODY.PEEK[]`, 3 motores, saneamiento HTML, guardrail contextual) con **`pytest tests/ -v`: `57 passed in 10.60s`**.
- **Paquete Copy-Paste SSOT YA LISTO HOY**:
  - **`reports/tf_chapters_ssot.md`** (7 Bloques `SSOT-*`: `BLOQUE 1: SSOT-RESUMEN-Y-CAP10` hasta `BLOQUE 7: SSOT-SLIDES`).
  - **8 figuras PNG vigentes** en `figures/` (ya limpiadas de las 3 figuras antiguas de octubre): `class_distribution.png`, `top_ngrams_phishing.png`, `comparison_metrics.png`, `confusion_matrix_svm.png`, `confusion_matrix_bilstm.png`, `confusion_matrix_hybrid.png`, `roc_curve_comparison.png`, `roc_curve_svm.png`.
- **Únicos 2 pendientes puntuales de Flavio**:
  1. **Sábado AM**: Tomar **2–3 capturas de pantalla** de `streamlit run app/main.py` en navegador y enviarlas a Javier (`V4`/`V5`).
  2. **Domingo `09:00`**: Ejecutar `scripts/audit_pdf.py` sobre el PDF candidato exportado por Julio (`J5`) y reportar hallazgos para re-export definitivo antes de `11:30`.

### B. Estado del Google Doc en Vivo (`sistema_inteligente_de_deteccion_de_phishing-utp`, `1DaS2Gv6-n6xX2a60KCEUhmxI0JFSQwqvbaLxoc2wWXg`)
- Sigue en estado **Avance 2**: **`5,012` palabras**, termina en `2.6.4`, conserva cifras obsoletas (`37,141 / 37,118 / 37,117`), verbos en futuro (`"se entrenarán"`), secciones `2.2–2.6` incrustadas en Cap. II con doble numeración `2.5.3.`, referencia duplicada `Linh et al. (2026)` y **sin Capítulos III–XII**.

---

## 2. Equipo y Regla Suprema de Trabajo No Bloqueante

| Integrante | Código UTP | Rol | Estado / Entorno | Archivo de Tareas |
| :--- | :---: | :--- | :--- | :--- |
| **Oré Chávez, Flavio Gonzalo** | `U22235570` | Líder Técnico & Arquitectura IA | **Repo 100% listo hoy (`19 Nov`)** · Pendiente solo: capturas MVP (Sáb AM) + `audit_pdf.py` (Dom `09:00`) | [`flavio-ore-tasks.md`](flavio-ore-tasks.md) |
| **Huaman Franco, Julio Cesar** | `U17214595` | Planteamiento, Estado del Arte, APA & Integración SSOT | Google Doc (Cap. I, II, III, IV, VI, VII, X, XII, Resumen y Export PDF) | [`julio-huaman-tasks.md`](julio-huaman-tasks.md) |
| **Zumaeta Cabello, Javier Enrique** | `U24238256` | Ética/Gobernanza, Arquitectura, MVP, Slides & Revisión Cruzada | Google Doc (Cap. V, VIII, IX, XI, Apéndice A) + Google Slides (1–10) + Guion 10 min | [`javier-zumaeta-tasks.md`](javier-zumaeta-tasks.md) |

> [!IMPORTANT]
> **PRINCIPIO DE EJECUCIÓN EN 3 FASES (VIE 20 – DOM 22 NOV, `13:12 p.m.`)**:
> - **Fase A — 100% Independiente (Vie 20 Nov, `23:59`)**: **CERO dependencia de Flavio.** Julio (`J1–J3`) y Javier (`V1–V3`) cierran toda la redacción documental no-empírica y la estructura de Slides directamente en Google Drive.
> - **Fase B — Integración Copy-Paste (Sáb 21 Nov, `22:00`)**: Dependencia puntual única (`reports/tf_chapters_ssot.md` + 8 PNGs **ya entregados hoy**, más 2–3 capturas MVP Sáb AM para Javier). Julio (`J4`, `J5` p1) y Javier (`V4`, `V5` p1) pegan bloques cerrados sin interpretar código.
> - **Fase C — Cierre, Auditoría y Subida (Dom 22 Nov, `09:00–11:30`, entrega `< 13:12 p.m.`)**: Export PDF (`09:00`), `audit_pdf.py` + revisión cruzada, re-export definitivo (`< 11:30`), ensayo de 10 min y subida oficial validada antes de **`13:12 p.m.`**.

---

## 3. Tablero Consolidado de los 2 Planes No Bloqueantes (`J1–J5` y `V1–V5`)

| Fase y Deadline (UTC-5) | Plan Julio (`J1`–`J5`) | Plan Javier (`V1`–`V5`) | Apoyo Flavio |
| :--- | :--- | :--- | :--- |
| **Fase A — 100% Independiente**<br>**Vie 20 Nov, `23:59`**<br>*(CERO dependencia)* | • **`J1`**: Cap. I (fuentes verificadas `1.3` Fortinet/Check Point/CNSD-PCM, `OE1–OE5` medibles, alcance/idioma honesto)<br>• **`J2`**: Cap. II limpio (sacar `2.2–2.6`, quitar doble `2.5.3.`, **Tabla 2.1 $\ge 8$ artículos 2021–2026 con DOIs** + diferenciación)<br>• **`J3`**: Cap. XII APA limpio (sin duplicado `Linh et al. (2026)`, orden A–Z, DOIs 1:1) + Cap. III solo tecnologías reales (guía `BLOQUE 2`) | • **`V1`**: Cap. IX completo (**6 dimensiones**: Sesgo, Privacidad/Ley 29733 acotada, Explicabilidad, Seguridad HTML/no-adjuntos, Uso responsable HITL, Gobernanza **6 ítems + RACI**)<br>• **`V2`**: Cap. V (flujos Offline vs Online, tecnologías, errores, alcance pasivo IMAP pull) + Cap. XI (Recomendaciones)<br>• **`V3`**: Estructura Google Slides (`1–10`) con placeholders + borrador guion oral 10 min | Paquete SSOT (`tf_chapters_ssot.md` + 8 PNGs) **ya compartido hoy (`19 Nov`)** |
| **Fase B — Integración Copy-Paste**<br>**Sáb 21 Nov, `22:00`** | • **`J4`**: Pegar `BLOQUE 3 (SSOT-CAP4)`, `BLOQUE 4 (SSOT-CAP6)` y `BLOQUE 5 (SSOT-CAP7)` + insertar las **8 figuras PNG** de `figures/`<br>• **`J5` (p1)**: Pegar `BLOQUE 1 (SSOT-RESUMEN-Y-CAP10)` en Resumen/Abstract y Cap. X + purga `Ctrl+F` (`37,118`, `19,874`, `17,243`, `se entrenarán`) | • **`V4`**: Pegar `BLOQUE 6 (SSOT-CAP8-Y-APENDICE)` en Cap. VIII y Apéndice A + insertar **2–3 capturas MVP**<br>• **`V5` (p1)**: Completar `Slides 4–10` con `BLOQUE 7 (SSOT-SLIDES)` + 8 PNGs + capturas MVP + cerrar guion 10 min | **Sábado AM**: tomar y enviar **2–3 capturas** de `streamlit run app/main.py` en navegador |
| **Fase C — Cierre y Subida**<br>**Dom 22 Nov, `09:00–11:30`**<br>*(Entrega oficial **`< 13:12 p.m.`**)* | • **`J5` (p2)**: Exportar PDF candidato **`09:00`**, aplicar correcciones de auditoría (`10:15–11:00`), re-exportar PDF definitivo **`< 11:30`** y ensayo 10 min | • **`V5` (p2)**: Revisión cruzada final (`09:30–10:15`) sobre PDF candidato (I–XII, índices, cifras), dirigir ensayo 10 min (`10:30–11:30`) y validar subida oficial **`< 13:12 p.m.`** | **Dom `09:00`**: correr `scripts/audit_pdf.py` sobre PDF candidato y participar en ensayo 10 min |

---

## 4. Mapa de Capítulos (`I–XII`, Apéndice y Slides) y Bloque SSOT Asignado

| Capítulo / Artefacto | Responsable | Fase | Insumo / Bloque SSOT | Tarea |
| :--- | :--- | :---: | :--- | :---: |
| **Resumen / Abstract** | Julio Huaman | Fase B | `BLOQUE 1: SSOT-RESUMEN-Y-CAP10` (pasado/presente) | `J5` |
| **Cap. I. Planteamiento** | Julio Huaman | Fase A | Fuentes oficiales `1.3` + `OE1–OE5` + alcance honesto | `J1` |
| **Cap. II. Estado del Arte** | Julio Huaman | Fase A | Limpieza `2.2–2.6`/doble `2.5.3.` + Tabla 2.1 ($\ge 8$ DOIs) | `J2` |
| **Cap. III. Fundamentos IA** | Julio Huaman | Fase A | `BLOQUE 2: SSOT-CAP3` (solo tecnologías usadas) | `J3` |
| **Cap. IV. Datos y EDA** | Julio Huaman | Fase B | `BLOQUE 3: SSOT-CAP4` + 2 PNGs EDA (`class_distribution`, `top_ngrams_phishing`) | `J4` |
| **Cap. V. Diseño Solución** | Javier Zumaeta | Fase A | Flujos Offline vs Online, IMAP pull pasivo, manejo de errores | `V2` |
| **Cap. VI. Desarrollo Modelos** | Julio Huaman | Fase B | `BLOQUE 4: SSOT-CAP6` (SVM, BiLSTM, Híbrido 8f en `val.csv`) | `J4` |
| **Cap. VII. Resultados** | Julio Huaman | Fase B | `BLOQUE 5: SSOT-CAP7` (IC 95%, latencia 3 reps, FP/FN) + 6 PNGs | `J4` |
| **Cap. VIII. MVP Funcional** | Javier Zumaeta | Fase B | `BLOQUE 6: SSOT-CAP8-Y-APENDICE` (`57 passed`) + 2–3 capturas MVP | `V4` |
| **Cap. IX. Ética y Gobernanza** | Javier Zumaeta | Fase A | 6 dimensiones exactas + Ley 29733 acotada + 6 ítems + RACI | `V1` |
| **Cap. X. Conclusiones** | Julio Huaman | Fase B | `BLOQUE 1: SSOT-RESUMEN-Y-CAP10` (5 conclusiones 1:1 a `OE1–OE5`) | `J5` |
| **Cap. XI. Recomendaciones** | Javier Zumaeta | Fase A | 5 recomendaciones técnicas acotadas | `V2` |
| **Cap. XII. Referencias APA** | Julio Huaman | Fase A | Sin duplicado `Linh et al. (2026)`, orden A–Z, DOIs 1:1 | `J3` |
| **Apéndice A (Reproducibilidad)** | Javier Zumaeta | Fase B | `BLOQUE 6: SSOT-CAP8-Y-APENDICE` | `V4` |
| **Google Slides (`1–10`) + Guion** | Javier Zumaeta | Fase A → B | Estructura `V3` → `BLOQUE 7: SSOT-SLIDES` + 8 PNGs + capturas | `V3`, `V5` |
| **PDF Final, Auditoría y Subida** | Todo el equipo | Fase C | Export `09:00` (`J5`) → `audit_pdf.py` (Flavio) + rev. cruzada (`V5`) → `< 13:12` | `J5`, `V5` |
