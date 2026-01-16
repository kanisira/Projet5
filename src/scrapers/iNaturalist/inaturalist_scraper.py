import time
import re
import sys
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

from .base_scraper import BaseScraper, logger


class INaturalistScraper(BaseScraper):
    def __init__(self, use_webdriver_manager: bool = False):
        super().__init__(
            base_url="https://www.inaturalist.org",
            output_subfolder="inaturalist_birds"
        )
        self.driver = None
        # Option to download and use ChromeDriver automatically
        self.use_webdriver_manager = bool(use_webdriver_manager)

    def _init_driver(self):
        chrome_options = Options()

        # Logs Chrome plus silencieux
        chrome_options.add_argument("--log-level=3")
        chrome_options.add_argument("--silent")

        # Optimisations stabilité
        chrome_options.add_argument("--disable-extensions")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--no-sandbox")

        # Headless (recommandé)
        chrome_options.add_argument("--headless=new")

        # Si demandé, on utilise webdriver-manager pour récupérer le driver compatible
        if getattr(self, "use_webdriver_manager", False):
            logger.info("Utilisation de webdriver-manager pour ChromeDriver")
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
        else:
            self.driver = webdriver.Chrome(options=chrome_options)

    def scroll_to_bottom(self):
        """
        Scroll infini sécurisé.
        S'arrête si la page ne grandit plus après 3 essais successifs.
        """
        logger.info("Début du chargement...")

        last_height = self.driver.execute_script("return document.body.scrollHeight")
        scroll_count = 0

        stuck_counter = 0
        MAX_STUCK_RETRIES = 3

        # Ajuste si besoin (80 pour test rapide / 500 pour très gros)
        MAX_SCROLLS_SAFETY = 120

        while scroll_count < MAX_SCROLLS_SAFETY:
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(3.5)

            new_height = self.driver.execute_script("return document.body.scrollHeight")

            if new_height == last_height:
                stuck_counter += 1
                sys.stdout.write(f"\r    Pas de nouveau contenu ({stuck_counter}/{MAX_STUCK_RETRIES})...")
                sys.stdout.flush()

                if stuck_counter >= MAX_STUCK_RETRIES:
                    print("\nFin de page ou blocage détecté. Arrêt du scroll.")
                    break
            else:
                stuck_counter = 0
                last_height = new_height
                scroll_count += 1
                sys.stdout.write(f"\r   Chargement page/scroll #{scroll_count}...")
                sys.stdout.flush()

        logger.info("Chargement terminé.")

    def extract_data(self, html_content: str):
        soup = BeautifulSoup(html_content, "html.parser")
        extracted_items = []

        cells = soup.find_all("div", class_="taxon-grid-cell")
        for cell in cells:
            try:
                link_tag = cell.find("a", class_="photo")
                if not link_tag:
                    continue

                href = link_tag.get("href")
                if not href:
                    continue

                full_url = f"{self.base_url}{href}"
                # Extract observation_id from URL
                observation_id = None
                match_id = re.search(r"/observations/(\d+)", href)
                if match_id:
                    observation_id = match_id.group(1)

                # Image URL dans le style: background-image: url("...")
                image_url = None
                style = link_tag.get("style", "")
                match = re.search(r'url\([\"\']?(.*?)[\"\']?\)', style)
                if match:
                    image_url = match.group(1)

                common_name = "Inconnu"
                scientific_name = "Inconnu"

                caption = cell.find("div", class_="caption")
                if caption:
                    name_tag = caption.find("a", class_="display-name")
                    if name_tag:
                        rank_tag = name_tag.find("span", class_="rank")
                        if rank_tag:
                            rank_tag.decompose()
                        common_name = name_tag.get_text(strip=True)

                    sciname_tag = caption.find("a", class_="secondary-name")
                    if sciname_tag:
                        rank_sci = sciname_tag.find("span", class_="rank")
                        if rank_sci:
                            rank_sci.decompose()
                        scientific_name = sciname_tag.get_text(strip=True)

                extracted_items.append({
                    "observation_id": observation_id,
                    "common_name": common_name,
                    "scientific_name": scientific_name,
                    "url_fiche": full_url,
                    "image_url": image_url
                })

            except Exception:
                continue

        return extracted_items

    def run(self):
        target_url = f"{self.base_url}/observations?view=species&iconic_taxa=Aves"
        logger.info(f"Démarrage iNaturalist Scraper : {target_url}")

        try:
            self._init_driver()
            self.driver.get(target_url)
            time.sleep(6)

            # 1) Scroll
            self.scroll_to_bottom()

            full_html = self.driver.page_source

            # (optionnel) sauvegarde HTML pour debug
            self.save_html("page_aves_view_species", full_html)

            # 2) Extraction
            items = self.extract_data(full_html)

            if not items:
                logger.error("Aucune espèce trouvée ! Vérifie le chargement.")
                return

            # 3) Sauvegarde JSON
            self.save_json("toutes_especes", items)

            # 4) Téléchargement images
            logger.info(f"Début téléchargement images pour {len(items)} espèces...")

            download_count = 0
            for item in items:
                if item.get("image_url"):
                    success = self.save_image(item["image_url"], item.get("common_name") or item.get("scientific_name") or "image")
                    if success:
                        download_count += 1
                time.sleep(0.2)

            logger.info("-" * 30)
            logger.info("TERMINÉ.")
            logger.info(f"Espèces collectées : {len(items)}")
            logger.info(f"Images sauvegardées : {download_count}")
            logger.info("-" * 30)

        except Exception as e:
            logger.error(f"Erreur : {e}")
        finally:
            if self.driver:
                self.driver.quit()


if __name__ == "__main__":
    scraper = INaturalistScraper()
    scraper.run()
