# -*- coding: utf-8 -*-
import requests
import json
import ssl
import feedparser
import urllib.parse
import re
import io
import time
from bs4 import BeautifulSoup
from datetime import datetime

# Désactiver la vérification SSL
ssl._create_default_https_context = ssl._create_unverified_context
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ===== PDF EXTRACTION =====
try:
    import pdfplumber
    PDFPLUMBER_DISPONIBLE = True
except ImportError:
    PDFPLUMBER_DISPONIBLE = False
    print("⚠️ pdfplumber non installé. Installez : pip install pdfplumber")

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                  '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept-Language': 'fr-FR,fr;q=0.9,en;q=0.8',
}


def trouver_lien_pdf(soup):
    """Cherche un lien vers un fichier PDF sur la page (balises a, iframe, object, embed, data-*)."""
    candidates = []

    for a in soup.find_all('a', href=True):
        href = a['href'].strip()
        if ('.pdf' in href.lower() or
            '/sites/default/files/' in href or
            'publications' in href or
            'Document%20technique' in href or
            'download' in href.lower() or
            'telecharger' in href.lower()):
            candidates.append(href)

    for tag in soup.find_all(['iframe', 'object', 'embed']):
        for attr in ['src', 'data', 'href']:
            value = tag.get(attr, '').strip()
            if value and ('.pdf' in value.lower() or 'files' in value.lower()):
                candidates.append(value)

    for tag in soup.find_all():
        for attr in tag.attrs:
            if attr.startswith('data-') and tag[attr]:
                val = str(tag[attr]).strip()
                if '.pdf' in val.lower() or 'files' in val.lower():
                    candidates.append(val)

    for script in soup.find_all('script'):
        if script.string:
            matches = re.findall(r'https?://[^\s\"\']+\.pdf[^\s\"\']*', script.string, re.IGNORECASE)
            candidates.extend(matches)

    for href in candidates:
        if href.startswith('http'):
            return href
        elif href.startswith('/'):
            return f"https://www.inra.org.ma{href}"
        elif href.startswith('//'):
            return f"https:{href}"
    return None


def extraire_texte_pdf(url_pdf, max_pages=10, timeout=30):
    """Télécharge un PDF et en extrait le texte."""
    if not PDFPLUMBER_DISPONIBLE:
        return ""
    try:
        print(f"       📥 Téléchargement du PDF...")
        response = requests.get(url_pdf, headers=HEADERS, verify=False, timeout=timeout)
        
        if response.status_code != 200:
            print(f"       ❌ PDF inaccessible (status {response.status_code})")
            return ""

        print(f"       📄 Extraction du texte...")
        texte_total = ""
        with pdfplumber.open(io.BytesIO(response.content)) as pdf:
            total_pages = min(len(pdf.pages), max_pages)
            for i, page in enumerate(pdf.pages[:total_pages]):
                texte_page = page.extract_text() or ""
                if texte_page:
                    texte_total += texte_page + " "
                    if (i + 1) % 3 == 0:
                        print(f"          Page {i+1}/{total_pages} extraite")

        texte_total = re.sub(r'\s+', ' ', texte_total).strip()
        print(f"       ✅ Texte extrait : {len(texte_total)} caractères")
        return texte_total[:3000]

    except Exception as e:
        print(f"       ❌ Erreur extraction PDF : {e}")
        return ""

