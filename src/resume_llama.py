# -*- coding: utf-8 -*-
import re
import requests
import json
from config import OLLAMA_URL, MODEL_NAME_RESUME

OLLAMA_API_URL = OLLAMA_URL.rstrip('/') + '/api/generate'

# Préambules parasites à supprimer
PREAMBULES_A_SUPPRIMER = [
    r"^voici\s+un\s+r[ée]sum[ée]\s+professionnel\s+de\s+l['’]article\s*:?\s*",
    r"^voici\s+(un\s+|le\s+)?r[ée]sum[ée]\s*:?\s*",
    r"^r[ée]sum[ée]\s*:?\s*",
    r"^bien\s+s[uû]r[,.]?\s*",
    r"^\s*(je\s+suis\s+une\s+)?(ai\s+assistante|ai\s+assistant|intelligence\s+artificielle|chat\s+intelligent)\s*[.:\-]?\s*",
    r"^\s*(je\s+suis\s+(une|un)\s+(ai|chat|assistant|intelligence\s+artificielle)\b)",
    r"^\s*(je\s+suis\s+(une|un)\s+ia\b)",
    r"^\s*(je\s+suis\s+(un|une)\s+mod[è]le\s+de\s+langue)",
    r"^\s*(je\s+suis\s+(un|une)\s+ia\s+d'assistance)",
    r"^\s*(je\s+suis\s+(un|une)\s+assistant\s+virtuel)",
    r"^\s*(en\s+tant\s+que\s+(ia|intelligence\s+artificielle|mod[è]le\s+de\s+langue))",
    r"^\s*(en\s+tant\s+qu'?assistant\s+virtuel)",
    r"^\s*(d[e']\s+accompord|je\s+peux\s+vous\s+aider|je\s+suis\s+disponible)",
    r"^\s*(en\s+tant\s+que\s+mod[è]le\s+d'?intelligence\s+artificielle)",
    r"^\s*(en\s+tant\s+que\s+ia)",
]


def nettoyer_resume(texte):
    if not texte:
        return texte
    for _ in range(4):
        avant = texte
        texte = texte.strip()
        texte = texte.replace('"', '').replace('“', '').replace('”', '')
        texte = texte.replace('\ufeff', '')
        texte = re.sub(r'^\s*(Title|Summary)\s*[:\-]?\s*', '', texte, flags=re.IGNORECASE)
        texte = re.sub(r'^\s*(Summary|Résumé|Resume)\s*[:\-]?\s*', '', texte, flags=re.IGNORECASE)
        texte = re.sub(r'^\s*(Voici|Voici le résumé|Ceci est)\s*(le\s+)?r[ée]sum[ée]\s*[:\-]?\s*', '', texte, flags=re.IGNORECASE)
        texte = re.sub(r'^\s*(Je suis une|Je suis un)\s+(IA|assistant|intelligence artificielle|AI|chat)\b[.:\-]?\s*', '', texte, flags=re.IGNORECASE)
        texte = re.sub(r'^\s*(Voici|Voici le résumé|Ceci est)\s*(le\s+)?r[ée]sum[ée]\s*[:\-]?\s*', '', texte, flags=re.IGNORECASE)
        texte = re.sub(r'^\s*(Bien s[uû]r[,.]?\s*)?(voici|voici le r[ée]sum[ée]|un r[ée]sum[ée] professionnel)\b', '', texte, flags=re.IGNORECASE)
        texte = re.sub(r'^\s*assistant[.\s]*', '', texte, flags=re.IGNORECASE)
        texte = re.sub(r'^[:\-]\s*', '', texte).strip()
        for pattern in PREAMBULES_A_SUPPRIMER:
            texte = re.sub(pattern, '', texte, flags=re.IGNORECASE).strip()
        if texte == avant:
            break
    return texte


