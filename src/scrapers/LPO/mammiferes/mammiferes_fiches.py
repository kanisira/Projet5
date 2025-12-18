import json
import requests
import time
from pathlib import Path

HEADERS = {"User-Agent": "Mozilla/5.0"}

BASE_PATH = Path("data/1_bronze/lpo/mammiferes")
FICHES_PATH = BASE_PATH / "fiches" / "mammiferes"
FICHES_PATH.mkdir(parents=True, exist_ok=True)

def run():
    # Cherche `urls.json` dans plusieurs emplacements courants pour tolérer
    # des variations de structure de dossiers.
    candidates = [
        BASE_PATH / "urls.json",
        Path("data/1_bronze/lpo/mammiferes/pages/mammiferes") / "urls.json",
    ]

    urls = None
    for c in candidates:
        if c.exists():
            urls = json.loads(c.read_text(encoding="utf-8"))
            break

    if urls is None:
        tried = ", ".join(str(p) for p in candidates)
        raise FileNotFoundError(
            f"Aucun fichier urls.json trouvé. Chemins testés: {tried}"
        )

    for url in urls:
        slug = url.rstrip("/").split("/")[-1]
        file_path = FICHES_PATH / f"{slug}.html"

        if file_path.exists():
            continue

        r = requests.get(url, headers=HEADERS)
        if r.status_code == 200:
            file_path.write_text(r.text, encoding="utf-8")
            print("✔ fiche", slug)
        else:
            print("✖ erreur", r.status_code, url)

        time.sleep(1)
