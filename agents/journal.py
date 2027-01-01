"""Journal d'une exécution : un fichier par exécution, une ligne JSON par événement.

Les journaux vont sur GitHub : la clé et le dossier personnel y sont masqués avant l'écriture.

Exemple :
    j = Journal()
    j.noter("collecte", "flux lu", source="openai", nouveaux=4)
    j.noter("collecte", "site muet", niveau="erreur", source="mistral")
"""
import datetime as dt
import json
import os
import re
from pathlib import Path

from .config import RACINE, VARIABLE_CLE

NIVEAUX = ("info", "alerte", "erreur")


def masquer(texte):
    """Retire la clé d'API et le chemin du dossier personnel."""
    cle = os.environ.get(VARIABLE_CLE, "").strip()
    if cle:
        texte = texte.replace(cle, "[clé masquée]")
    texte = re.sub(r"sk-ant-[\w-]+", "[clé masquée]", texte)
    maison = str(Path.home())
    for forme in {maison, maison.replace("\\", "/"), maison.replace("\\", "\\\\")}:
        texte = re.sub(re.escape(forme), "~", texte, flags=re.I)
    return texte


def _propre(v):
    """Applique masquer() partout, et rend toute valeur inscriptible en JSON."""
    if isinstance(v, dict):
        return {masquer(str(k)): _propre(x) for k, x in v.items()}
    if isinstance(v, (list, tuple, set)):
        return [_propre(x) for x in v]
    return v if v is None or isinstance(v, (bool, int, float)) else masquer(str(v))


class Journal:
    def __init__(self, essai=False, dossier=RACINE / "journal"):
        dossier = Path(dossier) / "essais" if essai else Path(dossier)
        dossier.mkdir(parents=True, exist_ok=True)
        debut = dt.datetime.now(dt.timezone.utc)
        self.fichier = dossier / f"{debut:%Y-%m-%d_%H%M%S_%f}.jsonl"
        self.erreurs = 0

    def noter(self, etape, message, niveau="info", **details):
        if niveau not in NIVEAUX:
            raise ValueError(f"niveau inconnu : {niveau}")
        self.erreurs += niveau == "erreur"
        ligne = {"heure": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                 "niveau": niveau, "etape": etape, "message": message, **({"details": details} if details else {})}
        with self.fichier.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(_propre(ligne), ensure_ascii=False) + "\n")
