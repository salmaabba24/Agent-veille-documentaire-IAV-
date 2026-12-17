# src/config.py
import os
from dotenv import load_dotenv

# Charger les variables depuis .env
load_dotenv()

# Variables d'environnement
OLLAMA_URL = os.getenv('OLLAMA_URL', 'http://localhost:11434')
MODEL_NAME = os.getenv('MODEL_NAME', 'phi')
MODEL_NAME_RESUME = os.getenv('MODEL_NAME_RESUME', 'llama3.2:3b')

print(f"📌 Modèle chatbot : {MODEL_NAME}")
print(f"📌 Modèle résumé : {MODEL_NAME_RESUME}")