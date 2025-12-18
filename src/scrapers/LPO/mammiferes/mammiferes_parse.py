import json
import requests
from bs4 import BeautifulSoup
from pathlib import Path

BASE_PATH = Path("data/1_bronze/lpo/mammiferes")
FICHES_PATH = BASE_PATH / "fiches" / "mammiferes"
IMAGES_PATH = BASE_PATH / "images" / "mammiferes"
IMAGES_PATH.mkdir(parents=True, exist_ok=True)

LABEL_MAP = {
    "Nom anglais": "nom_en",
    "Nom scientifique": "nom_scientifique",
    "Famille": "famille",
    "Taille": "taille",
    "Poids": "poids",
    "Longévité": "longevite",
    "Mâle et femelle": "male_femelle",
    "Juvénile": "juvenile",
    "Voix": "voix",
}

def extract_info(html_path):
    soup = BeautifulSoup(
        html_path.read_text(encoding="utf-8"),
        "html.parser"
    )

    data = {
        "nom_fr": soup.find("h1").get_text(strip=True),
        "source": "LPO"
    }

    # Initialisation des champs
    for field in LABEL_MAP.values():
        data[field] = None

    # 🔥 Extraction depuis les <li>
    for li in soup.find_all("li"):
        text = li.get_text(" ", strip=True)

        if ":" not in text:
            continue

        label, value = text.split(":", 1)
        label = label.strip()
        value = value.strip()

        if label in LABEL_MAP:
            data[LABEL_MAP[label]] = value

    # 🖼️ Image principale (structure LPO confirmée)
    img_url = None
    for img in soup.find_all("img"):
        src = img.get("src")
        if not src:
            continue

        if "/var/site/storage/images/" in src:
            img_url = src
            break

    if img_url and img_url.startswith("/"):
        img_url = "https://www.lpo.fr" + img_url

    data["image_url"] = img_url

    return data


def download_image(url, slug):
    if not url:
        return None

    ext = url.split(".")[-1].split("?")[0]
    path = IMAGES_PATH / f"{slug}.{ext}"

    if path.exists():
        return str(path)

    r = requests.get(url, timeout=10)
    if r.status_code == 200:
        path.write_bytes(r.content)
        return str(path)

    return None


def run():
    data = []

    for html in FICHES_PATH.glob("*.html"):
        slug = html.stem
        info = extract_info(html)

        info["image_path"] = download_image(
            info.get("image_url"),
            slug
        )

        data.append(info)

    (BASE_PATH / "especes.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print("✔ especes.json généré :", len(data))
