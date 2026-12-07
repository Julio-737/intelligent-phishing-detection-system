# Plan de Ejecución Arquitectura, Gobernanza, MVP y Exposición — Javier Zumaeta (`V1` a `V5`)

> **Responsable**: Zumaeta Cabello, Javier Enrique (`U24238256` · `u24238256@utp.edu.pe`)  
> **Rol**: Ética y Gobernanza (Cap. IX), Diseño de Solución (Cap. V), Recomendaciones (Cap. XI), Integración MVP/Apéndice (Cap. VIII), Google Slides y Revisión Cruzada  
> **Documento Compartido**: Google Doc `sistema_inteligente_de_deteccion_de_phishing-utp` (`1DaS2Gv6-n6xX2a60KCEUhmxI0JFSQwqvbaLxoc2wWXg`) + Google Slides del equipo  
> **Corte de Realidad**: **Jueves 19 Nov 2026, 22:35 UTC-5** (~62 horas restantes)  
> **Plazo Máximo Inamovible**: **Domingo 22 Nov 2026, 13:12 (01:12 p.m. UTC-5)**

---

> [!IMPORTANT]
> **PLAN NO BLOQUEANTE (VIE 20 – DOM 22 NOV): EL REPOSITORIO TÉCNICO YA ESTÁ 100% LISTO HOY**  
> 1. **Fase A — 100% Independiente (Vie 20 Nov, `23:59` — CERO dependencia de Flavio)**: Redactas directamente en el Google Doc los Capítulos **IX, V y XI**, y armas la estructura de **Google Slides (Slides 1–10)** + borrador de guion oral de 10 min (`V1`, `V2`, `V3`). Hoy el Google Doc sigue en estado Avance 2 (`5,012` palabras, termina en `2.6.4`, sin Cap. III–XII).  
> 2. **Fase B — Integración Copy-Paste (Sáb 21 Nov, `22:00` — dependencia puntual única)**: Flavio ya cerró el repositorio al 100% y te comparte **hoy mismo** **`reports/tf_chapters_ssot.md`** (con `BLOQUE 6: SSOT-CAP8-Y-APENDICE` y `BLOQUE 7: SSOT-SLIDES`) + las **8 figuras PNG vigentes** de `figures/`. Su único pendiente puntual para ti son **2–3 capturas de pantalla de `streamlit run app/main.py` en navegador** que entregará el **Sábado AM**. Con eso cierras `V4` y la parte 1 de `V5`.  
> 3. **Fase C — Cierre, Revisión Cruzada y Subida (Dom 22 Nov, `09:30–11:30`, entrega oficial `< 13:12 p.m.`)**: Auditas el PDF candidato de Julio (`09:00`), coordinas el ensayo cronometrado de 10 min y validas la subida oficial antes de **`13:12 p.m.`**.  
> 4. **Regla de Rigor**: Prohibido atribuir al prototipo capacidades inexistentes (como intercepción SMTP/MTA pre-entrega o cumplimiento pleno en producción de la Ley N° 29733).

---

## 1. Tablero Cronológico por Fases (`V1` a `V5`)

