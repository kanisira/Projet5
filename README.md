# gbif-extract

Petit projet d'extraction GBIF + scraping iNaturalist (SAE)

## Installation (Windows - cmd)

1. Créez un environnement virtuel et activez-le :

   python -m venv .venv
   .venv\Scripts\activate

2. Installez les dépendances :

   pip install -r requirements.txt

## Exécution

- Pour lancer l'extraction GBIF uniquement :

  python -m src.extract_species

- Pour lancer le pipeline complet (extraction + scraping iNaturalist) :

  python -m src.main

### Options CLI

Vous pouvez contrôler l'exécution via des flags :

- `--skip-scraper` : ignorer l'étape de scraping iNaturalist (utile pour CI ou tests rapides)
- `--use-webdriver-manager` : forcer l'utilisation de `webdriver-manager` pour télécharger ChromeDriver automatiquement

Exemples :

```bash
# lancer seulement l'extraction
python -m src.main --skip-scraper

# lancer le pipeline complet en utilisant webdriver-manager
python -m src.main --use-webdriver-manager
```

> ⚠️ Le scraping iNaturalist utilise Selenium + Chrome : assurez-vous d'avoir Google Chrome/Chromium installé et un ChromeDriver compatible dans votre PATH.

Option recommandée : installer `webdriver-manager` et adapter `_init_driver` pour utiliser `webdriver_manager.chrome import ChromeDriverManager` afin d'automatiser le téléchargement du driver.

## Tests

- (Aucun test pour l'instant) : Installez `pytest` et ajoutez des tests dans `tests/`.

## Conseils

- Ajoutez `data/` à `.gitignore` pour éviter d'envoyer les gros fichiers de données.
- Ajoutez une option CLI (ex : `--skip-scraper`) si vous voulez souvent exécuter uniquement l'extraction.

## Utilisation de webdriver-manager (option recommandée) 🔧

Plutôt que d'installer manuellement ChromeDriver et de l'ajouter au PATH, vous pouvez utiliser
`webdriver-manager` pour télécharger automatiquement la version compatible du driver. `webdriver-manager`
est déjà listé dans `requirements.txt`.

Exemple de modification à apporter dans la méthode `_init_driver` (dans `src/scrapers/iNaturalist/inaturalist_scraper.py`) :

```python
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

def _init_driver(self):
  chrome_options = Options()
  # ... vos options existantes ...
  chrome_options.add_argument("--headless=new")

  service = Service(ChromeDriverManager().install())
  self.driver = webdriver.Chrome(service=service, options=chrome_options)
```

Notes :
- `webdriver-manager` télécharge le binaire dans le dossier cache de l'utilisateur et renvoie le chemin absolu utilisé par Selenium.
- Sur Windows, il n'est plus nécessaire de placer manuellement `chromedriver.exe` dans le `PATH`.
- Si votre Chrome/Chromium est très récent, `webdriver-manager` choisira la version adaptée; sinon, vérifiez la compatibilité des versions.

Si vous préférez, je peux appliquer ce changement directement dans le code et ajouter un test/option pour basculer entre l'utilisation manuelle et `webdriver-manager`.

