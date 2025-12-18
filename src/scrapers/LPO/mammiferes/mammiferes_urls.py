import json
import requests
from bs4 import BeautifulSoup
from pathlib import Path
import time

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

BRONZE_PATH = Path("data/1_bronze/lpo/mammiferes")
BRONZE_PATH.mkdir(parents=True, exist_ok=True)

def get_mammiferes_urls(max_pages=5):
    all_urls = []

    base = (
        "https://www.lpo.fr/decouvrir-la-nature/conseils-biodiversite/"
        "conseils-biodiversite/conseils-biodiversite?"
        "Esp%C3%A8ce=Mammif%C3%A8res+terrestres&"
        "Th%C3%A9matique_Conseil=Fiche+esp%C3%A8ce"
    )

    for page in range(1, max_pages + 1):
        url = base + f"&page={page}"
        print(f"[LPO] Scraping page {page}")

        r = requests.get(url, headers=HEADERS)
        if r.status_code != 200:
            print("Erreur", r.status_code)
            break

        soup = BeautifulSoup(r.text, "html.parser")

        html_path = BRONZE_PATH / "pages" / "mammiferes"
        html_path.mkdir(parents=True, exist_ok=True)
        (html_path / f"page_{page}.html").write_text(r.text, encoding="utf-8")

        for a in soup.select("a"):
            href = a.get("href")
            if href and "fiches-especes" in href:
                if href.startswith("/"):
                    href = "https://www.lpo.fr" + href
                all_urls.append(href)

        time.sleep(1)

    return list(set(all_urls))


def run():
    urls = get_mammiferes_urls(max_pages=5)

    with open(BRONZE_PATH / "urls.json", "w", encoding="utf-8") as f:
        json.dump(urls, f, indent=2, ensure_ascii=False)

    print("URLs sauvegardées :", len(urls))
