# Directorio de Almacenamiento de Datos (`data/`)

> **Módulo**: Repositorio de Corpus Crudo, Splits Estratificados y Benchmark Español  
> **Proyecto**: Sistema Inteligente de Detección de Phishing mediante NLP y Aprendizaje Profundo  
> **Asignatura**: 38350: Inteligencia Artificial — UTP SJL · Ciclo 2026-2  
> **Docente**: Prof. Jimmy Johan Ramos Ruelas  
> **Organización Caso de Estudio**: NovaFin Soluciones Financieras S.A.C.  
> **Equipo**: Flavio Oré (U22235570) · Julio Cesar Huaman Franco (U17214595) · Javier Enrique Zumaeta Cabello (U24238256)

---

## 1. Propósito del Directorio

Este directorio almacena localmente los cinco CSV crudos descargados de Zenodo, el corpus curado bajo la **Variante 3A + 3B + Ling**, el corpus bilingüe de entrenamiento (`novafin_es_train.csv`), las particiones estratificadas (`train.csv`, `val.csv`, `test.csv`) y el benchmark independiente en español contextualizado en NovaFin (`eval_es_novafin.csv`).

---

## 2. Inventario de Archivos del Directorio

| Archivo | Tamaño Aprox. | Filas | Contenido y Etiquetas (`label`) |
| :--- | :---: | :---: | :--- |
| `Nazario.csv` | ~7.45 MB | `1,565` | Corpus Nazario de phishing dirigido (`1,565` phishing `label=1`). |
| `Nigerian_Fraud.csv` | ~8.77 MB | `3,332` | Corpus Nigerian Fraud / 419 (`3,332` fraude `label=1`). |
| `SpamAssasin.csv` | ~14.19 MB | `5,809` | SpamAssassin (`4,091` ham `label=0`, `1,718` spam descartados en 3A). |
| `Enron.csv` | ~42.76 MB | `29,767` | Enron corporativo (`15,791` ham `label=0`, `13,976` spam descartados en 3A). |
| `Ling.csv` | ~8.90 MB | `2,859` | Ling-Spam (`2,401` ham `label=0` retenidos para romper sesgo lowercase, `458` spam descartados en 3A). |
| `phishing_dataset_clean.csv` | ~55.58 MB | **`26,808`** | Corpus Zenodo real limpio consolidado (`21,965` ham / `4,843` phishing-fraude). |
| `novafin_es_train.csv` | ~0.14 MB | **`400`** | Corpus bilingüe de entrenamiento (`200` ham / `200` phishing-BEC) inyectado solo en `train` (`320`) y `val` (`80`). |
| `train.csv` | ~40.10 MB | **`19,083`** | Split de entrenamiento (`15,534` ham / `3,549` phishing, incl. `320` ES). |
| `val.csv` | ~7.72 MB | **`4,099`** | Split de validación (`3,334` ham / `765` phishing, incl. `80` ES). |
| `test.csv` | ~7.89 MB | **`4,026`** | Split de prueba ciego 100% Zenodo real (`3,297` ham / `729` phishing, `0` sintéticos). |
| `eval_es_novafin.csv` | ~0.02 MB | **`60`** | Benchmark independiente en español NovaFin (`30` ham / `30` phishing-BEC). |

---

## 3. Política de Control de Versiones (.gitignore)

- Los CSV pesados (`Enron.csv`, `SpamAssasin.csv`, `Ling.csv`, `Nazario.csv`, `Nigerian_Fraud.csv`, `phishing_dataset_clean.csv`, `train.csv`, `val.csv`, `test.csv`) se excluyen en `.gitignore` y se reproducen automáticamente mediante los scripts CLI.
- `novafin_es_train.csv` y `eval_es_novafin.csv` son deterministas y se generan con `scripts/build_spanish_train_corpus.py` y `scripts/build_eval_es.py`.

---

## 4. Comandos de Descarga y Generación Reproducible

```powershell
# 1. Descargar las 5 fuentes oficiales desde Zenodo (DOI: 10.5281/zenodo.8339691)
.\.venv\Scripts\python.exe scripts\download_data.py

# 2. Generar el corpus bilingüe de entrenamiento ES (400 correos) y aplicar curaduría 3A+3B+Ling
.\.venv\Scripts\python.exe scripts\build_spanish_train_corpus.py
.\.venv\Scripts\python.exe scripts\prepare_dataset.py

# 3. Construir el benchmark independiente en español NovaFin (60 correos, 0 colisiones)
.\.venv\Scripts\python.exe scripts\build_eval_es.py
```

---

## 5. Referencias Cruzadas

- Ficha técnica completa: [Data Card](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/data/data-card.md).
- Esquemas y columnas: [Schema](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/data/schema.md).
- Pipelines reales: [Preprocessing Pipeline](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/data/preprocessing-pipeline.md).
