# -*- coding: utf-8 -*-
"""
Point d'entree unique du projet de veille documentaire.

Usage :
    python main.py                      Lance la collecte (comportement par defaut)
    python main.py collecte             Etape 1 a 7 : collecte, filtrage, resume,
                                        indexation RAG, recommandation, diffusion
    python main.py api                  Demarre l'API Flask + l'interface web
    python main.py chat                 Pose une question au chatbot RAG dans le terminal
    python main.py chat -q "question"   Pose une seule question puis quitte
    python main.py tout                 Enchaine la collecte puis demarre l'API

Sans ce fichier, il faut lancer manuellement deux commandes depuis deux
terminaux differents (src/agent_veille.py puis agent_api.py).
"""

import argparse
import io
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(BASE_DIR, 'src')

if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def preparer_env():
    """
    Prepare l'environnement avant tout import de src/.

    Les modules de src/ s'importent entre eux avec des noms courts
    (from collecte import ...), donc src/ doit etre dans sys.path.
    Le changement de repertoire est necessaire car diffusion.py ecrit
    les rapports dans 'rapports/' avec un chemin relatif : sans cela les
    rapports atterriraient dans le dossier du script lance.
    """
    os.chdir(BASE_DIR)
    for chemin in (BASE_DIR, SRC_DIR):
        if chemin not in sys.path:
            sys.path.insert(0, chemin)


def lancer_collecte():
    """Execute le pipeline de veille complet (src/agent_veille.py)."""
    from agent_veille import main as pipeline

    pipeline()


def lancer_api(hote, port, debug):
    """Demarre le serveur Flask qui sert l'interface web et l'API."""
    from agent_api import MODEL_NAME, app, get_chatbot

    print("=" * 60)
    print(" SERVEUR WEB + API RAG")
    print("=" * 60)
    print(f" Modele      : {MODEL_NAME}")
    print(f" Interface   : http://127.0.0.1:{port}")
    print(" Chargement du modele d'embeddings...")

    try:
        chatbot = get_chatbot()
        print(f" Articles indexes : {chatbot.collection.count()}")
    except Exception as e:
        print(f" Attention : index ChromaDB inaccessible ({e})")

    print("=" * 60)
    app.run(host=hote, port=port, debug=debug)


def poser_question(question, chatbot, generer_reponse):
    articles = chatbot.rechercher_articles(question, n_results=5)
    if not articles:
        print("\nAucun article pertinent trouve. Lancez d'abord : python main.py collecte\n")
        return
    print("\n" + generer_reponse(question, articles) + "\n")


def lancer_chat(question_unique=None):
    """Interface chatbot en ligne de commande."""
    from agent_api import generer_reponse_ollama, get_chatbot

    print("=" * 60)
    print(" CHATBOT RAG - mode terminal")
    print("=" * 60)
    print(" Tapez 'quit' pour quitter.")
    print("=" * 60)

    chatbot = get_chatbot()
    print(f" Articles indexes : {chatbot.collection.count()}\n")

    if question_unique:
        poser_question(question_unique, chatbot, generer_reponse_ollama)
        return

    while True:
        try:
            question = input("\nVous : ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n A bientot !")
            break
        if not question:
            continue
        if question.lower() in ('quit', 'exit', 'q', 'sortir'):
            print(" A bientot !")
            break
        try:
            poser_question(question, chatbot, generer_reponse_ollama)
        except Exception as e:
            print(f"\n Erreur : {e}\n")


def tout_lancer(hote, port, debug):
    """Collecte puis API, dans le meme terminal."""
    lancer_collecte()
    print("\n Collecte terminee. Demarrage de l'API...\n")
    lancer_api(hote, port, debug)


def analyser_args():
    parser = argparse.ArgumentParser(
        description="Agent de veille documentaire - point d'entree unique",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Sans argument, la commande lance la collecte.",
    )
    parser.add_argument(
        'commande',
        nargs='?',
        default='collecte',
        choices=['collecte', 'api', 'chat', 'tout'],
        help='collecte = pipeline de veille | api = serveur web | chat = question au RAG | tout = les deux',
    )
    parser.add_argument('-q', '--question', help='Question unique pour la commande "chat"')
    parser.add_argument('--hote', default='0.0.0.0', help='Adresse d\'ecoute du serveur (defaut : 0.0.0.0)')
    parser.add_argument('--port', type=int, default=5000, help='Port du serveur (defaut : 5000)')
    parser.add_argument('--debug', action='store_true', help='Active le mode debug Flask')
    return parser.parse_args()


if __name__ == '__main__':
    args = analyser_args()
    preparer_env()

    if args.commande == 'collecte':
        lancer_collecte()
    elif args.commande == 'api':
        lancer_api(args.hote, args.port, args.debug)
    elif args.commande == 'chat':
        lancer_chat(args.question)
    else:
        tout_lancer(args.hote, args.port, args.debug)
