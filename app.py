from flask import Flask, render_template, jsonify
import json
import os

app = Flask(__name__, template_folder='src/templates', static_folder='src/static')

# Chemins des fichiers de données
DATA_PATHS = {
    'birds': 'data/1_bronze/inaturalist_birds/metadata/toutes_especes.json',
    'gbif_species': 'data/raw/species/species_0_9000.json'
}

def load_json_file(filepath):
    """Charge un fichier JSON"""
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

@app.route('/')
def home():
    """Page d'accueil"""
    return render_template('pages/home.html', page_title='Accueil')

@app.route('/species')
def species():
    """Page affichant les espèces"""
    return render_template('pages/species.html')

@app.route('/api/birds')
def api_birds():
    """API pour récupérer les oiseaux iNaturalist"""
    birds = load_json_file(DATA_PATHS['birds'])
    return jsonify(birds)

@app.route('/api/gbif')
def api_gbif():
    """API pour récupérer les espèces GBIF"""
    species = load_json_file(DATA_PATHS['gbif_species'])
    return jsonify(species)

@app.route('/api/birds/<int:page>')
def api_birds_paginated(page):
    """API pour récupérer les oiseaux avec pagination"""
    per_page = 20
    birds = load_json_file(DATA_PATHS['birds'])
    start = (page - 1) * per_page
    end = start + per_page
    
    return jsonify({
        'page': page,
        'per_page': per_page,
        'total': len(birds),
        'data': birds[start:end]
    })

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