def _contient_artefacts(texte):
    """Détecte les sorties de modèle qui contiennent des invites ou du bruit."""
    if not texte:
        return False
    marqueurs = [
        r'\bExercise\s+1\b', r'\bTITLE\s*:', r'\bCONTENU\s*:', r'\bRÉPONS\s*:',
        r'\bRÉPONSE\s*:', r'\bRéponse\s*:', r'Voici un résumé', r'Je suis une AI',
        r'Je suis un chat', r'Je suis une chat', r'Je suis une IA', r'Je suis un IA',
        r'Je suis un assistant', r'Je suis une assistante', r'intelligence artificielle',
        r'en tant que', r'je peux vous aider', r'je suis disponible',
        r'mod[è]le de langue', r'assistant virtuel',
    ]
    return any(re.search(m, texte, flags=re.IGNORECASE) for m in marqueurs)


def _resume_secours(titre, contenu):
    if contenu and len(contenu.strip()) >= 50:
        extrait = contenu.strip()[:250]
        return f"{extrait}... (résumé automatique indisponible, extrait de l'article affiché à la place)"
    return f"{titre}. (Résumé automatique indisponible pour cet article — consultez le lien original.)"


def _extraire_contenu_depuis_lien(lien, timeout=20):
    """Tente d'extraire du texte depuis l'URL d'un article si le contenu initial est insuffisant."""
    if not lien or not lien.startswith('http'):
        return ""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept-Language': 'fr-FR,fr;q=0.9,en;q=0.8',
        }
        response = requests.get(lien, headers=headers, verify=False, timeout=timeout)
        response.encoding = 'utf-8'
        soup_match = re.search(r'<html[^>]*>', response.text, re.IGNORECASE)
        if not soup_match:
            return ""
        
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(response.content, 'html.parser', from_encoding='utf-8')
        
        # Détecter les pages d'erreur courantes
        titre_page = soup.title.get_text(strip=True).lower() if soup.title else ''
        texte_brut = soup.get_text(separator=' ', strip=True).lower()
        
        # Vérifier si c'est une page d'erreur connue
        indicateurs_erreur = [
            'cloudflare', 'access denied', 'not found', '404', '403', '500',
            'server error', 'connection error', 'host error', 'working lisbon'
        ]
        
        # Si le titre contient "error" ou si plusieurs indicateurs sont présents
        if 'error' in titre_page:
            return ""
        
        # Compter les indicateurs d'erreur dans le texte
        erreurs_trouvees = sum(1 for indic in indicateurs_erreur if indic in texte_brut)
        if erreurs_trouvees >= 2:
            return ""
        
        for tag in soup.find_all(['nav', 'header', 'footer', 'aside', 'script', 'style', 'noscript']):
            tag.decompose()
        
        contenu_div = (
            soup.find('div', class_='content') or
            soup.find('div', class_='field--name-body') or
            soup.find('div', class_='node__content') or
            soup.find('article') or
            soup.find('main')
        )
        
        if contenu_div:
            texte = contenu_div.get_text(separator=' ', strip=True)
            texte = re.sub(r'\s+', ' ', texte).strip()
            if len(texte) > 100:
                return texte[:3000]
        
        texte = soup.get_text(separator=' ', strip=True)
        texte = re.sub(r'\s+', ' ', texte).strip()
        if len(texte) > 100:
            return texte[:3000]
        
        return ""
    except Exception:
        return ""


CONTENU_MIN = 400
MAX_PROMPT = 2500

