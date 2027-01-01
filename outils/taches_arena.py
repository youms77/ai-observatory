"""Meilleur modèle d'OpenAI, d'Anthropic et de Google pour chaque tâche, d'après les votes d'Arena.

Jeu de données : https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset (CC BY 4.0). Le site arena.ai, lui, interdit la lecture par script.
Affiche le texte à donner à « python -m agents --lire ADRESSE --depuis FICHIER ».

    python outils/taches_arena.py --telecharger     renouvelle data/brut/arena_*.parquet, puis calcule
    python outils/taches_arena.py                   calcule à partir des fichiers déjà là
"""
import sys
import urllib.request
from pathlib import Path

import pyarrow.parquet as pq

RACINE = Path(__file__).resolve().parent.parent
BRUT = RACINE / "data" / "brut"  # ces fichiers ne vont pas sur GitHub : ils se retéléchargent
BASE = "https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset/resolve/main/{}/latest-00000-of-00001.parquet"
# tâche affichée, fichier, catégorie
TACHES = [("Conversation", "text_style_control", "overall"), ("Creative writing", "text_style_control", "creative_writing"),
          ("Building web pages", "webdev", "overall"), ("Questions about documents", "document", "overall"),
          ("Questions about images", "vision_style_control", "overall"), ("Making images", "text_to_image", "overall")]
ENTREPRISES = {"openai": "OpenAI", "anthropic": "Anthropic", "google": "Google"}


def telecharger():
    for f in dict.fromkeys(f for _, f, _ in TACHES):
        with urllib.request.urlopen(BASE.format(f), timeout=60) as r:
            (BRUT / f"arena_{f}.parquet").write_bytes(r.read())


def meilleurs():
    sortie = []
    for tache, f, categorie in TACHES:
        lignes = [x for x in pq.read_table(BRUT / f"arena_{f}.parquet").to_pylist() if x["category"] == categorie]
        jour = max(x["leaderboard_publish_date"] for x in lignes)
        lignes = [x for x in lignes if x["leaderboard_publish_date"] == jour]
        for code, nom in ENTREPRISES.items():
            x = max((x for x in lignes if x["organization"] == code), key=lambda x: x["rating"], default=None)
            if x:
                sortie.append({"tache": tache, "entreprise": nom, "modele": x["model_name"], "score": round(x["rating"]), "bas": round(x["rating_lower"]),
                               "haut": round(x["rating_upper"]), "rang": x["rank"], "votes": int(x["vote_count"]), "date": jour})
    return sortie


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--telecharger" in sys.argv:
        telecharger()
    for x in meilleurs():
        print("{tache} | {entreprise} | {modele} | score {score} (from {bas} to {haut}) | rank {rang} among all models | {votes} votes | published {date}".format(**x))
