from agno.agent import Agent
from agno.models.mistral import MistralChat

from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError
import requests
import os

# === Étape 1 : Config Mistral ===
# Idéalement, mets la clé dans une variable d'environnement MISTRAL_API_KEY
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "3HFcfh6GPtHmBWmTw64GF50M1mKKHtbZ")

# Agent Agno + modèle Mistral
biodiv_agent = Agent(
    name="Agent biodiversité",
    role=(
        "Tu es un expert en biodiversité. "
        "Tu reçois des données d'occurrences (GBIF) et tu produis un résumé "
        "clair en français : espèces principales, lieux, dates, remarques."
    ),
    model=MistralChat(
        id="mistral-medium",      # même modèle qu'avant
        api_key=MISTRAL_API_KEY,  # clé Mistral
    ),
    markdown=False,               # on veut du texte brut, pas du markdown
)

# === Étape 2 : Connexion MongoDB ===
client = MongoClient("mongodb://localhost:27017/")
db = client["especes_db"]
collection = db["observation"]

# === Étape 3 : Récupération API GBIF ===
def get_gbif_data():
    url = (
        "https://api.gbif.org/v1/occurrence/search"
        "?q=airport&country=FR&hasCoordinate=true&limit=300&offset=2031"
    )
    response = requests.get(url)
    if response.status_code == 200:
        return response.json().get("results", [])
    else:
        print(f"⚠️ Erreur GBIF : {response.status_code}")
        return []


# === Étape 4 : Traitement avec l'agent Agno + Mistral ===
def process_with_llm(raw_data):
    # On ne passe qu'un petit extrait pour éviter un prompt énorme
    extrait = str(raw_data[:5])

    prompt = (
        "Voici des données d'occurrences de biodiversité issues de l'API GBIF "
        "(uniquement un extrait de la liste complète).\n\n"
        "Analyse ces données et fournis un résumé en français avec :\n"
        "- les espèces principales observées,\n"
        "- les lieux (pays / région / site si possible),\n"
        "- les dates importantes,\n"
        "- tout point intéressant (statut, menaces, remarques scientifiques).\n\n"
        "Données :\n"
        f"{extrait}"
    )

    run = biodiv_agent.run(prompt)

    # run possède un attribut .content avec le texte généré
    summary_text = getattr(run, "content", str(run))
    return summary_text


# === Étape 5 : Insertion MongoDB ===
def insert_into_mongo(data):
    try:
        collection.insert_one(data)
        print("✅ Données insérées dans MongoDB avec succès.")
    except ServerSelectionTimeoutError as e:
        print("❌ Impossible de se connecter à MongoDB :", e)
    except Exception as e:
        print("❌ Erreur lors de l'insertion MongoDB :", e)


def main():
    raw_data = get_gbif_data()
    print(f"{len(raw_data)} résultats récupérés depuis GBIF.")

    if not raw_data:
        print("⚠️ Aucune donnée récupérée, arrêt.")
        return

    summary_text = process_with_llm(raw_data)

    doc = {
        "summary": summary_text,  # texte simple généré par Mistral
        "raw": raw_data,          # données brutes compatibles BSON (list/dict)
    }

    insert_into_mongo(doc)

    


if __name__ == "__main__":
    main()
