# Guía de Configuración del Entorno Local (Windows)

---

## Prerrequisitos

- Python `3.10+` (verificado con Python `3.12.6` en Windows 11, CPU local `CUDA=False`)
- Git instalado
- ~500 MB de espacio libre en disco para los CSV crudos/limpios, dependencias y modelos entrenados

---

## Paso 1: Navegar al Directorio del Proyecto

```powershell
cd C:\gon-sudo\nexus\coursework\2026-2-final-term\ia
```

---

## Paso 2: Crear y Activar el Entorno Virtual

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Verificar activación: el prompt mostrará `(.venv)`.

---

## Paso 3: Instalar Dependencias

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Paquetes declarados en `requirements.txt`:

```text
scikit-learn>=1.3.0
pandas>=2.0.0
numpy>=1.24.0
joblib>=1.3.0
matplotlib>=3.7.0
seaborn>=0.12.0
streamlit>=1.28.0
torch
python-pptx>=1.0.2
fpdf2>=2.9.0
pytest>=8.0.0
pypdf>=4.0.0
```

*(Nota: el pipeline real implementado en `scripts/` y `app/` no utiliza `NLTK` ni `BeautifulSoup`; `transformers` queda excluido de la instalación base CPU-only según `ADR-003`).*

---

## Paso 4: Descargar Datasets de Zenodo (`DOI: 10.5281/zenodo.8339691`)

Ejecutar el descargador automático oficial (descarga `Nazario.csv`, `SpamAssasin.csv`, `Enron.csv`, `Nigerian_Fraud.csv` y `Ling.csv` en `data/`):

```powershell
.\.venv\Scripts\python.exe scripts\download_data.py
```

---

## Paso 5: Preparar Corpus 3A+3B+Ling, Corpus ES y Benchmark Español

```powershell
# Genera data/novafin_es_train.csv (400 correos bilingües de entrenamiento)
.\.venv\Scripts\python.exe scripts\build_spanish_train_corpus.py

# Genera phishing_dataset_clean.csv (26,808 reales), train.csv (19,083), val.csv (4,099), test.csv (4,026) y dataset_audit.json
.\.venv\Scripts\python.exe scripts\prepare_dataset.py

# Genera data/eval_es_novafin.csv (60 correos en español sin colisiones)
.\.venv\Scripts\python.exe scripts\build_eval_es.py
```

---

## Paso 6: Verificar Suite de Pruebas

```powershell
.\.venv\Scripts\python.exe -m pytest tests\ -v
```