| ID | Fase | Fecha y Hora Límite (UTC-5) | Entorno / Capítulos | Acción Principal | Dependencia |
| :---: | :---: | :--- | :--- | :--- | :---: |
| **`V1`** | **Fase A** | **Vie 20 Nov 2026, `23:59`** | Google Doc: **Cap. IX** (Completo) | Redactar Ética y Gobernanza cubriendo las **6 dimensiones exactas** de la guía + **6 ítems de Gobernanza** + **Matriz RACI** | **CERO dependencia** |
| **`V2`** | **Fase A** | **Vie 20 Nov 2026, `23:59`** | Google Doc: **Cap. V** y **Cap. XI** | Redactar Cap. V (dos flujos Offline vs Online, tecnologías, formatos, manejo de errores, alcance pasivo IMAP pull) y Cap. XI (Recomendaciones) | **CERO dependencia** |
| **`V3`** | **Fase A** | **Vie 20 Nov 2026, `23:59`** | **Google Slides (1–10)** + Guion Oral | Armar estructura de Slides 1–10 con textos base no-empíricos y placeholders `[PEGAR SSOT]` + borrador de guion oral de 10 min | **CERO dependencia** |
| **`V4`** | **Fase B** | **Sáb 21 Nov 2026, `22:00`** | Google Doc: **Cap. VIII** y **Apéndice A** | Pegar `BLOQUE 6: SSOT-CAP8-Y-APENDICE` de `reports/tf_chapters_ssot.md` e insertar las **2–3 capturas del MVP** entregadas por Flavio (Sáb AM) | `tf_chapters_ssot.md` *(HOY)* + 2–3 capturas MVP *(Sáb AM)* |
| **`V5`** | **Fase B + C** | **Sáb 21 Nov, `22:00`** *(Slides 4–10)*<br>**Dom 22 Nov, `09:30–11:30`** *(Aud. + Ensayo)*<br>**Dom 22 Nov, `< 13:12`** *(Subida)* | **Slides 4–10** + Revisión Cruzada PDF + Entrega | Completar Slides 4–10 con `BLOQUE 7: SSOT-SLIDES` + 8 PNGs + capturas MVP; revisión cruzada final (I–XII, índices, cifras) con PDF de Julio, ensayo 10 min y subida `< 13:12` | `tf_chapters_ssot.md` + 8 PNGs *(HOY)* + capturas MVP *(Sáb AM)* + PDF `J5` *(Dom `09:00`)* |

---

## 2. Fase A — 100% Independiente (Vie 20 Nov, `23:59` — CERO Dependencia)

