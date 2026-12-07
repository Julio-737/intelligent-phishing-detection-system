# Reportes de Gobernanza, Auditoría y Observaciones

> **Módulo**: Control de Calidad Académica, Auditoría Docente y Trazabilidad de Entregables  
> **Proyecto**: Sistema Inteligente de Detección de Phishing mediante NLP y Aprendizaje Profundo  
> **Asignatura**: 38350: Inteligencia Artificial — UTP SJL · Ciclo 2026-2  
> **Docente Titular**: Prof. Jimmy Johan Ramos Ruelas  
> **Organización Caso de Estudio**: NovaFin Soluciones Financieras S.A.C.  
> **Equipo**: Flavio Oré (U22235570) · Julio Cesar Huaman Franco (U17214595) · Javier Enrique Zumaeta Cabello (U24238256)

---

## 1. Propósito del Módulo

Este módulo registra la auditoría académica bajo la metodología **Receipt-Driven Development (RDD)**. Consigna el levantamiento histórico de las 21 observaciones del Avance 1 y enlaza hacia los reportes empíricos vigentes en `reports/`.

---

## 2. Índice de Documentos del Módulo

| Documento | Alcance y Contenido Principal | Responsable | Vínculo |
| :--- | :--- | :---: | :--- |
| **`avance1-observations.md`** | Registro histórico del levantamiento de las 21 observaciones del Avance 1 (conserva cifras de esa entrega previa como bitácora histórica). | Todo el equipo | [Ver Observaciones Avance 1 (Histórico)](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/reports/avance1-observations.md) |
| **`reports/comparison_table.md`** | Tabla comparativa oficial vigente generada dinámicamente desde `test.csv`, `latency_benchmark.json` y `eval_es_novafin.csv`. | Equipo | [Ver Tabla Comparativa SSOT](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/comparison_table.md) |
| **`reports/error_analysis.md`** | Análisis de falsos positivos y falsos negativos reales por fuente y escenario. | Equipo | [Ver Análisis de Errores](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/error_analysis.md) |

---

## 3. Criterios de Aceptación Cuantitativos Vigentes (`reports/model_comparison.json`)

| Métrica | Umbral Exigido | Baseline SVM | BiLSTM Optimizado | Híbrido 8f | Estado |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Recall (clase phishing)** | $\ge 88.0\%$ | `98.77%` | `97.81%` | **`99.04%`** | ✅ Superado |
| **False Positive Rate (FPR)** | $\le 12.0\%$ | **`0.17%`** | `0.58%` | `0.24%` | ✅ Superado |
| **F1-Score Macro** | $\ge 85.0\%$ | `99.40%` | `98.59%` | **`99.40%`** | ✅ Superado |
| **ROC-AUC** | $\ge 0.9200$ | `0.9989` | `0.9988` | **`0.9991`** | ✅ Superado |
| **Latencia CPU (`mean` / `p95`)** | $\le 150.0\text{ ms}$ | `5.17 / 8.84 ms` | **`4.02 / 6.00 ms`** | `20.23 / 23.05 ms` | ✅ Superado |
