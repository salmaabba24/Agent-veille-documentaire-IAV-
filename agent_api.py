# -*- coding: utf-8 -*-

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sys
import os
import re
import requests
import json
from datetime import datetime
import logging

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE_DIR, 'src'))

# ===== LOGGING =====
LOG_DIR = os.path.join(BASE_DIR, 'logs')
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, 'collecte.log')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('admin')

def ajouter_log(message, type_log='INFO'):
    logger.info(f'[{type_log}] {message}')

def get_available_model(preferred_model, ollama_url="http://localhost:11434"):
    try:
        r = requests.get(ollama_url.rstrip("/") + "/api/tags", timeout=5)
        if r.status_code == 200:
            models = [m.get("name", "") for m in r.json().get("models", [])]
            if preferred_model in models:
                return preferred_model
            for fallback in ["llama3.2:3b", "phi", "llama3.2", "gemma:2b"]:
                if fallback in models:
                    print(f"⚠️ Modèle {preferred_model} non trouvé, utilisation de {fallback}")
                    return fallback
    except Exception as e:
        print(f"⚠️ Impossible de vérifier les modèles Ollama : {e}")
    return preferred_model

try:
    from config import OLLAMA_URL, MODEL_NAME
    MODEL_NAME = get_available_model(MODEL_NAME, OLLAMA_URL)
    print(f"✅ Configuration chargée : {MODEL_NAME}")
except ImportError as e:
    print(f"❌ Erreur d'import config : {e}")
    OLLAMA_URL = "http://localhost:11434"
    MODEL_NAME = get_available_model("phi", OLLAMA_URL)
    print(f"✅ Modèle par défaut : {MODEL_NAME}")

try:
    from chatbot import ChatbotVeille
    print("✅ ChatbotVeille importé avec succès")
except ImportError as e:
    print(f"❌ Erreur d'import : {e}")
    sys.exit(1)

app = Flask(__name__)
CORS(app)

chatbot = None

def get_chatbot():
    global chatbot
    if chatbot is None:
        chatbot = ChatbotVeille()
    return chatbot

PREAMBULES_A_SUPPRIMER = [
    r"^voici\s+(la\s+|ma\s+)?r[ée]ponse\s*:?\s*",
    r"^r[ée]ponse\s*:?\s*",
    r"^bien\s+s[uû]r[,.]?\s*",
]


def nettoyer_texte(texte):
    if not texte:
        return texte
    texte = texte.strip().replace('"', '').replace('“', '').replace('”', '')
    for pattern in PREAMBULES_A_SUPPRIMER:
        texte = re.sub(pattern, '', texte, flags=re.IGNORECASE).strip()
    return texte


@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "JSON invalide"}), 400
    question = data.get("question", "").strip()
    if not question:
        return jsonify({"error": "Question vide"}), 400

    try:
        chatbot = get_chatbot()
        count = chatbot.collection.count()
        print(f"[DEBUG] Collection count: {count}, name: {chatbot.collection.name}, id: {chatbot.collection.id}")
        if count == 0:
            return jsonify({
                "reponse": "Aucun article dans la base. Lancez : python agent_veille.py",
                "sources": []
            })

        # Le seuil de pertinence est géré directement dans chatbot.rechercher_articles
        print(f"[DEBUG] Calling rechercher_articles...")
        articles = chatbot.rechercher_articles(question, n_results=5)
        print(f"[DEBUG] Articles returned: {len(articles)}")

        reponse = generer_reponse_ollama(question, articles)
        sources = [
            {
                "titre": a.get("titre", "Titre inconnu"),
                "source": a.get("source", ""),
                "date": a.get("date", ""),
                "lien": a.get("lien", "#")
            }
            for a in articles
        ]

        return jsonify({"reponse": reponse, "sources": sources})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


