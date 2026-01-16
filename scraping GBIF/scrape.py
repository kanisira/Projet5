from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
import csv
import time

BASE_SEARCH_URL = (
    "https://www.gbif.org/species/search"
    "?rank=SPECIES&status=ACCEPTED&offset={offset}"
)

START_OFFSET = 9980  # <-- TON OFFSET DEMANDÉ

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))

def get_species_urls(offset: int):
    """Récupère les URLs d'espèces sur une page de résultats."""
    url = BASE_SEARCH_URL.format(offset=offset)
    print("[PAGE]", url)
    driver.get(url)

    time.sleep(6)  # temps JS

    links = driver.find_elements(By.XPATH, "//a[contains(@href, '/species/')]")

    urls = []
    for a in links:
        href = a.get_attribute("href") or ""
        if not href:
            continue

        if "/species/search" in href:
            continue
        if "occurrence" in href:
            continue

        text = (a.text or "").strip()

        if len(text.split()) < 1:
            continue

        if href not in urls:
            urls.append(href)

    print("  →", len(urls), "liens d'espèces trouvés")
    return urls


def get_species_details(url: str):
    print("  → espèce:", url)
    driver.get(url)
    time.sleep(3)

    try:
        name = driver.find_element(By.CSS_SELECTOR, "h1").text.strip()
    except:
        return None

    try:
        family = driver.find_element(
            By.XPATH, "//span[text()='Famille']/following-sibling::a"
        ).text.strip()
    except:
        family = None

    try:
        genus = driver.find_element(
            By.XPATH, "//span[text()='Genre']/following-sibling::a"
        ).text.strip()
    except:
        genus = None

    return {
        "name": name,
        "family": family,
        "genus": genus,
        "url": url,
    }


if __name__ == "__main__":
    rows = []

    for page in range(1):  # 1 page = 20 espèces max
        offset = START_OFFSET + page * 20
        species_urls = get_species_urls(offset)

        if not species_urls:
            break

        for u in species_urls:
            data = get_species_details(u)
            if data:
                print("     ", data["name"], "| Famille:", data["family"], "| Genre:", data["genus"])
                rows.append(data)
                time.sleep(1)

    driver.quit()

    with open("gbif_species_selenium.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "family", "genus", "url"])
        writer.writeheader()
        writer.writerows(rows)

    print("Fini, espèces récupérées :", len(rows))
