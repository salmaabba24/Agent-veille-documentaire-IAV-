import json
from datetime import datetime

def recommander_articles(articles, mots_cles):
    """
    Classe les articles du plus pertinent au moins pertinent
    """
    for article in articles:
        score = 0
        
        # Mots-clés dans le titre (+10)
        titre = article['titre'].lower()
        for mot in mots_cles:
            if mot.lower() in titre:
                score += 10
        
        # Mots-clés dans le résumé (+3)
        resume = article['resume'].lower()
        for mot in mots_cles:
            if mot.lower() in resume:
                score += 3
        
        # Récence (+5 si <7 jours, +3 si <30 jours)
        try:
            date = datetime.strptime(article['date'], "%Y-%m-%d")
            jours = (datetime.now() - date).days
            if jours < 7:
                score += 5
            elif jours < 30:
                score += 3
        except:
            pass
        
        article['score'] = score
    
    return sorted(articles, key=lambda x: x['score'], reverse=True)

if __name__ == "__main__":
    from collecte import collecter_tous_articles
    from filtrage import filtrer_articles
    
    with open('../config.json', 'r') as f:
        config = json.load(f)
    
    articles = collecter_tous_articles(config)
    articles_filtres = filtrer_articles(articles, config['mots_cles'])
    articles_tries = recommander_articles(articles_filtres, config['mots_cles'])
    
    print("\n⭐ Classement :")
    for i, a in enumerate(articles_tries, 1):
        print(f"   {i}. {a['titre'][:60]} (Score: {a['score']})")