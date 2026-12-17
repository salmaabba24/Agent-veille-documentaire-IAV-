import json

def filtrer_articles(articles, mots_cles):
    
    articles_filtres = []
    
    for article in articles:
        titre = article['titre'].lower()
        resume = article['resume'].lower()
        
        if any(mot.lower() in titre or mot.lower() in resume for mot in mots_cles):
            articles_filtres.append(article)
    
    return articles_filtres

if __name__ == "__main__":
    with open('../config.json', 'r') as f:
        config = json.load(f)
    
    from collecte import collecter_tous_articles
    articles = collecter_tous_articles(config)
    
    print(f"Articles collectés : {len(articles)}")
    articles_filtres = filtrer_articles(articles, config['mots_cles'])
    print(f"Articles gardés : {len(articles_filtres)}")