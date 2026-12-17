import requests
from bs4 import BeautifulSoup
from datetime import datetime

def collecter_articles_inra():
    """
    Collecte les articles depuis le site de l'INRA via web scraping
    """
    url = "https://www.inra.org.ma/fr/documents-scientifiques-et-techniques"
    articles = []
    
    try:
        # 1. Télécharger la page HTML
        response = requests.get(url)
        response.raise_for_status()
        
        # 2. Analyser la page
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # 3. Chercher les articles dans la page
        # Cherche les blocs "views-row" qui contiennent les articles
        items = soup.find_all('div', class_='views-row')
        
        for item in items:
            # Cherche le lien dans l'élément
            link = item.find('a')
            if link:
                titre = link.text.strip()
                lien = link.get('href')
                
                # Nettoyer le titre (enlever "Lire la suite" et autres)
                if titre and titre != "Lire la suite" and len(titre) > 5:
                    # Construire l'URL complète
                    if lien and not lien.startswith('http'):
                        lien = f"https://www.inra.org.ma{lien}"
                    
                    articles.append({
                        "titre": titre,
                        "lien": lien,
                        "date": datetime.now().strftime("%Y-%m-%d"),
                        "resume": "",
                        "source": "INRA Maroc"
                    })
        
        print(f"    {len(articles)} articles collectés depuis INRA Maroc")
        return articles
        
    except Exception as e:
        print(f"    Erreur lors de la collecte INRA : {e}")
        return articles