### `V1` — Capítulo IX Completo: Ética y Gobernanza de IA
- **Deadline**: **Vie 20 Nov 2026, `23:59` (UTC-5)**
- **Ubicación**: Capítulo IX del Google Doc *(ausente en Avance 2; crear íntegro con las 6 dimensiones obligatorias de la guía)*.
- **Contenido obligatorio (6 subcapítulos exactos)**:
  1. **`9.1` Sesgo**:
     - **Sesgo de fuente y remediación**: Explicar que el Avance 2 mezclaba spam comercial de Enron y SpamAssassin en la clase positiva (`label=1`). En el corpus final (`24,407` correos limpios: `19,564` ham / `4,843` phishing-fraude) se descartó el spam comercial y se conservó phishing/fraude puro (`Nazario` + `Nigerian_Fraud`/Zenodo), evaluando métricas desagregadas por fuente en Cap. VII para transparentar el sesgo remanente entre estilos.
     - **Sesgo temporal e idiomático**: El entrenamiento usa correos históricos en inglés, mientras NovaFin opera en español peruano (MYPE/factoring); se mitiga parcialmente mediante evaluación controlada en español (`eval_es_novafin.csv`, `60` correos) y el guardrail contextual.
     - **Sesgo de longitud**: Correos transaccionales muy breves en español sin indicadores de compromiso (IoCs) pueden disparar falsos positivos sin la capa de resguardo contextual.
  2. **`9.2` Privacidad (Ley N° 29733 acotada sin sobreafirmaciones)**:
     - El prototipo entrena exclusivamente con benchmarks históricos públicos sin datos reales ni PII de clientes de NovaFin.
     - **Brecha explícita**: Declarar que el prototipo **NO constituye cumplimiento productivo pleno de la Ley N° 29733** (Ley de Protección de Datos Personales del Perú). Un paso a producción requeriría base legal y consentimiento laboral, Evaluación de Impacto (DPIA), anonimización/enmascaramiento de PII (DNI, cuentas/CCI, montos), cifrado en tránsito y reposo, política de retención mínima e inscripción del banco de datos ante la ANPD.
  3. **`9.3` Explicabilidad (XAI)**:
     - La interfaz local expone al analista no solo el score probabilístico, sino también las **señales heurísticas e IoCs detectados** (URLs externas, IPs literales, términos de urgencia financiera, extensiones riesgosas) y el contraste entre motores (`Baseline SVM`, `BiLSTM Optimizado`, `Ensamble Híbrido 8f`), apoyando el criterio humano sin sustituir un peritaje forense.
  4. **`9.4` Seguridad**:
     - Salvaguardas implementadas y de diseño: **sanitización de HTML** (remoción de `<script>`, `<style>` y etiquetas peligrosas antes de renderizar en pantalla, previniendo XSS), política estricta de **no ejecución ni apertura de adjuntos binarios** (solo inspección de metadatos/extensiones), lectura pasiva `IMAP SSL` con **`BODY.PEEK[]`** (sin alterar el flag `\Seen` del buzón) y manejo de credenciales exclusivamente en memoria de sesión (nunca persistidas en repositorio ni disco).
  5. **`9.5` Uso Responsable (*Human-in-the-Loop*)**:
     - El sistema opera como apoyo a la decisión mediante 3 bandas de riesgo (`ADR-002`): **Bajo (`<0.35`)**, **Medio / Revisión (`0.35–0.75`)** y **Alto (`>=0.75`)**. Se prohíbe el bloqueo automático irreversible de operaciones financieras o sanciones disciplinarias sin validación humana en bandas Media y Alta.
  6. **`9.6` Gobernanza (6 Ítems Exactos de la Guía + Matriz RACI)**:
     - Incluir exactamente estos **6 puntos explícitos**:
       1. **Responsable del modelo**: Analista ML / Líder Técnico IA (versionado de modelos, calibración de umbrales `0.50` / `0.35–0.75`, validación en `val.csv` y pruebas de regresión `pytest`).
       2. **Responsable de datos**: Ingeniería de Datos / Seguridad de la Información (curaduría sin spam, deduplicación sin fuga, control de calidad de muestras en español y resguardo de privacidad).
       3. **Frecuencia de evaluación**: Auditoría trimestral formal sobre muestra etiquetada actualizada y revisión mensual rápida de métricas operativas.
       4. **Monitoreo**: Seguimiento mensual de *data drift* y *concept drift* (distribución por banda Bajo/Medio/Alto, tasa de falsos positivos en dominios legítimos como SUNAT/CAVALI y falsos negativos reportados).
       5. **Reentrenamiento**: Cadencia programada **trimestral** más disparo extraordinario (*event-driven*) si el Recall cae por debajo de `88%` o la tasa de falsos positivos (FPR) supera `12%` en revisión muestral.
       6. **Gestión de incidentes**: Escalamiento inmediato al Oficial de Seguridad TI / SOC ante un falso negativo confirmado (aislamiento de remitente, actualización de reglas IoC e incorporación al corpus de ajuste) y liberación/cuarentena reversible ante falsos positivos en correos de factoring.
     - Cerrar con **Tabla Matriz RACI** (filas: Curación de datos, Monitoreo de drift, Aprobación de reentrenamiento/umbrales, Revisión de alertas Alto Riesgo, Gestión de incidentes; columnas: Responsable del Modelo, Responsable de Datos, Seguridad TI / SOC, Cumplimiento / Legal, Operaciones NovaFin).
- **Check rápido**: `9.1` a `9.6` completos, los 6 ítems literales de Gobernanza presentes y Matriz RACI incluida.

---

