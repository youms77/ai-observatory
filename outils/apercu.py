"""Construit dist/ avec le brouillon d'un lot, avant sa vérification. data/ ne change pas.

Exemple : python outils/apercu.py monde-1      (puis python build.py pour revenir aux données publiées)
"""
import datetime as dt
import shutil
import sys
import tempfile
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))
import build  # noqa: E402
from agents.collecte import DOSSIER, ecrire_json, lire_json  # noqa: E402
from agents.publication import dossier_du_lot, elements, integrer  # noqa: E402

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as t:
        copie = Path(t) / "data"
        shutil.copytree(RACINE / "data", copie, ignore=shutil.ignore_patterns("brut"))
        for p in (DOSSIER / "photos" / "pret").glob("*.jpg"):
            shutil.copy2(p, copie / "images" / p.name)
        for f, x in elements(lire_json(dossier_du_lot(sys.argv[1]) / "brouillon.json", {})):
            liste = lire_json(copie / f"{f}.json", [])
            integrer(liste, x, dt.date.today().isoformat(), f)
            ecrire_json(copie / f"{f}.json", liste)
        print("Aperçu :", build.assembler(build.charger(copie), copie))