def recuperer_contenu_article(url, timeout=30):
    """Récupère le contenu d'un article (PDF prioritaire) - VERSION TESTÉE."""
    if not url or url == '#':
        return ""

    try:
        response = requests.get(url, headers=HEADERS, verify=False, timeout=timeout)
        response.encoding = 'utf-8'
        soup = BeautifulSoup(response.content, 'html.parser', from_encoding='utf-8')

        # ===== MÉTHODE TESTÉE : Chercher le PDF =====
        lien_pdf = trouver_lien_pdf(soup)
        if lien_pdf:
            print(f"       PDF détecté : {lien_pdf[:80]}...")

            # ===== EXTRAIRE LE PDF avec retry =====
            if PDFPLUMBER_DISPONIBLE:
                max_essais = 3
                for essai in range(max_essais):
                    try:
                        print(f"       📥 Téléchargement du PDF (essai {essai+1}/{max_essais})...")
                        pdf_response = requests.get(lien_pdf, headers=HEADERS, verify=False, timeout=timeout)

                        if pdf_response.status_code == 200:
                            print(f"       📄 Extraction du texte...")
                            texte_total = ""
                            with pdfplumber.open(io.BytesIO(pdf_response.content)) as pdf:
                                for page in pdf.pages[:10]:
                                    texte_page = page.extract_text() or ""
                                    if texte_page:
                                        texte_total += texte_page + " "

                            texte_total = re.sub(r'\s+', ' ', texte_total).strip()
                            if len(texte_total) > 100:
                                print(f"       ✅ Texte extrait : {len(texte_total)} caractères")
                                return texte_total[:3000]
                            else:
                                print(f"       ⚠️ PDF extrait mais texte trop court ({len(texte_total)} car.)")
                                if essai < max_essais - 1:
                                    time.sleep(1)
                                    continue
                        else:
                            print(f"       ❌ PDF inaccessible (status {pdf_response.status_code})")
                            if essai < max_essais - 1:
                                time.sleep(1)
                                continue

                    except Exception as e:
                        print(f"       ❌ Erreur PDF essai {essai+1} : {e}")
                        if essai < max_essais - 1:
                            time.sleep(1)
                            continue
                        raise
            else:
                print("       ⚠️ pdfplumber non installé")

        # ===== FALLBACK HTML : Nettoyer avant extraction =====
        for tag in soup.find_all(['nav', 'header', 'footer', 'aside', 'script', 'style', 'noscript']):
            tag.decompose()

        contenu_div = (
            soup.find('div', class_='content') or
            soup.find('div', class_='field--name-body') or
            soup.find('div', class_='node__content') or
            soup.find('div', class_='field-item') or
            soup.find('article') or
            soup.find('main')
        )

        if contenu_div:
            texte = contenu_div.get_text(separator=' ', strip=True)
            texte = re.sub(r'\s+', ' ', texte).strip()
            if len(texte) > 50:
                print(f"       ✅ Contenu HTML récupéré ({len(texte)} caractères)")
                return texte[:3000]

        # ===== FALLBACK FINAL : Tout le texte nettoyé =====
        texte = soup.get_text(separator=' ', strip=True)
        texte = re.sub(r'\s+', ' ', texte).strip()
        if len(texte) > 100:
            print(f"       ⚠️ Fallback - texte nettoyé ({len(texte)} caractères)")
            return texte[:3000]

        print("       ❌ Aucun contenu trouvé")
        return ""

    except Exception as e:
        print(f"       ❌ Erreur : {e}")
        return ""

def extraire_date_inra(soup, lien):
    """Tente d'extraire la date de publication d'un article INRA depuis sa page HTML."""
    from datetime import datetime
    import re
    # Chercher dans les balises time, meta date, ou texte contenant une date
    for tag in soup.find_all(['time', 'span', 'div'], class_=True):
        cls = ' '.join(tag.get('class', []))
        if any(m in cls.lower() for m in ['date', 'published', 'created', 'posted']):
            texte = tag.get_text(strip=True)
            if texte:
                m = re.search(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}[/-]\d{1,2}[/-]\d{1,2})', texte)
                if m:
                    return m.group(1)
    # Meta tags
    for meta in soup.find_all('meta'):
        if meta.get('property') in ('article:published_time',) or meta.get('name') in ('date', 'publication_date'):
            contenu = meta.get('content', '')
            if contenu:
                m = re.search(r'(\d{4}[/-]\d{1,2}[/-]\d{1,2})', contenu)
                if m:
                    return m.group(1)[:10]
    return ""


