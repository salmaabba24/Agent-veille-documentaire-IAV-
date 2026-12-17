# -*- coding: utf-8 -*-
import requests
from bs4 import BeautifulSoup
import re

HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

# Tester plusieurs articles INRA
urls = [
    "https://www.inra.org.ma/fr/content/nouvelles-obtentions-varietales-inra-2026-0",
    "https://www.inra.org.ma/fr/content/la-recherche-agronomique-levier-de-la-resilience-de-lagriculture-marocaine-3",
    "https://www.inra.org.ma/fr/content/guide-pour-conduire-les-essais-de-demonstration-0"
]

for url in urls:
    print("=" * 60)
    print(f"🔍 Analyse de : {url}")
    print("=" * 60)
    
    response = requests.get(url, headers=HEADERS, verify=False, timeout=30)
    soup = BeautifulSoup(response.content, 'html.parser', from_encoding='utf-8')
    
    # 1. Chercher tous les liens
    print("\n📄 Tous les liens avec 'pdf', 'files', 'download' :")
    for a in soup.find_all('a', href=True):
        href = a['href']
        if any(mot in href.lower() for mot in ['.pdf', 'sites/default/files', 'download', 'telecharger']):
            print(f"   ✅ {href}")
    
    # 2. Chercher dans les balises <iframe> et <object>
    print("\n🖥️ Balises iframe/object :")
    for iframe in soup.find_all(['iframe', 'object', 'embed']):
        for attr in ['src', 'data', 'href']:
            value = iframe.get(attr, '')
            if value and ('.pdf' in value.lower() or 'files' in value):
                print(f"   ✅ {value}")
    
    # 3. Chercher dans les attributs data-*
    print("\n📦 Attributs data-* :")
    for tag in soup.find_all():
        for attr in tag.attrs:
            if attr.startswith('data-') and tag[attr] and ('.pdf' in str(tag[attr]).lower() or 'files' in str(tag[attr])):
                print(f"   ✅ {attr}={tag[attr]}")
    
    # 4. Chercher dans le code JavaScript
    print("\n📜 JavaScript avec PDF/files :")
    for script in soup.find_all('script'):
        if script.string:
            if 'pdf' in script.string.lower() or 'files' in script.string.lower():
                print(f"   ✅ Trouvé dans script : {script.string[:100]}...")
    
    print("\n" + "=" * 60)