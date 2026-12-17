import io
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

src = io.open("src/resume_llama.py", encoding="utf-8").read()
lines = src.splitlines()
start = next(i for i, l in enumerate(lines) if l.startswith("def nettoyer_resume"))
end = next(i for i in range(start + 1, len(lines)) if lines[i].strip() == "" or lines[i].startswith("def "))
func = "\n".join(lines[start:end])
ns = {"re": re, "PREAMBULES_A_SUPPRIMER": [
    r"^voici\s+un\s+r[ée]sum[ée]\s+professionnel\s+de\s+l['’]article\s*:?\s*",
    r"^voici\s+(un\s+|le\s+)?r[ée]sum[ée]\s*:?\s*",
    r"^r[ée]sum[ée]\s*:?\s*",
    r"^bien\s+s[uû]r[,.]?\s*",
    r"^\s*(je\s+suis\s+une\s+)?(ai\s+assistante|ai\s+assistant|int[ée]lligence\s+artificielle)\s*[.:\-]?\s*",
]}
exec(func, ns)
nettoyer_resume = ns["nettoyer_resume"]

cas = [
    "Je suis une IA assistante. Voici un résumé de l article sur la securite alimentaire.",
    "Je suis une IA assistante",
    "Title: Un titre\nSummary: Un contenu de resume de test.",
    "Voici le résumé : Ceci est un resume.",
    "Resume : Le resume fourni par le modele.",
    "Résumé : Le resume fourni par le modele.",
    "Bien sûr, voici le résumé.\nLe texte du resume.",
    "Bien sûr, voici le résumé.",
    "Le resume fourni par le modele est bon.",
    "Voici un résumé professionnel de l article.",
    "RÉSUMÉ : premier resume",
]

for c in cas:
    print("IN :", repr(c[:90]))
    print("OUT:", repr(nettoyer_resume(c)[:140]))
    print()