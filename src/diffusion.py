import json
import os
import re
from datetime import datetime

ARTEFACTS_RESUME = re.compile(
    r'(Exercise\s+1|TITLE\s*:|CONTENU\s*:|RÉPONS\s*:|Je\s+suis\s+une\s+AI|Je\s+suis\s+un\s+chat|Je\s+suis\s+une\s+chat)',
    re.IGNORECASE,
)


def nettoyer_resume_rapport(texte):
    """Garantit qu'un résumé affiché dans le rapport n'est pas une invite brute."""
    if not texte:
        return ""
    texte = re.sub(r'\s+', ' ', texte).strip()
    if ARTEFACTS_RESUME.search(texte):
        return ""
    return texte


def generer_rapport_html(articles, config):
    """
    Genere un rapport HTML a partir des articles
    """
    date_str = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    os.makedirs("rapports", exist_ok=True)
    nom_fichier = f"rapports/rapport_{date_str}.html"
    
    html = f"""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>Rapport de veille - {date_str}</title>
    <style>
        body {{ font-family: 'Segoe UI', sans-serif; max-width: 1000px; margin: 40px auto; padding: 20px; background: #f0f2f5; }}
        .header {{ background: linear-gradient(135deg, #1a3a2a, #2d5a3a); color: white; padding: 30px; border-radius: 12px; }}
        .article {{ background: white; padding: 20px; margin-bottom: 15px; border-radius: 10px; border-left: 5px solid #3498db; }}
        .badge-recommande {{ background: #27ae60; color: white; padding: 3px 14px; border-radius: 20px; font-size: 12px; }}
        .badge-a-lire {{ background: #f39c12; color: white; padding: 3px 14px; border-radius: 20px; font-size: 12px; }}
        .badge-score {{ background: #3498db; color: white; padding: 2px 12px; border-radius: 15px; font-size: 12px; }}
        .footer {{ text-align: center; color: #888; margin-top: 30px; padding: 20px; border-top: 1px solid #ddd; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Rapport de veille documentaire</h1>
        <p><strong>Date :</strong> {datetime.now().strftime("%d/%m/%Y a %H:%M")}</p>
        <p><strong>Sujet :</strong> {config.get('sujet', 'Securite alimentaire')}</p>
        <p><strong>Articles trouves :</strong> {len(articles)}</p>
    </div>
"""
    
    for i, a in enumerate(articles, 1):
        badge = ''
        if i == 1:
            badge = '<span class="badge-recommande">RECOMMANDE</span>'
        elif i == 2:
            badge = '<span class="badge-a-lire">A LIRE</span>'
        
        score = a.get('score', 0)
        score_badge = f'<span class="badge-score">Score : {score}</span>' if score > 0 else ''
        resume = nettoyer_resume_rapport(a.get('resume_ia'))
        if not resume:
            resume = nettoyer_resume_rapport(a.get('resume'))
        if not resume:
            resume = "Résumé non disponible"
        
        html += f"""
    <div class="article">
        <h3>{i}. {a.get('titre', 'Titre inconnu')} {badge} {score_badge}</h3>
        <p><strong>Source :</strong> {a.get('source', 'Source inconnue')} | <strong>Date :</strong> {a.get('date', 'Date inconnue')}</p>
        <p>{resume}</p>
        <a href="{a.get('lien', '#')}" target="_blank">Lire l'article original</a>
    </div>
"""
    
    html += """
    <div class="footer">
        <p>Rapport genere automatiquement par l'Agent de veille documentaire</p>
    </div>
</body>
</html>
"""
    
    with open(nom_fichier, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"   Rapport genere : {nom_fichier}")
    return nom_fichier


def generer_json_interface(articles, config):
    """
    Genere un fichier JSON pour l'interface web
    """
    # Chemin absolu vers interface/
    src_dir = os.path.dirname(__file__)
    interface_dir = os.path.join(src_dir, '..', 'interface')
    os.makedirs(interface_dir, exist_ok=True)
    
    nom_fichier = os.path.join(interface_dir, "articles.json")
    
    # Nettoyer les resumes pour enlever les caracteres de controle
    articles_clean = []
    for a in articles:
        article_clean = {
            "titre": a.get('titre', 'Titre inconnu'),
            "lien": a.get('lien', '#').strip(),
            "date": a.get('date', ''),
            "resume": a.get('resume', ''),
            "source": a.get('source', 'INRA Maroc'),
            "score": a.get('score', 0)
        }
        # Nettoyer le resume IA
        resume_ia = a.get('resume_ia', '')
        if resume_ia:
            # Nettoyer les caracteres de controle
            resume_ia = resume_ia.replace('\n', ' ').replace('\r', ' ').replace('\t', ' ')
            # Nettoyer les espaces multiples
            resume_ia = re.sub(r'\s+', ' ', resume_ia).strip()
            # Limiter la taille
            if len(resume_ia) > 500:
                resume_ia = resume_ia[:500] + "..."
        article_clean["resume_ia"] = resume_ia
        articles_clean.append(article_clean)
    
    data = {
        "sujet": config.get('sujet', 'Securite alimentaire'),
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "articles": articles_clean
    }
    
    with open(nom_fichier, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"   JSON genere : {nom_fichier}")
    return nom_fichier


if __name__ == "__main__":
    from collecte import collecter_tous_articles
    from filtrage import filtrer_articles
    from recommandation import recommander_articles
    
    with open('../config.json', 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    articles = collecter_tous_articles(config)
    articles_filtres = filtrer_articles(articles, config.get('mots_cles', []))
    articles_tries = recommander_articles(articles_filtres, config.get('mots_cles', []))
    
    generer_rapport_html(articles_tries, config)
    generer_json_interface(articles_tries, config)