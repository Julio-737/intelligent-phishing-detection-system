# Gestión de Costos (Enfoque PMI), ROI y Cronograma del Proyecto (Secciones 9.7 y 9.8)

> **Correspondencia en Informe Final**: Capítulo IX (`CAPÍTULO IX. ÉTICA Y GOBERNANZA DE IA`), **Sección 9.7 (`9.7.1`–`9.7.5`, Tablas `9.2`–`9.6`)** y **Sección 9.8 (Tablas `9.7`–`9.8`)**  
> **Organización Caso de Estudio**: NovaFin Soluciones Financieras S.A.C. (45 colaboradores)  
> **Documentos Relacionados**: [`docs/architecture/system-overview.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/architecture/system-overview.md) · [`docs/guides/live-demo-playbook.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/guides/live-demo-playbook.md) · [`project-rubric.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/project-rubric.md)

---

> [!IMPORTANT]
> **Nota Metodológica de Transparencia (MVP Real frente a Piloto Empresarial)**:
>
> **NovaFin Soluciones Financieras S.A.C.** es un caso de estudio con razón social ficticia. Para explicar los números con total claridad y sin exageraciones, se separan dos niveles distintos:
> 1. **Gasto real del prototipo académico (`S/ 0.00`)**: Todo el sistema actual (`app/main.py`, `app/triage_engine.py`, `app/email_gateway.py` y `scripts/`) se construyó con herramientas de código abierto ejecutadas en computadora local, usando conjuntos de datos públicos (Zenodo, Champa et al., 2024). No hubo pago de licencias, APIs externas ni servidores GPU en la nube.
> 2. **Presupuesto referencial de despliegue piloto en NovaFin (12 y 24 meses)**: Las tablas financieras expresadas en soles (`S/`) estiman cuánto costaría llevar este sistema a una operación real de **45 colaboradores** procesando unos **480,000 correos al año**, integrándolo al correo corporativo y cumpliendo la Ley N.° 29733.

---

## 9.7.1 Personal y Valorización del Desarrollo (Tabla 9.2)

Aunque el prototipo académico tuvo un **desembolso directo de `S/ 0.00`**, el esfuerzo real de ingeniería dedicado por los tres integrantes durante el desarrollo equivale a **`280 horas`** de trabajo técnico especializado:

| Rol en el Proyecto | Responsabilidad Principal | Horas Invertidas | Tarifa Referencial (`S//h`) | Valorización Equivalente (`S/`) |
| :--- | :--- | :---: | :---: | :---: |
| **Líder Técnico e IA** | Arquitectura, modelos SVM/BiLSTM v2/Híbrido 10f, latencia y documentación | `110 h` | `S/ 60` | **`S/ 6,600`** |
| **Ingeniero de Datos y Evaluación** | Curaduría 3A+3B+Ling, corpus ES, splits sin fuga, eval ES y análisis de errores | `90 h` | `S/ 50` | **`S/ 4,500`** |
| **Desarrollador MVP y Seguridad** | Aplicación Streamlit, gateway IMAP pasivo, 75 pruebas y gobierno RACI | `80 h` | `S/ 45` | **`S/ 3,600`** |
| **Total Valorización del Equipo** | **Esfuerzo académico certificado en disco** (`S/ 0.00` pagados) | **`280 h`** | **Promedio `S/ 52.50`** | **`S/ 14,700`** |

---

## 9.7.2 Costo Comparativo por Modelo en Operación (Tabla 9.3, `480,000 correos/año`)

Para elegir el motor predeterminado del sistema, no solo evaluamos calidad predictiva, sino también el costo anual austero de mantenerlo funcionando en NovaFin frente a una solución comercial en la nube:

| Modelo / Alternativa Evaluada | Tiempo de Entrenamiento | Costo Anual Estimado (`S//año`) | Costo por 10,000 Correos (`S/`) | Recall en `test.csv` | Latencia Media CPU | Decisión Técnica |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Baseline (`LinearSVC` Calibrado)** | `21.26 s` | `S/ 11,500` | `S/ 240` | `99.31%` | `3.98 ms` | Cota base más económica |
| **BiLSTM v2 (`PyTorch` CPU)** | `622.57 s` | `S/ 13,000` | `S/ 271` | `97.81%` | `3.94 ms` | Motor neuronal más veloz |
| **Ensamble Híbrido 10f (`Elegido`)** | `81.77 s` | **`S/ 13,500`** | **`S/ 281`** | **`99.31%` (`99.45%` a `0.42`)** | **`35.41 ms`** | **Mejor balance costo, ROC-AUC y ES** |
| **DistilBERT en nube GPU / SaaS externo** | N/A *(cloud)* | `S/ 25,500 a S/ 39,500` | `S/ 531 a S/ 823` | N/D local | Dependiente de red | Descartado en piloto CPU (`ADR-003`) |

- **Ahorro directo por ejecución local en CPU**: Operar el **Ensamble Híbrido 10f** localmente (`S/ 13,500/año`) frente a contratar inferencia en la nube con GPU o servicios externos (`S/ 25,500 a S/ 39,500/año`) genera un **ahorro anual de `S/ 12,000 a S/ 26,000`**, manteniendo toda la información confidencial de NovaFin dentro de su red local.

---

## 9.7.3 Presupuesto Austero del Piloto Productivo en NovaFin (Tabla 9.4)

El presupuesto separa la inversión única inicial (**CAPEX**, solo Año 1) del gasto recurrente de operación (**OPEX**, Año 1 y Año 2), incorporando reservas de seguridad según el estándar PMI (`PMI, 2017; 2021`):

| Rubro / Partida Presupuestaria | Detalle del Gasto | Año 1 (`S/`) | Año 2 (`S/`) | Total 24 Meses (`S/`) |
| :--- | :--- | :---: | :---: | :---: |
| **Inversión Inicial (`CAPEX`)** | **Total Inversión Única Austera** | **`18,000`** | **`0`** | **`18,000`** |
| Infraestructura y hardware CPU local | Equipo dedicado o máquina virtual local exclusiva para inferencia y bitácoras | `6,500` | `0` | `6,500` |
| Configuración de correo, seguridad y capacitación | Integración M365/SMTP + SPF/DKIM/DMARC, corpus ES inicial y talleres a 45 usuarios | `10,500` | `0` | `10,500` |
| Auditoría inicial y DPIA (Ley N.° 29733) | Evaluación de impacto en privacidad, cláusulas laborales y registro ANPD | `1,000` | `0` | `1,000` |
| **Gasto Operativo Anual (`OPEX`)** | **Total Operación Recurrente (`Híbrido 10f`)** | **`13,500`** | **`13,500`** | **`27,000`** |
| Energía eléctrica y copias de respaldo | Operación continua local (`S/ 150/mes`) | `1,800` | `1,800` | `3,600` |
| Monitoreo de drift y reentrenamiento | Calibración y reentrenamiento trimestral (`6 h/mes × S/ 85/h`) | `6,120` | `6,120` | `12,240` |
| Revisión humana de alertas Medio y Alto | Atención operativa de alertas en SOC (`5 h/mes × S/ 65/h`) | `3,900` | `3,900` | `7,800` |
| Auditoría anual de seguridad y privacidad | Revisión externa de cumplimiento Ley N.° 29733 en trimestre 4 | `1,680` | `1,680` | `3,360` |
| **Subtotal Directo (`CAPEX + OPEX`)** | Suma sin reservas | **`31,500`** | **`13,500`** | **`45,000`** |
| **Reserva de Contingencia (`10%`)** | Para ajustes técnicos previstos (`S/ 1,800` inversión + `S/ 1,350` operación en Año 1) | **`3,150`** | **`1,350`** | **`4,500`** |
| **Presupuesto Base Total** | **Línea base operativa (`CAPEX` + `OPEX` + contingencia)** | **`34,650`** | **`14,850`** | **`49,500`** |
| **Reserva de Gestión (`5%`)** | Fondo extraordinario controlado por `Operaciones NovaFin` *(redondeo al sol: `S/ 1,733` + `S/ 743`; `5%` de `49,500` = `2,475`)* | **`1,733`** | **`743`** | **`2,475`** |
| **Presupuesto Máximo Autorizado** | **Tope total aprobado (Base + Gestión)** | **`36,383`** | **`15,593`** | **`51,975`** |

---

## 9.7.4 Viabilidad Financiera y Retorno Realista (Tabla 9.5)

Para comprobar que la inversión se justifica de forma realista y sin supuestos inflados, comparamos el **Presupuesto Base Total** (`S/ 34,650` en Año 1 y `S/ 49,500` en 24 meses) contra dos fuentes verificables de beneficio: **fraudes por suplantación evitados** y **horas ahorradas al área de TI**:

| Indicador de Viabilidad | Escenario Conservador *(0.75 inc/año × S/ 50k × 65%)* | Escenario Base *(Esperado: 1.0 inc/año × S/ 65k × 75%)* |
| :--- | :---: | :---: |
| **Beneficio Bruto Anual** | **`S/ 32,175`** | **`S/ 59,670`** |
| Desglose de beneficios anuales | `S/ 24,375` fraudes + `S/ 7,800` ahorro TI (`10 h/mes × S/ 65`) | **`S/ 48,750` fraudes + `S/ 10,920` ahorro TI (`14 h/mes × S/ 65`)** |
| **Beneficio Neto Año 1 (`12 meses`)** | `-S/ 2,475` | **`+S/ 25,020`** |
| **ROI Año 1 (`12 meses`)** | `-7.14%` | **`+72.21%`** |
| **Tiempo de Recuperación (*Payback*)** | `13.7 meses` | **`5.3 meses`** |
| **Beneficio Neto Acumulado (`24 meses`)** | **`+S/ 14,850`** | **`+S/ 69,840`** |
| **ROI Acumulado (`24 meses`)** | **`+30.00%`** | **`+141.09%`** |
| **Retorno Total por cada Sol Invertido (`24m`)** | **`S/ 1.30`** | **`S/ 2.41`** |

- **Punto de equilibrio del Año 1**: Descontando los `S/ 10,920` anuales de ahorro operativo en TI del escenario base, basta evitar **`S/ 23,730`** en pérdidas por fraude durante el primer año para cubrir por completo los `S/ 34,650` del Presupuesto Base. Incluso bajo supuestos conservadores (`0.75` incidentes/año y `65%` de eficacia preventiva), el proyecto recupera su inversión inicial poco después del mes 13 y alcanza un retorno acumulado de **`+30.00%`** (`S/ 1.30` por cada sol invertido) a los 24 meses.

---

## 9.7.5 Controles Simples de Costos PMI (EVM) y Matriz RACI (Tabla 9.6)

El control del gasto durante la operación se apoya en cuatro reglas simples y auditables, alineadas con las cinco columnas oficiales de la **Tabla 9.1 (Matriz RACI)**, donde **`Operaciones NovaFin`** asume las atribuciones de Administración y Gerencia:

| Actividad de Gobernanza (Tabla 9.1, Fila 6) | Responsable del Modelo | Responsable de Datos | Seguridad TI / SOC | Cumplimiento / Legal | Operaciones NovaFin |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Control presupuestario (EVM) y gestión de reservas** | **C** | **I** | **R** | **C** | **A** |

| # | Regla Práctica de Control PMI | Criterio o Umbral de Activación | Responsables RACI (`Tabla 9.1`) | Acción Concreta ante Desvío |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Revisión mensual gasto real vs. planificado** | Desviación de gasto mayor a **`+10%`** respecto al plan del mes | **`Seguridad TI / SOC` (`R`)** reporta a **`Operaciones NovaFin` (`A`)** | Justificar causa, congelar gastos no críticos y reajustar horas de soporte |
| **2** | **Separación estricta de reservas (`10%` vs. `5%`)** | Contingencia (`10%`) para cambios técnicos previstos; Gestión (`5%`) solo imprevistos | **`Operaciones NovaFin` (`A`)** previa consulta a **`Responsable del Modelo` (`C`)** | Acta breve de aprobación antes de liberar fondos de la Reserva de Gestión |
| **3** | **Vínculo calidad del modelo vs. horas humanas** | Mantener **`FPR <= 12%`** y **`Recall >= 88%`** en producción | **`Responsable del Modelo` (`C`)** + **`Seguridad TI / SOC` (`R`)** | Recalibrar umbrales o reentrenar si las alertas falsas elevan las `5 h/mes` de revisión |
| **4** | **Cierre trimestral de hitos y auditoría anual** | Verificación al cierre de cada trimestre y auditoría integral en trimestre 4 | **`Cumplimiento / Legal` (`C`)** e informe al **`Responsable de Datos` (`I`)** | Validar cumplimiento Ley N.° 29733, borrado seguro de registros y cierre contable |

---

## 9.8 Cronograma PMI de Desarrollo y Despliegue Piloto

### Tabla 9.7: Cronograma de Desarrollo del Proyecto (`16 Semanas` en `5 Fases PMI`)

| Fase PMI | Actividades Entregables Reales del Proyecto | Ventana Temporal | Responsable Principal | Evidencia Verificada en Disco |
| :--- | :--- | :---: | :--- | :--- |
| **1. Inicio** | Definición del caso NovaFin (`18.5%` vulnerabilidad), objetivos OE1–OE5 y acta de alcance | Semanas `1–2` | Equipo completo | Cap. I del informe y `README.md` |
| **2. Planificación** | Revisión estado del arte (8 estudios), decisiones `ADR-001` a `ADR-003`, ética y presupuesto PMI | Semanas `3–4` | Líder Técnico e IA | `docs/adr/`, `cost-management-pmi.md` |
| **3. Ejecución** | Curaduría `3A+3B+Ling` (`26,808` Zenodo + `400` ES), `SVM`, `BiLSTM v2` e `Híbrido 10f`, y MVP Streamlit + `BODY.PEEK[]` | Semanas `5–11` | Todo el equipo por rol | `scripts/`, `models/`, `app/` |
| **4. Monitoreo y Control** | Benchmark uniforme CPU (`N=600`), evaluación ES (`6.67%` FPR, `100%` Rec), ablación 10f y `75 passed` en `pytest` | Semanas `12–14` | Ing. Datos + Dev MVP | `reports/*.json`, `tests/` |
| **5. Cierre** | Auditoría PDF (`audit_pdf.py`), presentación ejecutiva (`15` láminas), guía PDF y guion de demo en vivo | Semanas `15–16` | Líder Técnico + Equipo | `.pptx`, manual `.pdf`, `live-demo-playbook.md` |

### Tabla 9.8: Cronograma de Despliegue Piloto en NovaFin (`12 Semanas / 3 Meses`, Alineado a `CAPEX S/ 18,000`)

| Etapa Piloto | Hitos Operativos en NovaFin (`45 colaboradores`) | Semanas | Partida CAPEX Cubierta (`S/`) | Responsable RACI (`Tabla 9.1`) |
| :--- | :--- | :---: | :---: | :--- |
| **Mes 1: Infraestructura, Hardware y DPIA** | Aprovisionamiento de servidor local CPU/VM, evaluación de impacto en privacidad (DPIA) y registro Ley N.° 29733 | Semanas `1–4` | **`S/ 7,500`** (`S/ 6,500` Infra + `S/ 1,000` Auditoría/DPIA) | **`Seguridad TI / SOC` (`R`)** + **`Cumplimiento / Legal` (`C`)** |
| **Mes 2: Configuración de Correo y Datos ES** | Integración de conector corporativo M365/SMTP + SPF/DKIM/DMARC, enmascaramiento PII y ajuste de corpus local ES | Semanas `5–9` | **`S/ 9,000`** (`Configuración e Integración`) | **`Responsable de Datos` (`R/C`)** + **`Responsable del Modelo` (`C`)** |
| **Mes 3: Capacitación y Marcha Blanca** | Talleres prácticos para los `45` colaboradores, simulación controlada en bandeja y puesta en producción aprobada | Semanas `10–12` | **`S/ 1,500`** (`Capacitación 45 usuarios`) | **`Operaciones NovaFin` (`A`)** + **`Seguridad TI / SOC` (`R`)** |
| **Total CAPEX Ejecutado** | **Piloto operativo en producción bajo control mensual PMI** | **`12 Semanas`** | **`S/ 18,000`** | **Gobierno completo `Tabla 9.1`** |

---

## Referencias Metodológicas (Normas APA 7.ª Edición)

- Project Management Institute [PMI]. (2017). *A guide to the project management body of knowledge (PMBOK guide)* (6.ª ed.). Project Management Institute.
- Project Management Institute [PMI]. (2021). *A guide to the project management body of knowledge (PMBOK guide) and the standard for project management* (7.ª ed.). Project Management Institute.
