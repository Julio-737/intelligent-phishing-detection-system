# ADR-001: Selección del Corpus de Entrenamiento

**Estado**: Aceptado (Evolución a **Variante 3A+3B** y adenda **CPU-only** en [ADR-003](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/adr/ADR-003-model-selection.md))  
**Fecha**: 2026-10-07  
**Autor**: Flavio Oré  
**Revisores**: Julio Huaman, Javier Zumaeta  

> [!NOTE]
> **Nota de Estado Vigente (Sincronización SSOT 2026-12-05)**: Este ADR conserva la justificación histórica original de la selección de Zenodo frente a Kaggle. En la ejecución final verificada en [`reports/dataset_audit.json`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/reports/dataset_audit.json) y [`docs/data/data-card.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/data/data-card.md), el corpus evolucionó a la curaduría **Variante 3A + 3B + Ling + ES** (descartando spam comercial de Enron/SpamAssassin/Ling, conservando el ham de `Ling.csv` y combinando `Nigerian_Fraud.csv`, resultando en **`26,808` correos Zenodo reales limpios**: `21,965` ham / `4,843` phishing-fraude, más `400` correos ES de entrenamiento en `train`/`val`, divididos en **`19,083 / 4,099 / 4,026`** con `test.csv` 100% Zenodo real) más el benchmark independiente en español `data/eval_es_novafin.csv` (`60` correos). Asimismo, según la adenda CPU-only de [ADR-003](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/adr/ADR-003-model-selection.md), la ejecución certificada en CPU local utiliza `TF-IDF + LinearSVC Calibrado`, `PyTorch BiLSTM v2 Optimizado` y `Ensamble Híbrido Anti-Sesgo 10f` (dejando `DistilBERT` como extensión futura opcional en GPU).

---

## Contexto

El proyecto requiere un corpus de correos electrónicos etiquetados binariamente (phishing/legítimo) para entrenar y evaluar los modelos de clasificación. El corpus debe tener respaldo académico suficiente para ser citado en el Trabajo Final de la UTP y debe ser descargable públicamente sin costo.

Se evaluaron dos opciones principales.

---

## Opciones Consideradas

### Opción A: Kaggle Phishing Email Detection Dataset

- **Fuente**: kaggle.com/datasets/naserabdullahalam/phishing-email-dataset
- **Volumen**: ~18,650 correos
- **Licencia**: CC BY 4.0
- **Respaldo académico**: Ninguno. Publicado por usuario anónimo sin paper asociado.
- **Metodología de curación**: No documentada.

### Opción B: Phishing Email Curated Datasets (Champa et al., 2024) — Zenodo

- **Fuente**: <https://zenodo.org/records/8339691> (DOI: 10.5281/zenodo.8339691)
- **Volumen**: 11 sub-datasets curados, periodos 1995-2022, cientos de miles de correos
- **Licencia**: Open Access (Zenodo)
- **Respaldo académico**: Dos papers IEEE (ISDFS 2024 e ICMI 2024)
- **Metodología de curación**: Documentada en los papers publicados.
- **Sub-datasets estándar de la industria**: Enron, Nazario, SpamAssassin, CEAS, TREC

---

## Decisión

Se adopta la **Opción B**: Phishing Email Curated Datasets (Champa et al., 2024), utilizando los sub-datasets **Nazario.csv**, **SpamAssasin.csv** y **Enron.csv**.

---

## Justificación

1. **Citabilidad académica**: Dos papers IEEE permiten una cita APA formal, satisfaciendo el requisito de fuentes verificables del TF.
2. **Reconocimiento en el campo**: Enron, Nazario y SpamAssassin son benchmarks estándar referenciados directamente en varios de los 12 artículos del Estado del Arte del proyecto.
3. **Curación documentada**: El proceso de limpieza, normalización y etiquetado está descrito en los papers, eliminando incertidumbre sobre la calidad del corpus.
4. **Volumen suficiente**: Los 3 sub-datasets seleccionados suman ~50k-70k correos, suficiente para fine-tuning de DistilBERT sin requerir los 449 MB completos.

---

## Consecuencias

**Positivas**:

- Corpus citeable con DOI y respaldo IEEE.
- Trazabilidad completa de la procedencia de los datos.
- Consistencia con la literatura del Estado del Arte.

**Negativas / Limitaciones conocidas**:

- Correos predominantemente en inglés (periodo 1999-2007). Puede no reflejar phishing moderno en español.
- Los sub-datasets Nazario contienen solo phishing, no ham, por lo que deben combinarse con Enron y SpamAssassin para obtener un corpus balanceado.
- La "antigüedad de dominios" (atributo mencionado en el documento del proyecto) no puede derivarse del texto. Esta limitación está documentada en `data/data-card.md`.

---

## Cita Requerida

```
Champa, A. I., Rabbi, M. F., & Zibran, M. F. (2024). Curated datasets and feature analysis
for phishing email detection with machine learning. En 3rd IEEE International Conference
on Computing and Machine Intelligence (ICMI) (pp. 1–7). IEEE.
https://doi.org/10.5281/zenodo.8339691
```
