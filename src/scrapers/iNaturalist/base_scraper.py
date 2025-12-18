import os
import json
import shutil
import logging
import requests
from abc import ABC, abstractmethod

# Configuration des logs (sans emojis)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - [%(levelname)s] - %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger("AeroWise_Scraper")


class BaseScraper(ABC):
    """
    Classe mère : gère le téléchargement et le stockage.
    Stocke : HTML, JSON (metadata), Images.
    """

    def __init__(self, base_url: str, output_subfolder: str):
        self.base_url = base_url
        self.output_dir = os.path.join("data", "1_bronze", output_subfolder)

        self.dirs = {
            "html": os.path.join(self.output_dir, "html"),
            "images": os.path.join(self.output_dir, "images"),
            "metadata": os.path.join(self.output_dir, "metadata"),
        }

        for d in self.dirs.values():
            os.makedirs(d, exist_ok=True)

        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
        }

        logger.info(f"Scraper initialisé. Dossier de sortie : {self.output_dir}")

    def save_html(self, filename: str, content: str) -> bool:
        safe_name = self._sanitize_filename(filename) + ".html"
        path = os.path.join(self.dirs["html"], safe_name)

        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return True
        except Exception as e:
            logger.error(f"Erreur sauvegarde HTML {filename} : {e}")
            return False

    def save_json(self, filename: str, data) -> bool:
        safe_name = self._sanitize_filename(filename) + ".json"
        path = os.path.join(self.dirs["metadata"], safe_name)

        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"Erreur sauvegarde JSON {filename} : {e}")
            return False

    def save_image(self, url: str, filename: str) -> bool:
        safe_name = self._sanitize_filename(filename)
        if not safe_name.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            safe_name += ".jpg"

        path = os.path.join(self.dirs["images"], safe_name)

        if os.path.exists(path):
            return False

        try:
            response = requests.get(url, headers=self.headers, stream=True, timeout=20)
            response.raise_for_status()
            with open(path, "wb") as out_file:
                shutil.copyfileobj(response.raw, out_file)
            return True
        except Exception as e:
            logger.error(f"Erreur téléchargement Image {url} : {e}")
            return False

    def _sanitize_filename(self, filename: str) -> str:
        return (
            "".join([c for c in filename if c.isalpha() or c.isdigit() or c in (" ", "-", "_")])
            .strip()
            .replace(" ", "_")
        )

    @abstractmethod
    def run(self):
        pass
