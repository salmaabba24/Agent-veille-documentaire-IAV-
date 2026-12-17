import requests, urllib3, re
from bs4 import BeautifulSoup
urllib3.disable_warnings()

URL = 'https://www.inra.org.ma/fr/content/la-recherche-agronomique-levier-de-la-resilience-de-lagriculture-marocaine-3'
r = requests.get(URL, timeout=30, verify=False)
print('status', r.status_code, 'len', len(r.text))
soup = BeautifulSoup(r.text, 'html.parser')
main = soup.find('article') or soup.find('main') or soup.find('div', class_='content')
print('main found:', main is not None)
if main is None:
    for c in soup.find_all(class_='content'):
        print('div.content:', c.name, c.get('class'), len(c.get_text()))
        break
if main is not None:
    print('links:', len(main.find_all('a', href=True)))
    pdfs = [a['href'] for a in main.find_all('a', href=True) if '.pdf' in a['href'].lower()]
    print('pdfs:', len(pdfs))
    for p in pdfs[:5]:
        print(' ', p[:150])