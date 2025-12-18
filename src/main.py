from src.extract_species import main as extract_species_main
from src.scrapers.iNaturalist.inaturalist_scraper import INaturalistScraper
import argparse


def main():
    parser = argparse.ArgumentParser(description="Pipeline d'extraction GBIF + scraping iNaturalist")
    parser.add_argument("--skip-scraper", action="store_true", help="Ignorer l'étape de scraping iNaturalist")
    parser.add_argument("--use-webdriver-manager", action="store_true", help="Utiliser webdriver-manager pour ChromeDriver")
    args = parser.parse_args()

    print("=== Lancement du projet SAE ===")

    print("\n[1] Extraction des espèces (GBIF)")
    extract_species_main()

    if args.skip_scraper:
        print("\n[2] Scraping iNaturalist : SKIPPED (--skip-scraper)")
    else:
        print("\n[2] Scraping iNaturalist (oiseaux)")
        scraper = INaturalistScraper(use_webdriver_manager=args.use_webdriver_manager)
        scraper.run()

    print("=== Projet terminé ===")

if __name__ == "__main__":
    main()
