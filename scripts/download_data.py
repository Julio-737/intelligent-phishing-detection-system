"""Script para descargar los sub-datasets del corpus Zenodo (Champa et al., 2024).

DOI: 10.5281/zenodo.8339691
Descarga:
  - Nazario.csv
  - SpamAssasin.csv
  - Enron.csv
  - Nigerian_Fraud.csv
en el directorio data/
"""

import os
import sys
import time
import urllib.error
import urllib.request
from typing import Dict, List

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

ZENODO_RECORD_ID = "8339691"

DATASETS: Dict[str, str] = {
    "Nazario.csv": f"https://zenodo.org/records/{ZENODO_RECORD_ID}/files/Nazario.csv?download=1",
    "SpamAssasin.csv": f"https://zenodo.org/records/{ZENODO_RECORD_ID}/files/SpamAssasin.csv?download=1",
    "Enron.csv": f"https://zenodo.org/records/{ZENODO_RECORD_ID}/files/Enron.csv?download=1",
    "Nigerian_Fraud.csv": f"https://zenodo.org/records/{ZENODO_RECORD_ID}/files/Nigerian_Fraud.csv?download=1",
    "Ling.csv": f"https://zenodo.org/records/{ZENODO_RECORD_ID}/files/Ling.csv?download=1",
}

USER_AGENT = "SentinelPhish-CorpusDownloader/1.0 (Academic Research; Python-urllib)"
MIN_VALID_SIZE_BYTES = 1024 * 100
CHUNK_SIZE_BYTES = 64 * 1024
MAX_RETRIES = 3


def _build_candidate_urls(filename: str, primary_url: str) -> List[str]:
    """Construye la lista ordenada de URLs oficiales de Zenodo (web y REST API)."""
    api_url = f"https://zenodo.org/api/records/{ZENODO_RECORD_ID}/files/{filename}/content"
    if primary_url == api_url:
        return [primary_url]
    return [primary_url, api_url]


def _stream_response_to_file(
    response: urllib.request.addinfourl,
    filename: str,
    target_path: str,
) -> None:
    """Escribe el stream HTTP al archivo destino mostrando progreso."""
    total_bytes = int(response.headers.get("Content-Length", 0))
    downloaded = 0

    with open(target_path, "wb") as out_file:
        while True:
            chunk = response.read(CHUNK_SIZE_BYTES)
            if not chunk:
                break
            out_file.write(chunk)
            downloaded += len(chunk)
            downloaded_mb = downloaded / (1024 * 1024)
            if total_bytes > 0:
                percent = (downloaded / total_bytes) * 100
                print(
                    f"\r  Descargando {filename}: {percent:.1f}% ({downloaded_mb:.2f} MB)",
                    end="",
                    flush=True,
                )
            else:
                print(f"\r  Descargando {filename}: {downloaded_mb:.2f} MB", end="", flush=True)


def _cleanup_partial_file(target_path: str) -> None:
    """Elimina un archivo parcial si falló la descarga."""
    if not os.path.exists(target_path):
        return
    try:
        os.remove(target_path)
    except OSError:
        return


def _attempt_single_download(filename: str, url: str, target_path: str) -> bool:
    """Ejecuta una descarga con reintentos sobre una URL específica."""
    request = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "*/*"},
    )

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            start_time = time.time()
            with urllib.request.urlopen(request, timeout=120) as response:
                _stream_response_to_file(response, filename, target_path)
            elapsed = time.time() - start_time
            file_size_mb = os.path.getsize(target_path) / (1024 * 1024)
            print(f"\n[OK] {filename} completado: {file_size_mb:.2f} MB en {elapsed:.1f}s.")
            return True
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ConnectionResetError) as error:
            print(f"\n[ERROR] Intento {attempt}/{MAX_RETRIES} falló para {filename} ({url}): {error}")
            _cleanup_partial_file(target_path)
            if attempt < MAX_RETRIES:
                time.sleep(2 * attempt)

    return False


def download_file(filename: str, url: str, target_dir: str) -> bool:
    """Descarga un archivo individual desde Zenodo con fallback a la API REST oficial."""
    if not filename or not url:
        raise ValueError("filename y url no pueden estar vacíos.")

    os.makedirs(target_dir, exist_ok=True)
    target_path = os.path.join(target_dir, filename)

    if os.path.exists(target_path) and os.path.getsize(target_path) > MIN_VALID_SIZE_BYTES:
        size_mb = os.path.getsize(target_path) / (1024 * 1024)
        print(f"[SKIP] {filename} ya existe ({size_mb:.2f} MB). Saltando descarga.")
        return True

    for candidate_url in _build_candidate_urls(filename, url):
        print(f"[DESCARGANDO] {filename} desde {candidate_url}...")
        if _attempt_single_download(filename, candidate_url, target_path):
            return True

    print(f"[FALLO DEFINITIVO] No se pudo descargar {filename}.")
    return False


def main() -> None:
    """Punto de entrada para descargar todos los sub-datasets configurados."""
    print("=" * 60)
    print("Iniciando descarga de datasets desde Zenodo (DOI: 10.5281/zenodo.8339691)")
    print(f"Directorio de destino: {DATA_DIR}")
    print("=" * 60)

    all_succeeded = all(
        download_file(filename, url, DATA_DIR)
        for filename, url in DATASETS.items()
    )

    if not all_succeeded:
        print("\n[ERROR] Hubo fallas al descargar uno o más sub-datasets.")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("Todos los sub-datasets se descargaron correctamente.")
    for filename in DATASETS:
        file_path = os.path.join(DATA_DIR, filename)
        size_mb = os.path.getsize(file_path) / (1024 * 1024) if os.path.exists(file_path) else 0.0
        print(f"  - {filename}: {size_mb:.2f} MB")
    print("=" * 60)
    sys.exit(0)


if __name__ == "__main__":
    main()