### `V2` — Capítulo V (Diseño de la Solución) y Capítulo XI (Recomendaciones)
- **Deadline**: **Vie 20 Nov 2026, `23:59` (UTC-5)**
- **Ubicación**: Capítulo V y Capítulo XI del Google Doc.
- **Pasos exactos**:
  1. **Capítulo V (Diseño de la Solución)**:
     - **Separación explícita en dos flujos** (incluir diagrama de bloques claro + explicación):
       - **Flujo Offline (Entrenamiento, Validación y Calibración)**: Ingesta Zenodo → curaduría 3A+3B sin spam comercial → deduplicación normalizada pre-split (`24,407` limpios, `0` solapamientos) + auditoría de *near-duplicates* → split estratificado 70/15/15 (`17,083 / 3,659 / 3,665`) → entrenamiento y calibración en `val.csv` de `Baseline SVM`, `BiLSTM Optimizado` y `Ensamble Híbrido 8f` → evaluación en `test.csv` y `eval_es_novafin.csv` → serialización de artefactos (`models/`).
       - **Flujo Online (Inferencia Interactiva Local en CPU)**: Ingreso manual de correo o **consulta pull pasiva vía `IMAP SSL` (puerto 993, comando `BODY.PEEK[]`)** → saneamiento HTML y validación de entrada → extracción de 8 señales/probabilidades (motores serializados + `extract_heuristics`) → aplicación de guardrail contextual para textos en español sin IoCs → clasificación en 3 bandas `ADR-002` (`<0.35`, `0.35–0.75`, `>=0.75`) → visualización explicativa en Streamlit.
     - **Tecnologías y Formatos**: Python, `scikit-learn` (TF-IDF, LinearSVC + calibración isotónica), PyTorch (`BiLSTM`), `joblib` / `.pt` para serialización, CSV/JSON para reportes auditables, Streamlit para interfaz local e `imaplib` (SSL) para lectura pasiva.
     - **Manejo de Errores y Degradación Controlada**: Captura controlada de *timeouts* o fallos de autenticación IMAP SSL sin exponer credenciales ni bloquear el análisis manual; validación de entradas vacías o corruptas antes de inferencia; activación auditable del guardrail contextual ante correos legítimos breves en español sin IoCs.
     - **Alcance Real del IMAP Pull**: Precisar explícitamente que el módulo `email_gateway.py` realiza **lectura pull pasiva** sobre el buzón (`INBOX`) sin modificar el estado `\Seen`, y **NO** realiza intercepción ni bloqueo SMTP/MTA pre-entrega.
  2. **Capítulo XI (Recomendaciones)**:
     - Redactar **5 recomendaciones técnicas acotadas** derivadas de las limitaciones reales del prototipo:
       1. Construir progresivamente un **corpus nativo etiquetado en español financiero peruano** (correos anonimizados de NovaFin/MYPEs).
       2. Evolucionar de lectura pull pasiva (`IMAP`) a integración en **pasarela SMTP/MTA o complemento nativo Microsoft 365 / Google Workspace**.
       3. Implementar **monitoreo automatizado de *drift* MLOps** sobre distribución de bandas y recalibración periódica de umbrales.
       4. Incorporar **análisis dinámico en sandbox para adjuntos y resolución de URLs acortadas/redirecciones**.
       5. Ejecutar **DPIA y adecuación jurídica integral a la Ley N° 29733** previo a cualquier despliegue productivo.
- **Check rápido**: Offline vs Online nítidos, alcance pasivo `IMAP BODY.PEEK[]` explícito, manejo de errores documentado y 5 recomendaciones técnicas cerradas.

---

