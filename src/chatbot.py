# -*- coding: utf-8 -*-
import json
import os
import chromadb
from sentence_transformers import SentenceTransformer
from datetime import datetime

class ChatbotVeille:
    def __init__(self):
        # Charger le modèle d'embeddings
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Utiliser un chemin absolu pour ChromaDB
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        chroma_path = os.path.join(base_dir, 'data', 'chromadb')
        os.makedirs(chroma_path, exist_ok=True)
        
        # Initialiser ChromaDB
        self.client = chromadb.PersistentClient(path=chroma_path)
        self.collection = self.client.get_or_create_collection(
            name="articles_veille",
            metadata={"hnsw:space": "cosine"}
        )
        
        # Charger la configuration
        config_path = os.path.join(base_dir, 'config.json')
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
        except FileNotFoundError:
            self.config = {"sujet": "Securite alimentaire", "mots_cles": []}
        
        print(f"📌 ChromaDB chargé avec {self.collection.count()} articles")
    
    def indexer_articles(self, articles):
        if not articles:
            print(" Aucun article à indexer")
            return 0
        
        try:
            existing = self.collection.get()
            if existing and existing.get('ids'):
                self.collection.delete(ids=existing['ids'])
                print(f"    {len(existing['ids'])} anciens articles supprimés")
        except Exception as e:
            print(f"    ℹ️ Pas de nettoyage nécessaire : {e}")
        
        ids, docs, metas, embs = [], [], [], []
        
        for i, a in enumerate(articles):
            ids.append(f"art_{i}_{datetime.now().timestamp()}")
            texte = f"{a.get('titre', '')} {a.get('resume', '')} {a.get('resume_ia', '')}"
            docs.append(texte)
            
            metas.append({
                "titre": a.get('titre', 'Titre inconnu'),
                "source": a.get('source', 'INRA'),
                "date": a.get('date', ''),
                "lien": a.get('lien', ''),
                "score": str(a.get('score', 0)),
                "resume": a.get('resume_ia', a.get('resume', ''))
            })
            
            embs.append(self.model.encode(texte).tolist())
        
        try:
            self.collection.add(ids=ids, documents=docs, metadatas=metas, embeddings=embs)
            print(f"    {len(articles)} articles indexés dans ChromaDB")
            return len(articles)
        except Exception as e:
            print(f"   ❌ Erreur d'indexation : {e}")
            return 0
    
    SEUIL_PERTINENCE = 0.85

    def rechercher_articles(self, question, n_results=3):
        try:
            print(f" Recherche de : '{question}'")
            print(f" [DEBUG] Collection: {self.collection.name}, id: {self.collection.id}, count: {self.collection.count()}")
            
            q_emb = self.model.encode(question).tolist()
            
            results = self.collection.query(
                query_embeddings=[q_emb], 
                n_results=n_results
            )
            
            if not results or not results['ids'] or not results['ids'][0]:
                print(" Aucun résultat trouvé dans ChromaDB")
                return []
            
            articles = []
            for i in range(len(results['ids'][0])):
                distance = results['distances'][0][i]
                if distance > self.SEUIL_PERTINENCE:
                    continue
                meta = results['metadatas'][0][i]
                articles.append({
                    "titre": meta.get('titre', 'Titre inconnu'),
                    "source": meta.get('source', 'Source inconnue'),
                    "date": meta.get('date', ''),
                    "lien": meta.get('lien', ''),
                    "score": meta.get('score', '0'),
                    "resume": meta.get('resume', 'Résumé non disponible'),
                    "distance": round(distance, 3)
                })
                print(f"    {i+1}. {articles[-1]['titre'][:50]}... (dist: {distance:.3f})")
            
            if not articles:
                print(" Aucun résultat suffisamment pertinent")
            else:
                print(f" {len(articles)} résultats pertinents trouvés")
            
            return articles
            
        except Exception as e:
            print(f" Erreur de recherche : {e}")
            import traceback
            traceback.print_exc()
            return []


# Test rapide
if __name__ == "__main__":
    print(" Test du chatbot...")
    chatbot = ChatbotVeille()
    
    question = "Qu'est-ce que la sécurité alimentaire ?"
    print(f"\n Question : {question}")
    print("="*50)
    
    articles = chatbot.rechercher_articles(question, n_results=3)
    
    if articles:
        print(f"\n {len(articles)} articles trouvés :")
        for i, a in enumerate(articles, 1):
            print(f"\n{i}. {a.get('titre', 'Sans titre')}")
            print(f"   Source : {a.get('source', 'Inconnue')}")
            print(f"   Résumé : {a.get('resume', 'Résumé non disponible')[:150]}...")
    else:
        print("\n Aucun article trouvé.")