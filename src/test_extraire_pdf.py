# -*- coding: utf-8 -*-
import requests
import io
import pdfplumber

HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

url_pdf = "https://www.inra.org.ma/sites/default/files/publications/Document%20technique%20et%20scientique/LIVRET%20VARI%C3%89T%C3%89S%202026%20.pdf"

print(f"📥 Téléchargement du PDF : {url_pdf}")

response = requests.get(url_pdf, headers=HEADERS, verify=False, timeout=30)

if response.status_code == 200:
    print(f"✅ PDF téléchargé ({len(response.content)} octets)")
    
    with pdfplumber.open(io.BytesIO(response.content)) as pdf:
        texte = ""
        for i, page in enumerate(pdf.pages[:3]):
            texte_page = page.extract_text() or ""
            if texte_page:
                texte += texte_page + " "
                print(f"   Page {i+1} : {len(texte_page)} caractères")
        
        print(f"\n📝 Texte extrait (premiers 500 caractères) :")
        print(texte[:500])
else:
    print(f"❌ Erreur : {response.status_code}")