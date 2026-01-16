import requests
from bs4 import BeautifulSoup
import csv
import time

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}
BASE_SEARCH_URL = (
    "https://www.gbif.org/species/search"
    "?rank=SPECIES&status=ACCEPTED&offset={offset}"
)

START_OFFSET = 0  # tu pourras remettre 9980 après les tests

HEADERS = {
    # Important : certains sites renvoient une page vide ou un captcha sans User-Agent
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/129.0.0.0 Safari/537.36"
    )
}


def get_species_urls(offset: int):
    """Récupère les URLs d'espèces sur une page de résultats."""
    url = BASE_SEARCH_URL.format(offset=offset)
    print("[PAGE]", url)

    resp = requests.get(url, headers=HEADERS, timeout=20)
    print("  Status HTTP :", resp.status_code)

    # Debug : on sauvegarde la page pour que tu puisses l’ouvrir dans ton navigateur
    debug_file = f"debug_search_{offset}.html"
    with open(debug_file, "w", encoding="utf-8") as f:
        f.write(resp.text)
    print(f"  → HTML sauvegardé dans {debug_file}")

    soup = BeautifulSoup(resp.text, "html.parser")

    urls = []

    # Tous les liens qui pointent vers /species/...
    for a in soup.select("a[href*='/species/']"):
        href = a.get("href") or ""
        if not href:
            continue

        # Normalisation en URL absolue
        if href.startswith("/"):
            href = "https://www.gbif.org" + href

        # On filtre comme dans ton script Selenium
        if "/species/search" in href:
            continue
        if "occurrence" in href:
            continue

        text = (a.get_text() or "").strip()
        if len(text.split()) < 1:
            continue

        if href not in urls:
            urls.append(href)

    print("  →", len(urls), "liens d'espèces trouvés")
    return urls


def get_species_details(url: str):
    """Récupère le nom scientifique, la famille et le genre depuis la fiche espèce."""
    print("  → espèce:", url)
    resp = requests.get(url, headers=HEADERS, timeout=20)
    print("    Status HTTP fiche :", resp.status_code)

    soup = BeautifulSoup(resp.text, "html.parser")

    # Nom scientifique (le <h1>)
    h1 = soup.find("h1")
    if not h1:
        return None
    name = h1.get_text(strip=True)

    # Essai pour trouver la famille et le genre dans le tableau de classification
    family = None
    genus = None

    # On essaie plusieurs libellés au cas où la page soit en français ou en anglais
    family_labels = {"Family", "Famille"}
    genus_labels = {"Genus", "Genre"}

    # On regarde tous les éléments texte qui pourraient contenir ces libellés
    for tag in soup.find_all(["span", "dt", "th"]):
        txt = (tag.get_text() or "").strip()
        if txt in family_labels:
            link = tag.find_next("a")
            if link:
                family = link.get_text(strip=True)
        if txt in genus_labels:
            link = tag.find_next("a")
            if link:
                genus = link.get_text(strip=True)

    return {
        "name": name,
        "family": family,
        "genus": genus,
        "url": url,
    }


if __name__ == "__main__":
    rows = []

    # On teste d'abord UNE page
    for page in range(1):  # 1 page = 20 espèces max
        offset = START_OFFSET + page * 20
        species_urls = get_species_urls(offset)

        if not species_urls:
            print("Aucune URL d'espèce trouvée sur cette page, on arrête.")
            break

        for u in species_urls:
            data = get_species_details(u)
            if data:
                print(
                    "     ",
                    data["name"],
                    "| Famille:", data["family"],
                    "| Genre:", data["genus"],
                )
                rows.append(data)
                time.sleep(1)  # petite pause par politesse

    # Écriture CSV
    with open("gbif_species_simple.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "family", "genus", "url"])
        writer.writeheader()
        writer.writerows(rows)

    print("Fini, espèces récupérées :", len(rows))