def resumer_article_llama(titre, contenu, config):
    try:
        contenu_disponible = bool(contenu) and len(contenu.strip()) >= CONTENU_MIN

        if not contenu_disponible:
            print("   Contenu insuffisant : tentative de récupération depuis le lien de l'article...")
            lien = config.get('lien', '') if isinstance(config, dict) else ''
            contenu_supplementaire = _extraire_contenu_depuis_lien(lien)
            if contenu_supplementaire:
                contenu = contenu_supplementaire
                print(f"   ✅ Contenu récupéré depuis le lien ({len(contenu)} car.)")
            else:
                print("   Contenu insuffisant : résumé basé sur le titre uniquement")
                return f"{titre}. (Contenu complet non disponible pour générer un résumé détaillé — consultez l'article original.)"

        contenu = contenu[:MAX_PROMPT]

        prompt = f"""Tu es un expert en agriculture et en rédaction scientifique.

Voici un article scientifique :
Titre : {titre}
Contenu : {contenu}

Consignes strictes :
1. Rédige un résumé de 3 à 4 phrases en français, basé UNIQUEMENT sur le contenu ci-dessus.
2. N'invente aucune information qui n'est pas dans le contenu fourni.
3. Commence directement par la première phrase du résumé.
4. N'écris JAMAIS "Résumé :", "Voici le résumé", "Bien sûr" ou toute autre formule d'introduction.
5. N'utilise pas de guillemets.

Résumé (commence directement, sans aucun préambule) :"""

        print(f"   URL Ollama : {OLLAMA_API_URL}")
        print(f"   Modèle résumé : {MODEL_NAME_RESUME}")

        response = requests.post(
            OLLAMA_API_URL,
            json={
                'model': MODEL_NAME_RESUME,
                'prompt': prompt,
                'stream': False,
                'options': {
                    'temperature': 0.2,
                    'num_predict': 220,
                    'top_p': 0.9
                }
            },
            timeout=180
        )

        print(f"   Status : {response.status_code}")

        if response.status_code == 200:
            result = response.json()
            resume = result.get('response', '').strip()
            resume = nettoyer_resume(resume)
            resume = re.sub(r'\s+', ' ', resume).strip()

            if resume and len(resume) > 10 and not _contient_artefacts(resume):
                return resume
            else:
                print("   Résumé trop court, vide ou contenant des artefacts")
                return _resume_secours(titre, contenu)
        else:
            print(f"   Erreur API : {response.status_code}")
            return _resume_secours(titre, contenu)

    except requests.exceptions.RequestException as e:
        print(f"Erreur Requests : {repr(e)}")
        return _resume_secours(titre, contenu)
    except Exception as e:
        print(f"   Erreur : {e}")
        return _resume_secours(titre, contenu)


def generer_reponse_chatbot_llama(question, articles, config):
    """Conservé pour compatibilité (chatbot utilise désormais agent_api.py)"""
    if not articles:
        return "Aucun article trouvé."

    context = ""
    for i, a in enumerate(articles[:3], 1):
        titre = a.get('titre', 'Sans titre')
        resume = a.get('resume', '')
        context += f"[Article {i}] {titre}\nRésumé : {resume}\n\n"

    prompt = f"""Tu es un assistant de recherche en agronomie.

QUESTION : {question}

CONTEXTE (articles) :
{context}

Consignes :
- Réponds UNIQUEMENT en français, en te basant exclusivement sur le contexte fourni.
- Si le contexte ne permet pas de répondre, dis-le clairement plutôt que d'inventer.
- Cite les articles utilisés entre crochets, par exemple [Article 1].

RÉPONSE :"""

    try:
        response = requests.post(
            OLLAMA_API_URL,
            json={
                'model': MODEL_NAME_RESUME,
                'prompt': prompt,
                'stream': False,
                'options': {
                    'temperature': 0.2,
                    'num_predict': 500
                }
            },
            timeout=60
        )

        if response.status_code == 200:
            result = response.json()
            reponse = nettoyer_resume(result.get('response', '').strip())

            sources = "\n\nSources :\n"
            for a in articles[:3]:
                sources += f"- {a.get('titre', 'Sans titre')}\n"

            return reponse + sources
        else:
            return None

    except Exception as e:
        print(f"Erreur : {e}")
        return None


if __name__ == "__main__":
    print(" Test du résumé...")
    print(f" OLLAMA_URL: {OLLAMA_URL}")
    print(f" MODEL_NAME_RESUME: {MODEL_NAME_RESUME}")

    test_titre = "La recherche agronomique levier de la résilience de l'agriculture marocaine"
    test_contenu = ("Les chercheurs de l'INRA ont développé de nouvelles variétés de céréales "
                     "résistantes à la sécheresse, augmentant les rendements de 15% dans les "
                     "zones arides du Maroc, après cinq années d'essais sur le terrain.")

    print("\n Génération du résumé...")
    resume = resumer_article_llama(test_titre, test_contenu, {})

    if resume:
        print(f"\n Résumé : {resume}")
    else:
        print("\n Erreur")