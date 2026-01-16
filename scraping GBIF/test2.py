import requests

reponse =requests.get("https://www.gbif.org/fr/species/search")
print(reponse.text)

