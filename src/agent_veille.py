# -*- coding: utf-8 -*-
import sys
import io
import json
import os

if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from collecte import collecter_tous_articles
from filtrage import filtrer_articles
from recommandation import recommander_articles
from diffusion import generer_rapport_html, generer_json_interface
from chatbot import ChatbotVeille


def main():
    print("=" * 60)
    print("***************AGENT DE VEILLE DOCUMENTAIRE")
    print("=" * 60)

    print("\n*************** Chargement de la configuration...")
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config.json')
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        print(f"   Sujet : {config.get('sujet', 'Sécurité alimentaire')}")
    except FileNotFoundError:
        print("    config.json non trouvé, utilisation des paramètres par défaut")
        config = {
            "sujet": "Sécurité alimentaire",
            "mots_cles": ["agriculture", "alimentation", "recherche"],
            "sources": {"INRA": "https://www.inra.org.ma/fr/documents-scientifiques-et-techniques"}
        }

    print("\n*************** Étape 1 : Collecte des articles...")
    articles = collecter_tous_articles(config)
    print(f"    {len(articles)} articles collectés")

    if not articles:
        print("    Aucun article collecté. Vérifiez les sources.")
        return

    print("\n*************** Étape 2 : Filtrage des articles...")
    articles_filtres = filtrer_articles(articles, config.get('mots_cles', []))
    print(f"   {len(articles_filtres)} articles pertinents gardés")

    if not articles_filtres:
        print("    Aucun article pertinent trouvé.")
        return

    print("\n******Étape 3 : Génération des résumés avec Llama 3.2:3b...")
    try:
        from resume_llama import resumer_article_llama

        resume_count = 0
        total = len(articles_filtres)

        for idx, a in enumerate(articles_filtres):
            print(f"    Résumé de l'article {idx+1}/{total} : {a['titre'][:40]}...")
            contenu = a.get('resume', '')

            # resumer_article_llama() ne renvoie plus jamais None : il gère
            # lui-même tous les cas d'échec (contenu vide, timeout Ollama,
            # erreur HTTP) avec un texte de secours toujours exploitable.
            a['resume_ia'] = resumer_article_llama(a['titre'], contenu, {
                **config,
                'lien': a.get('lien', '')
            })
            resume_count += 1

        print(f"    {resume_count}/{total} articles traités")

    except ImportError:
        print("    Module resume_llama non trouvé. Utilisation des extraits.")
        for a in articles_filtres:
            contenu = a.get('resume', '')
            a['resume_ia'] = (contenu[:200] + "...") if contenu else f"{a['titre']}. (Résumé non disponible.)"

    print("\n*************** Étape 4 : Vérification des résumés...")
    for a in articles_filtres:
        if not a.get('resume_ia'):
            # Filet de sécurité final, ne devrait normalement jamais servir
            a['resume_ia'] = f"{a.get('titre', 'Article')}. (Résumé non disponible.)"
    print(f"   {len(articles_filtres)} articles résumés avec Llama 3.2:3b")

    print("\n*************** Étape 4.5 : Indexation RAG (ChromaDB)...")
    try:
        chatbot = ChatbotVeille()
        nb = chatbot.indexer_articles(articles_filtres)
        print(f"   ✅ {nb} articles indexés dans ChromaDB")
    except Exception as e:
        print(f"   ❌ Erreur d'indexation : {e}")
        import traceback
        traceback.print_exc()

    print("\n*************** Étape 5 : Recommandation...")
    articles_tries = recommander_articles(articles_filtres, config.get('mots_cles', []))
    for i, a in enumerate(articles_tries[:3], 1):
        print(f"   {i}. {a['titre'][:50]} (Score: {a['score']})")

    print("\n*************** Étape 6 : Diffusion...")
    rapport = generer_rapport_html(articles_tries, config)
    print(f"    Rapport généré : {rapport}")

    print("\n*************** Étape 7 : Génération du JSON pour l'interface...")
    generer_json_interface(articles_tries, config)

    print("\n" + "=" * 60)
    print(" Agent exécuté avec succès !")
    print(f" Ouvre le fichier : {rapport}")
    print(" Chatbot RAG (Phi) prêt à répondre aux questions !")
    print(" Lance l'API : py agent_api.py")
    print("=" * 60)


if __name__ == "__main__":
    main()