def collecter_articles_inra(url):
    """Collecte les articles INRA avec récupération du contenu complet."""
    articles = []
    try:
        print(f"   📡 Connexion à {url}...")
        response = requests.get(url, headers=HEADERS, verify=False, timeout=30)
        response.encoding = 'utf-8'
        soup = BeautifulSoup(response.content, 'html.parser', from_encoding='utf-8')
        
        # ===== MÉTHODE 1 : Chercher dans les div views-row =====
        items = soup.find_all('div', class_='views-row')
        
        if items:
            for item in items:
                link = item.find('a')
                if link:
                    titre = link.text.strip()
                    href = link.get('href')
                    
                    if titre and len(titre) > 5 and "Lire la suite" not in titre:
                        if href:
                            href = href.strip()
                            if href.startswith('/'):
                                href = f"https://www.inra.org.ma{href}"
                            
                            articles.append({
                                "titre": titre,
                                "lien": href,
                                "date": extraire_date_inra(item, href),
                                "resume": "",
                                "source": "INRA Maroc",
                                "methode": "scraping"
                            })
        
        # ===== MÉTHODE 2 : Chercher les liens avec /content/ et des mots-clés =====
        if not articles:
            print("   ⚠️ Méthode 1 échouée, essai méthode 2...")
            mots_cles_inra = ['variétale', 'guide', 'synthèse', 'congrès', 'oasis', 
                            'palmier', 'dattier', 'méjhoul', 'catalogue', 'recherche', 
                            'résilience', 'agriculture', 'production', 'irrigation',
                            'qualité', 'sécurité', 'alimentaire', 'agronomique']
            
            for a in soup.find_all('a', href=True):
                href = a.get('href', '').strip()
                titre = a.get_text(strip=True)
                
                if href and titre and len(titre) > 10:
                    if any(mot.lower() in titre.lower() for mot in mots_cles_inra):
                        if '/content/' in href or '/document/' in href:
                            if href.startswith('/'):
                                href = f"https://www.inra.org.ma{href}"
                            
                            articles.append({
                                "titre": titre,
                                "lien": href,
                                "date": extraire_date_inra(a, href),
                                "resume": "",
                                "source": "INRA Maroc",
                                "methode": "scraping"
                            })
         
        # Dédoublonnage
        vus = set()
        articles_uniques = []
        for a in articles:
            if a['titre'] not in vus:
                vus.add(a['titre'])
                articles_uniques.append(a)
        articles = articles_uniques
        
        print(f"   ✅ {len(articles)} articles collectés depuis INRA Maroc")
        
        # ===== RÉCUPÉRATION DU CONTENU COMPLET =====
        if articles:
            print("   📖 Récupération du contenu complet de chaque article...")
            for i, a in enumerate(articles, 1):
                print(f"      [{i}/{len(articles)}] {a['titre'][:55]}...")
                contenu = recuperer_contenu_article(a['lien'])
                if contenu:
                    a['resume'] = contenu
                time.sleep(1.5)
        
        return articles
        
    except Exception as e:
        print(f"   ❌ Erreur lors de la collecte INRA : {e}")
        return articles


def collecter_articles_rss(url, limit=15, source_name="RSS"):
    """Collecte les articles depuis un flux RSS générique."""
    articles = []
    try:
        print(f"    📡 Lecture du flux RSS : {url}")
        feed = feedparser.parse(url)
        
        if not feed.entries:
            print("    Aucun article dans ce flux RSS")
            return articles
        
        for entry in feed.entries[:limit]:
            titre = entry.get('title', 'Titre non disponible')
            lien = entry.get('link', '')
            date = entry.get('published', entry.get('updated', datetime.now().strftime("%Y-%m-%d")))
            resume = entry.get('summary', entry.get('description', ''))
            if resume:
                soup = BeautifulSoup(resume, 'html.parser')
                resume = soup.get_text().strip()
            
            articles.append({
                "titre": titre,
                "lien": lien,
                "date": date,
                "resume": resume[:500] if resume else "",
                "source": source_name,
                "methode": "rss"
            })
        
        print(f"    {len(articles)} articles collectés depuis {source_name}")
        return articles
        
    except Exception as e:
        print(f"    Erreur RSS : {e}")
        return articles


