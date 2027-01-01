"""Télécharge un fichier de données dans data/brut/, sans le modifier. Seuls les sites permis par agents/ sont ouverts.

Exemple : python outils/telecharger.py https://ourworldindata.org/grapher/xxx.csv owid_xxx_2027-01-01.csv
"""
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))
from agents.config import charger  # noqa: E402
from agents.lecture import hotes_permis  # noqa: E402
from agents.reseau import Reseau  # noqa: E402

if __name__ == "__main__":
    url, nom = sys.argv[1:3]
    cible = RACINE / "data" / "brut" / nom
    if cible.exists():
        sys.exit(f"{nom} existe déjà : un téléchargement d'origine ne se remplace pas")
    texte = Reseau(charger()["collecte"]).lire(url, hotes_permis())
    cible.write_text(texte, encoding="utf-8", newline="")
    print(f"{len(texte)} caractères dans data/brut/{nom}")
