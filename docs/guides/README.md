# Guías Operativas y Procedimientos del Equipo

> **Módulo**: Manuales de Operación, Configuración, Entrenamiento, MVP y Defensa Oral  
> **Proyecto**: Sistema Inteligente de Detección de Phishing mediante NLP y Aprendizaje Profundo  
> **Asignatura**: 38350: Inteligencia Artificial — UTP SJL · Ciclo 2026-2  
> **Docente**: Prof. Jimmy Johan Ramos Ruelas  
> **Organización Caso de Estudio**: NovaFin Soluciones Financieras S.A.C.  
> **Equipo**: Flavio Oré (U22235570) · Julio Cesar Huaman Franco (U17214595) · Javier Enrique Zumaeta Cabello (U24238256)

---

## 1. Propósito del Módulo

Este directorio centraliza las instrucciones reproducibles para configurar el entorno `.venv`, descargar y curar el corpus 3A+3B+Ling+ES, entrenar los tres modelos en CPU local, correr las pruebas `pytest` (`75 passed`), levantar el prototipo Streamlit y preparar la sustentación oral del Trabajo Final.

---

## 2. Índice de Guías Operativas

| Guía | Alcance Operativo | Responsable | Vínculo |
| :--- | :--- | :---: | :--- |
| **`setup.md`** | Configuración de Python 3.12+, `.venv`, `requirements.txt` y descarga de los 5 CSV Zenodo mediante `download_data.py`. | Javier Zumaeta | [Ver Guía de Setup](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/guides/setup.md) |
| **`training.md`** | Pipeline reproducible completo: `build_spanish_train_corpus.py`, `prepare_dataset.py`, `build_eval_es.py`, `train_baseline.py`, `train_bilstm.py`, `train_hybrid.py`, `benchmark_latency.py` y `evaluate_models.py`. | Flavio Oré | [Ver Guía de Entrenamiento](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/guides/training.md) |
| **`running-mvp.md`** | Ejecución del MVP (`app/main.py`) con sus 3 motores, pruebas automatizadas `pytest tests/ -v` (`75 passed`) y resolución de problemas. | Javier Zumaeta | [Ver Guía del MVP](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/guides/running-mvp.md) |
| **`oral-defense-study-guide.md`** | Guía de estudio para defensa oral sincronizada con los 7 Números de Oro, 3A+3B+Ling, BiLSTM v2, Híbrido 10f, `eval_es_novafin.csv`, costos PMI (`9.7`) y cronograma (`9.8`). | Todo el equipo | [Ver Guía de Defensa](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/guides/oral-defense-study-guide.md) |
| **`live-demo-playbook.md`** | Guion copiar/pegar para demostración en vivo Streamlit (`7` casos verificados sobre Híbrido 10f) y pitch de `30 s` sobre Costos, ROI y Cronograma PMI. | Todo el equipo | [Ver Guion Demo en Vivo](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/guides/live-demo-playbook.md) |
| **`Guia_Estudio_y_Sustentacion_SentinelPhish.pdf`** | Versión PDF integral y autosuficiente (A4 Portrait, 20 páginas, 9 figuras comentadas, glosario y 15 Q&A) generada por `scripts/build_study_guide_pdf.py --verify`. | Todo el equipo | [Ver Manual PDF](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/Guia_Estudio_y_Sustentacion_SentinelPhish.pdf) |

---

## 3. Flujo Rápido de Comandos Reales

```powershell
cd C:\gon-sudo\nexus\coursework\2026-2-final-term\ia
.\.venv\Scripts\python.exe scripts\download_data.py
.\.venv\Scripts\python.exe scripts\build_spanish_train_corpus.py
.\.venv\Scripts\python.exe scripts\prepare_dataset.py
.\.venv\Scripts\python.exe scripts\build_eval_es.py
.\.venv\Scripts\python.exe scripts\train_baseline.py
.\.venv\Scripts\python.exe scripts\train_bilstm.py
.\.venv\Scripts\python.exe scripts\train_hybrid.py
.\.venv\Scripts\python.exe scripts\benchmark_latency.py
.\.venv\Scripts\python.exe scripts\evaluate_models.py
.\.venv\Scripts\python.exe -m pytest tests\ -v
.\.venv\Scripts\python.exe -m streamlit run app\main.py
```
