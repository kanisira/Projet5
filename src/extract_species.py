import os
import time
from .gbif_client import GBIFClient
from .utils import save_json

LIMIT = 1000
MAX_OFFSET = 9000

OUTPUT_PATH = "data/raw/species/species_0_9000.json"

def main():
    client = GBIFClient()
    all_species = []

    for offset in range(0, MAX_OFFSET + 1, LIMIT):
        print(f"Récupération offset {offset}...")

        data = client.search_species(limit=LIMIT, offset=offset)
        results = data.get("results", [])

        for item in results:
            species_data = {
                "gbifKey": item.get("key"),
                "species": item.get("species") or item.get("scientificName"),
                "genus": item.get("genus"),
                "family": item.get("family")
            }
            all_species.append(species_data)

        time.sleep(0.2)  # pause pour l’API

    save_json(OUTPUT_PATH, all_species)
    print(f"✅ Terminé : {len(all_species)} espèces enregistrées")

if __name__ == "__main__":
    main()