### `V3` — Estructura de Google Slides (`Slides 1–10`) + Borrador de Guion Oral (10 Minutos)
- **Deadline**: **Vie 20 Nov 2026, `23:59` (UTC-5)**
- **Ubicación**: Presentación en Google Slides del equipo + documento de guion oral.
- **Pasos exactos**:
  1. **Construir la estructura de `Slides 1–10`** (diseño limpio, poco texto, alta legibilidad):
     - **Slide 1 (Portada)**: Título TF, UTP SJL, Curso 38350, Caso NovaFin S.A.C., Docente Prof. Jimmy Ramos, Integrantes (Flavio Oré, Julio Huaman, Javier Zumaeta).
     - **Slide 2 (Problemática y Objetivos)**: Escenario interno `18.5%` NovaFin + cifras verificadas de Cap. `1.3` (`J1`) + mapa visual `OE1–OE5`.
     - **Slide 3 (Estado del Arte)**: Síntesis visual de Tabla 2.1 ($\ge 8$ estudios, `J2`) + 3 puntos de diferenciación.
     - **Slide 4 (Curaduría sin Fuga 3A+3B)**: Esquema 3A+3B + placeholder **`[PEGAR BLOQUE 7 SSOT + class_distribution.png]`**.
     - **Slide 5 (Arquitectura Offline vs Online + ADR-002)**: Diagrama limpio de `V2` (3 bandas + guardrail + IMAP pull pasivo).
     - **Slide 6 (Modelos Entrenados y Ensamble Híbrido 8f)**: Esquema de los 3 modelos + placeholder **`[PEGAR BLOQUE 7 SSOT: Config experimental]`**.
     - **Slide 7 (Resultados Comparativos, Latencia CPU y Análisis de Errores)**: Placeholders **`[PEGAR BLOQUE 7 SSOT: Tabla 3 modelos IC 95% + Latencia CPU + eval_es_novafin + FP/FN + comparison_metrics.png / roc_curve_comparison.png]`** *(puedes dividir en 7A y 7B si mejora la legibilidad)*.
     - **Slide 8 (MVP Funcional Local)**: Flujo `BODY.PEEK[]` + saneamiento HTML + placeholder **`[PEGAR BLOQUE 7 SSOT: 57 passed pytest + 2–3 capturas MVP]`**.
     - **Slide 9 (Ética, Privacidad y Gobernanza)**: Resumen visual de `V1` (6 dimensiones, Ley 29733 acotada, 6 ítems Gobernanza + RACI).
     - **Slide 10 (5 Conclusiones 1:1 y Recomendaciones)**: Estructura 1:1 a `OE1–OE5` con **`[PEGAR BLOQUE 7 SSOT]`** + 5 recomendaciones de `V2`.
  2. **Borrador de Guion Oral Cronometrado (10:00 minutos exactos)**:
     - **Javier (`00:00 – 03:00`, 3:00 min)**: Problemática NovaFin (`18.5%`), Arquitectura Offline vs Online, 3 Bandas/Guardrail y Ética & Gobernanza (Ley 29733 acotada + 6 ítems/RACI).
     - **Julio (`03:00 – 06:30`, 3:30 min)**: Estado del Arte (Tabla 2.1), Curaduría 3A+3B sin fuga (`24,407` limpios), Resultados comparativos de los 3 modelos con IC 95%, `eval_es_novafin.csv` y Análisis de Errores.
     - **Flavio (`06:30 – 10:00`, 3:30 min)**: Ensamble Híbrido 8f en `val.csv`, Latencia CPU uniforme (`p50/p95/p99`), MVP funcional (`BODY.PEEK[]`, `57 passed`) y 5 Conclusiones 1:1.
- **Check rápido**: Slides 1–10 maquetadas con textos no-empíricos listos y guion cronometrado a `10:00` min.

---

## 3. Fase B — Integración Copy-Paste SSOT (Sáb 21 Nov, `22:00`)

> **Insumos**:
> - **`reports/tf_chapters_ssot.md`** (`BLOQUE 6: SSOT-CAP8-Y-APENDICE` y `BLOQUE 7: SSOT-SLIDES`) + **8 figuras PNG vigentes** en `figures/` → **YA LISTOS Y COMPARTIDOS HOY (Jue 19 Nov)**.
> - **2–3 capturas de pantalla de `streamlit run app/main.py` en navegador** → **entregadas por Flavio el Sábado AM**.