def collecter_articles_pubmed(query, limit=15):
    """Collecte les articles depuis PubMed (API E-utilities) avec résumés."""
    articles = []
    try:
        print(f"    📡 Recherche PubMed : {query}")
        
        # Étape 1 : rechercher les IDs
        search_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
        params = {
            "db": "pubmed",
            "term": query,
            "retmode": "json",
            "retmax": str(limit)
        }
        response = requests.get(search_url, params=params, timeout=30, verify=False)
        
        if response.status_code != 200:
            print(f"    Erreur PubMed search : {response.status_code}")
            return articles
        
        search_data = response.json()
        ids = search_data.get("esearchresult", {}).get("idlist", [])
        
        if not ids:
            print("    Aucun article trouvé sur PubMed")
            return articles
        
        # Étape 2 : récupérer les détails avec résumés
        fetch_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
        params = {
            "db": "pubmed",
            "id": ",".join(ids[:limit]),
            "retmode": "xml"
        }
        response = requests.get(fetch_url, params=params, timeout=30, verify=False)
        
        if response.status_code != 200:
            print(f"    Erreur PubMed fetch : {response.status_code}")
            return articles
        
        # Parser le XML
        import xml.etree.ElementTree as ET
        root = ET.fromstring(response.content)
        
        ns = {'pubmed': 'http://www.ncbi.nlm.nih.gov/pubmed'}
        
        for article in root.findall('.//PubmedArticle'):
            titre_elem = article.find('.//ArticleTitle')
            titre = titre_elem.text if titre_elem is not None else ''
            
            if not titre:
                continue
            
            # Récupérer le résumé
            resume = ''
            abstract_elem = article.find('.//Abstract/AbstractText')
            if abstract_elem is not None:
                resume = abstract_elem.text or ''
            
            # Récupérer le lien
            lien = ''
            for id_elem in article.findall('.//ArticleId'):
                id_type = id_elem.get('IdType', '')
                if id_type == 'doi':
                    lien = f"https://doi.org/{id_elem.text}"
                    break
                elif id_type == 'pmid':
                    lien = f"https://pubmed.ncbi.nlm.nih.gov/{id_elem.text}/"
                    break
            
            # Récupérer la date
            date = ''
            year_elem = article.find('.//PubDate/Year')
            if year_elem is not None:
                date = year_elem.text
            
            articles.append({
                "titre": titre,
                "lien": lien,
                "date": date or datetime.now().strftime("%Y-%m-%d"),
                "resume": resume[:500] if resume else "",
                "source": "PubMed",
                "methode": "api"
            })
        
        print(f"    {len(articles)} articles collectés depuis PubMed")
        return articles
        
    except Exception as e:
        print(f"    Erreur PubMed : {e}")
        return articles


def normaliser_champ(valeur):
    """Normalise un champ qui peut être une liste, un dict ou une valeur simple."""
    if isinstance(valeur, list):
        return str(valeur[0]) if valeur else ''
    elif isinstance(valeur, dict):
        return str(valeur.get('value', valeur.get('text', next(iter(valeur.values()), ''))))
    return str(valeur) if valeur else ''

def collecter_articles_api(url, limit=15):
    """Collecte les articles depuis une API JSON générique."""
    articles = []
    try:
        print(f"    📡 Appel API : {url}")
        response = requests.get(url, headers=HEADERS, verify=False, timeout=30)
        
        if response.status_code != 200:
            print(f"    Erreur API : {response.status_code}")
            return articles
        
        data = response.json()
        
        # Gérer les wrappers courants (ex: Crossref utilise {"message": {...}})
        if isinstance(data, dict):
            if 'message' in data and isinstance(data['message'], dict):
                data = data['message']
            
            for key in ['results', 'records', 'data', 'items', 'articles', 'works']:
                if key in data and isinstance(data[key], list):
                    data = data[key]
                    break
            else:
                if not data:
                    print("    Réponse API vide")
                    return articles
                data = [data]
        
        if not isinstance(data, list):
            print("    Format API inattendu")
            return articles
        
        for item in data[:limit]:
            if not isinstance(item, dict):
                continue
            
            try:
                titre = normaliser_champ(item.get('title', item.get('titre', item.get('name', ''))))
                if not titre:
                    continue
                
                lien = item.get('link', item.get('url', item.get('href', item.get('URI', ''))))
                if not lien:
                    lien = item.get('resource', {}).get('primary', {}).get('URL', '')
                if not lien:
                    lien = item.get('DOI', item.get('doi', ''))
                    if lien and not lien.startswith('http'):
                        lien = f"https://doi.org/{lien}"
                
                date = item.get('date', item.get('published', item.get('pubDate', datetime.now().strftime("%Y-%m-%d"))))
                date_str = normaliser_champ(date) if date else datetime.now().strftime("%Y-%m-%d")
                if date_str and len(date_str) >= 10:
                    date_str = date_str[:10]
                
                resume = item.get('abstract', item.get('summary', item.get('description', item.get('resume', ''))))
                resume_str = normaliser_champ(resume) if resume else ''
                
                articles.append({
                    "titre": titre,
                    "lien": lien,
                    "date": date_str,
                    "resume": resume_str[:500] if resume_str else "",
                    "source": "API",
                    "methode": "api"
                })
            except Exception as e:
                print(f"      ⚠️ Item API ignoré : {e}")
                continue
        
        print(f"    {len(articles)} articles collectés depuis API")
        return articles
        
    except Exception as e:
        print(f"    Erreur API : {e}")
        return articles