def generer_reponse_ollama(question, articles):
    """
    Génère la réponse du chatbot.

    Améliorations par rapport à la version précédente :
    - si aucun article n'est assez pertinent, on le dit clairement au lieu
      d'improviser une réponse ;
    - le prompt impose des consignes anti-hallucination et la citation
      explicite des articles utilisés ([Article N]) ;
    - température plus basse pour des réponses plus factuelles ;
    - les préambules parasites ("Voici la réponse :", etc.) sont nettoyés.
    """
    if not articles:
        return (
            "Je n'ai trouvé aucun article suffisamment pertinent dans ma base documentaire "
            "pour répondre précisément à cette question. Essayez de reformuler, ou vérifiez "
            "que l'agent a bien collecté des articles sur ce sujet (python agent_veille.py)."
        )

    context = ""
    for i, a in enumerate(articles, 1):
        titre = a.get("titre", "Sans titre")
        resume = a.get("resume", "Résumé indisponible")[:800]
        context += f"[Article {i}] Titre : {titre}\nRésumé : {resume}\n\n"

    prompt = f"""Tu es un assistant de recherche spécialisé en agronomie et sécurité alimentaire,
qui aide des chercheurs à s'orienter dans une base documentaire scientifique.

Articles disponibles (contexte) :
{context}

Question du chercheur : {question}

Consignes strictes :
1. Réponds UNIQUEMENT en français, de façon claire et synthétique (5 à 8 phrases maximum).
2. Base ta réponse EXCLUSIVEMENT sur les articles fournis ci-dessus. N'invente aucune information.
3. Si les articles ne permettent pas de répondre complètement à la question, dis-le explicitement.
4. Cite les articles que tu utilises entre crochets, par exemple [Article 1] ou [Article 2].
5. Ne recopie pas mot à mot les résumés : reformule et synthétise.
6. N'écris jamais "Voici la réponse :" ou toute autre formule d'introduction, réponds directement.

Réponse :"""

    # Timeout tuple : (connexion, lecture). Sur CPU, llama3.2:3b tourne a
    # environ 3.5 tokens/s, donc une reponse de 600 tokens demande plus de
    # 150 s. Limiter la lecture a 120 s interrompait la generation en cours
    # et la signalait a tort comme un service indisponible.
    try:
        response = requests.post(
            OLLAMA_URL.rstrip("/") + "/api/generate",
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.2, "num_predict": 600}
            },
            timeout=(10, 600)
        )
        if response.status_code == 200:
            reponse = nettoyer_texte(response.json().get("response", "").strip())
            sources_txt = "\n\n📚 Sources :\n" + "\n".join(
                f"{i}. {a.get('titre', 'Sans titre')}" + (f" — {a.get('lien')}" if a.get('lien') and a.get('lien') != '#' else '')
                for i, a in enumerate(articles, 1)
            )
            return reponse + sources_txt
        return "Erreur lors de la génération de la réponse par Ollama."
    except requests.exceptions.ReadTimeout:
        return ("La génération de la réponse a dépassé le temps limite (600 s). "
                "Ollama est trop lent sur cette machine : relancez la question, "
                "ou utilisez un modèle plus léger (par exemple phi).")
    except requests.exceptions.RequestException:
        return "Le service Ollama est indisponible. Vérifiez qu'il est bien lancé (ollama serve)."


INTERFACE_DIR = os.path.join(BASE_DIR, 'interface')

# --- Diagnostic temporaire : vérifie que le dossier interface est bien trouvé ---
print(f"🔍 BASE_DIR       : {BASE_DIR}")
print(f"🔍 INTERFACE_DIR  : {INTERFACE_DIR}")
print(f"🔍 Dossier existe ? {os.path.isdir(INTERFACE_DIR)}")
print(f"🔍 index.html existe ? {os.path.isfile(os.path.join(INTERFACE_DIR, 'index.html'))}")
if os.path.isdir(INTERFACE_DIR):
    print(f"🔍 Contenu du dossier interface : {os.listdir(INTERFACE_DIR)}")
# --- Fin du diagnostic ---


@app.route('/')
def index():
    return send_from_directory(INTERFACE_DIR, 'index.html')


@app.route('/admin')
def admin_page():
    return send_from_directory(INTERFACE_DIR, 'admin.html')


@app.route('/<path:path>')
def serve_interface(path):
    return send_from_directory(INTERFACE_DIR, path)


@app.route('/api/health', methods=['GET'])
def health():
    chatbot = get_chatbot()
    return jsonify({'status': 'ok', 'articles': chatbot.collection.count(), 'model': MODEL_NAME})


# ===== ADMIN ROUTES =====