### `V4` — Pegado SSOT de Capítulo VIII (MVP) y Apéndice A + Capturas del MVP
- **Deadline**: **Sáb 21 Nov 2026, `22:00` (UTC-5)**
- **Ubicación**: Capítulo VIII y Apéndice A del Google Doc.
- **Pasos exactos**:
  1. Copiar y pegar íntegramente **`BLOQUE 6: SSOT-CAP8-Y-APENDICE`** de `reports/tf_chapters_ssot.md` en:
     - **Capítulo VIII (Aplicación Funcional — MVP)**: documentación real de `app/main.py` (3 motores seleccionables, guardrail contextual, saneamiento HTML), `app/email_gateway.py` (lectura pasiva `IMAP SSL` con `BODY.PEEK[]`) y evidencia de pruebas automatizadas (`pytest tests/ -v`: **`57 passed in 10.60s`**).
     - **Apéndice A (Reproducibilidad y Manifiesto de Artefactos)**: versiones, semilla, hardware, comandos de ejecución y manifiesto de artefactos.
  2. Insertar las **2–3 capturas de pantalla del MVP** (entregadas por Flavio el Sábado AM) en Cap. VIII con numeración y pies de figura consistentes.
  3. Verificar rápidamente Cap. V (`V2`) y Cap. IX (`V1`) para asegurar que los nombres exactos de los 3 modelos (`Baseline SVM`, `BiLSTM Optimizado`, `Ensamble Híbrido 8f`) coincidan 100% con el SSOT.

---

### `V5` (Parte 1 — Fase B) — Completar `Slides 4–10` con `BLOQUE 7: SSOT-SLIDES` + Figuras + Capturas
- **Deadline Parte 1**: **Sáb 21 Nov 2026, `22:00` (UTC-5)**
- **Pasos exactos**:
  1. Reemplazar el 100% de los placeholders `[PEGAR ...]` en **`Slides 4–10`** usando **`BLOQUE 7: SSOT-SLIDES`** de `reports/tf_chapters_ssot.md`.
  2. Insertar las figuras PNG relevantes de las **8 figuras vigentes** en `figures/` (`class_distribution.png`, `comparison_metrics.png`, `roc_curve_comparison.png`, matrices de confusión según espacio) y las **2–3 capturas del MVP** en Slide 8.
  3. Confirmar **`0` cifras antiguas de Avance 2** en las Slides y ajustar el guion oral de 10 minutos con las cifras definitivas.

---

## 4. Fase C — Revisión Cruzada, Ensayo y Subida Oficial (Dom 22 Nov, `09:30–11:30`, `< 13:12 p.m.`)

### `V5` (Parte 2 — Fase C) — Revisión Cruzada del PDF, Ensayo de 10 Minutos y Subida Oficial
- **Deadline Parte 2**:
  - **Revisión cruzada + Ensayo**: **Dom 22 Nov 2026, `09:30–11:30` (UTC-5)**
  - **Subida oficial validada**: **antes de las `13:12 p.m.` (Dom 22 Nov 2026, UTC-5)**
- **Pasos exactos**:
  1. **`09:30–10:15` (Revisión Cruzada Final con el PDF de Julio)**:
     - Revisar el PDF candidato exportado por Julio a las `09:00` (`J5`) verificando:
       - Numeración continua **Cap. I–XII** (sin `2.2–2.6` dentro de Cap. II ni doble `2.5.3.`).
       - Índices automáticos (Contenidos, Tablas, Figuras) con páginas correctas.
       - Cifras 100% idénticas entre Resumen, Cap. IV, VI, VII, X, Slides y `reports/tf_chapters_ssot.md`.
       - Cero menciones residuales (`37,118`, `19,874`, `17,243`, `"se entrenarán"`, `Linh et al. (2026)` duplicado).
     - Consolidar observaciones con la salida de `scripts/audit_pdf.py` de Flavio y pasarlas a Julio antes de las `10:15` para su re-export definitivo (`< 11:30`).
  2. **`10:30–11:30` (Ensayo Cronometrado de 10 Minutos)**:
     - Dirigir el ensayo completo con Julio y Flavio verificando que los 3 bloques cierren en `<= 10:00` min.
  3. **`11:30–13:00` (Subida Oficial `< 13:12 p.m.`)**:
     - Confirmar la carga del **PDF definitivo** y de las **Google Slides** en la plataforma oficial de UTP, descargando el archivo subido para validar integridad **antes de las `13:12 p.m.`**.
