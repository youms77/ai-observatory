"""Prépare une photo de Wikimedia Commons pour le site : taille, licence et crédit.

1. python -I outils/photo_commons.py 1920 collecte/photos "Titre exact sur Commons.jpg|nom-du-fichier"
2. python -m agents --photo nom-du-fichier        écrit collecte/photos/pret/<nom>.jpg et affiche le crédit
"""
import json
import re

from PIL import Image, ImageOps

from .collecte import DOSSIER

LARGEUR, QUALITE = 1600, 76
LICENCES = re.compile(r"(CC0|CC BY(-SA)? \d\.\d|Public domain)\b", re.I)  # ni NC, ni ND
DOMAINE_PUBLIC = "https://creativecommons.org/publicdomain/mark/1.0/"


def preparer(nom, dossier=DOSSIER / "photos"):
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", nom):
        raise ValueError("nom attendu : minuscules, chiffres et tirets")
    fiche = json.loads((dossier / f"{nom}.json").read_text(encoding="utf-8"))
    if not LICENCES.match(fiche["licence"]) or re.search(r"\b(NC|ND)\b", fiche["licence"]):
        raise ValueError(f"licence non acceptée : {fiche['licence'] or 'absente'}")
    if not fiche["auteur"]:
        raise ValueError("auteur absent : choisir une autre photo")
    with Image.open(dossier / f"{nom}.jpg") as image:
        image = ImageOps.exif_transpose(image).convert("RGB")
    if image.width < 1200 or image.width < image.height:
        raise ValueError(f"photo trop petite ou verticale : {image.width} x {image.height}")
    image.thumbnail((LARGEUR, LARGEUR))
    (dossier / "pret").mkdir(exist_ok=True)
    image.save(dossier / "pret" / f"{nom}.jpg", quality=QUALITE, optimize=True)  # sans métadonnées
    return {"fichier": f"images/{nom}.jpg", "alt": "", "legende": "", "auteur": fiche["auteur"], "licence": fiche["licence"],
            "licence_url": (fiche["licence_url"] or DOMAINE_PUBLIC).replace("http://", "https://"), "page": fiche["page"]}