def lire_config():
    config_path = os.path.join(BASE_DIR, 'config.json')
    with open(config_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def sauvegarder_config(config):
    config_path = os.path.join(BASE_DIR, 'config.json')
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

def lire_articles():
    articles_path = os.path.join(BASE_DIR, 'interface', 'articles.json')
    if not os.path.exists(articles_path):
        return {"articles": []}
    with open(articles_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    if 'articles' not in data:
        data['articles'] = []
    for i, a in enumerate(data['articles']):
        a.setdefault('id', a.get('lien', f'art_{i}'))
        a.setdefault('cache', False)
    return data

def sauvegarder_articles(data):
    articles_path = os.path.join(BASE_DIR, 'interface', 'articles.json')
    with open(articles_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

@app.route('/admin/stats', methods=['GET'])
def admin_stats():
    try:
        data = lire_articles()
        articles = data.get('articles', [])
        total = len(articles)
        par_methode = {}
        par_source = {}
        for a in articles:
            source = a.get('source', 'Inconnue')
            par_source[source] = par_source.get(source, 0) + 1
            methode = a.get('methode', 'scraping')
            par_methode[methode] = par_methode.get(methode, 0) + 1

        derniere_collecte = data.get('date', 'Aucune')
        return jsonify({
            'total': total,
            'par_methode': par_methode,
            'par_source': par_source,
            'derniere_collecte': derniere_collecte
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/sources', methods=['GET'])
def admin_sources():
    try:
        config = lire_config()
        sources = config.get('sources', {})
        result = {}
        for nom, val in sources.items():
            if isinstance(val, dict):
                result[nom] = {
                    'url': val.get('url', ''),
                    'methode': val.get('methode', 'scraping'),
                    'actif': val.get('actif', True)
                }
            else:
                result[nom] = {
                    'url': val,
                    'methode': 'scraping',
                    'actif': True
                }
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/sources', methods=['POST'])
def admin_ajouter_source():
    try:
        payload = request.get_json(silent=True) or {}
        nom = payload.get('nom', '').strip()
        url = payload.get('url', '').strip()
        methode = payload.get('methode', 'scraping')
        actif = payload.get('actif', True)
        if not nom or not url:
            return jsonify({'error': 'Nom et URL requis'}), 400
        config = lire_config()
        config.setdefault('sources', {})[nom] = {
            'url': url,
            'methode': methode,
            'actif': actif
        }
        sauvegarder_config(config)
        ajouter_log(f'Ajout source {nom}', 'INFO')
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/sources/<nom>/toggle', methods=['POST'])
def admin_toggle_source(nom):
    try:
        config = lire_config()
        sources = config.get('sources', {})
        if nom not in sources:
            return jsonify({'error': 'Source introuvable'}), 404
        src = sources[nom]
        if isinstance(src, dict):
            src['actif'] = not src.get('actif', True)
        else:
            sources[nom] = {'url': src, 'methode': 'scraping', 'actif': False}
        sauvegarder_config(config)
        ajouter_log(f'Toggle source {nom}', 'INFO')
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/sources/<nom>', methods=['DELETE'])
def admin_supprimer_source(nom):
    try:
        config = lire_config()
        if nom in config.get('sources', {}):
            del config['sources'][nom]
            sauvegarder_config(config)
            ajouter_log(f'Suppression source {nom}', 'INFO')
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/articles', methods=['GET'])
def admin_articles():
    try:
        data = lire_articles()
        return jsonify(data.get('articles', []))
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/articles/<path:article_id>/hide', methods=['POST'])
def admin_hide_article(article_id):
    try:
        data = lire_articles()
        for a in data.get('articles', []):
            if str(a.get('id', '')) == str(article_id) or a.get('titre') == article_id:
                a['cache'] = True
                sauvegarder_articles(data)
                ajouter_log(f'Article cache : {a.get("titre")}', 'INFO')
                return jsonify({'status': 'ok'})
        return jsonify({'error': 'Article introuvable'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/articles/<path:article_id>/unhide', methods=['POST'])
def admin_unhide_article(article_id):
    try:
        data = lire_articles()
        for a in data.get('articles', []):
            if str(a.get('id', '')) == str(article_id) or a.get('titre') == article_id:
                a['cache'] = False
                sauvegarder_articles(data)
                ajouter_log(f'Article restaure : {a.get("titre")}', 'INFO')
                return jsonify({'status': 'ok'})
        return jsonify({'error': 'Article introuvable'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/articles/<path:article_id>', methods=['DELETE'])
def admin_supprimer_article(article_id):
    try:
        data = lire_articles()
        articles = data.get('articles', [])
        for i, a in enumerate(articles):
            if str(a.get('id', '')) == str(article_id) or a.get('titre') == article_id:
                articles.pop(i)
                sauvegarder_articles(data)
                ajouter_log(f'Article supprime : {article_id}', 'INFO')
                return jsonify({'status': 'ok'})
        return jsonify({'error': 'Article introuvable'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/logs', methods=['GET'])
def admin_logs():
    try:
        if not os.path.exists(LOG_FILE):
            return jsonify({'logs': []})
        with open(LOG_FILE, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        logs = []
        for line in lines[-200:]:
            line = line.strip()
            if not line:
                continue
            parts = line.split(' - ', 2)
            timestamp = parts[0] if len(parts) > 0 else ''
            type_log = 'INFO'
            message = line
            if len(parts) >= 3:
                type_log = parts[1].strip('[]')
                message = parts[2]
            elif len(parts) == 2:
                message = parts[1]
            logs.append({
                'timestamp': timestamp,
                'type': type_log,
                'message': message
            })
        return jsonify({'logs': logs})
    except Exception as e:
        return jsonify({'logs': [], 'error': str(e)})


if __name__ == '__main__':
    print("=" * 60)
    print("🤖 CHATBOT RAG API")
    print("=" * 60)
    print(f"📡 OLLAMA_URL: {OLLAMA_URL}")
    print(f"🤖 MODEL_NAME: {MODEL_NAME}")
    cb = get_chatbot()
    print(f"📊 Articles indexes: {cb.collection.count()}")
    print("🌐 http://127.0.0.1:5000")
    print("=" * 60)
    app.run(debug=False, host='0.0.0.0', port=5000)