def collecter_articles_hal(url, limit=10):
    """Collecte les articles depuis l'API HAL (format : response.docs)."""
    articles = []
    separator = '&' if '?' in url else '?'
    hal_url = f"{url}{separator}fl=title_s,abstract_s,producedDateY,uri_s,docid"
    try:
        print(f"    📡 Appel API HAL : {hal_url}")
        response = requests.get(hal_url, headers=HEADERS, timeout=30, verify=False)
        if response.status_code != 200:
            print(f"    Erreur HAL : {response.status_code}")
            return articles

        data = response.json()
        docs = data.get('response', {}).get('docs', [])
        if not docs:
            print("    Aucun article dans la réponse HAL")
            return articles

        for doc in docs[:limit]:
            titres = doc.get('title_s') or []
            if isinstance(titres, str):
                titres = [titres]
            titre = next((t for t in titres if t), '')
            resumes = doc.get('abstract_s') or []
            if isinstance(resumes, str):
                resumes = [resumes]
            resume = next((r for r in resumes if r), '')
            lien = doc.get('uri_s') or ''
            date = doc.get('producedDateY') or ''

            articles.append({
                "titre": titre or "Titre non disponible",
                "lien": lien,
                "date": str(date)[:10] if date else datetime.now().strftime("%Y-%m-%d"),
                "resume": resume[:3000] if resume else "",
                "source": "HAL",
                "methode": "api"
            })

        print(f"    {len(articles)} articles collectés depuis HAL")
    except Exception as e:
        print(f"    Erreur HAL : {e}")
    return articles


def collecter_tous_articles(config):
    """Collecte les articles depuis toutes les sources configurées."""
    tous_articles = []
    
    for source_name, source_config in config["sources"].items():
        print(f" 📡 Collecte des articles de {source_name}...")
        
        if isinstance(source_config, dict):
            url = source_config.get("url", "")
            actif = source_config.get("actif", True)
            methode = source_config.get("methode", "scraping")
            if not actif:
                print(f"    Source {source_name} désactivée")
                continue
        else:
            url = source_config
            methode = "scraping"
        
        if "HAL" in source_name:
            articles = collecter_articles_hal(url)
        elif methode == "api":
            articles = collecter_articles_api(url)
        elif methode == "rss":
            articles = collecter_articles_rss(url, source_name=source_name)
        elif "pubmed" in source_name.lower():
            articles = collecter_articles_pubmed("food security agriculture", limit=15)
        else:
            articles = collecter_articles_inra(url)
        
        tous_articles.extend(articles)
        print(f"   Total : {len(tous_articles)} articles collectés")
    
    return tous_articles


if __name__ == "__main__":
    with open('../config.json', 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    articles = collecter_tous_articles(config)
    print(f"\n📊 Total : {len(articles)} articles collectés")
    
    if articles:
        for i, a in enumerate(articles, 1):
            contenu_len = len(a.get('resume', ''))
            print(f"   {i}. {a['titre'][:60]}... ({a['source']}) - contenu: {contenu_len} car.")
    else:
        print("   ❌ Aucun article collecté.")