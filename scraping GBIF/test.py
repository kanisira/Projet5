import requests
from bs4 import BeautifulSoup

url = "https://www.gbif.org"
headers = {
    "User-Agent": "Mozilla/5.0 (compatible; YourBotName/1.0; +https://ton-site-ou-email)"
}

response = requests.get(url, headers=headers)
response.raise_for_status()  # vérifie que la requête a réussi

soup = BeautifulSoup(response.text, "html.parser")

# Exemple : récupérer tous les liens de la page d'accueil
links = [a["href"] for a in soup.find_all("a", href=True)]
print(links[:20])
