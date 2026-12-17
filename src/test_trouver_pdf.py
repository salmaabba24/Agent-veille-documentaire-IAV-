import requests
from bs4 import BeautifulSoup

HEADERS = {'User-Agent': 'Mozilla/5.0'}

def trouver_lien_pdf(soup):
    for a in soup.find_all('a', href=True):
        href = a['href']
        if '.pdf' in href.lower():
            if href.startswith('http'):
                return href
            elif href.startswith('/'):
                return f"https://www.inra.org.ma{href}"
    return None

url = "https://www.inra.org.ma/fr/content/nouvelles-obtentions-varietales-inra-2026-0"
response = requests.get(url, headers=HEADERS, verify=False)
soup = BeautifulSoup(response.content, 'html.parser')

pdf = trouver_lien_pdf(soup)
print(f"PDF trouvé : {pdf}")
