"""Du brouillon à data/ : rien n'est publié sans source lue, sans vérification du texte exact, ni sans schéma respecté.

Le brouillon, collecte/brouillon.json : {"nouvelles": [ {...} ], "modeles": [ {...} ]}
Un élément porte ses champs de contenu. Le code ajoute statut, dates et historique.
Pour modifier un élément déjà publié, il porte aussi "changement" : ce qui change, en anglais.

1. python -m agents --preparer    écrit collecte/a_verifier.json pour le vérificateur
2. le vérificateur écrit collecte/verification.json : [{"id", "empreinte", "verdict": "accepte" ou "refuse", "ecarts": []}]
3. python -m agents --publier     publie les éléments acceptés
"""
import datetime as dt
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .collecte import DOSSIER, ecrire_json, lire_json
from .config import RACINE
from .lecture import fichier

TYPES = ("nouvelles", "modeles", "fiches", "notions", "test", "indicateurs")
GERES = ("statut", "cree_le", "maj_le", "date_collecte", "historique", "prevu")  # champs tenus par le code
HORS_TEXTE = ("id", "url", "fichier", "page", "licence", "licence_url", "auteur", "cadrage", "domaine", "fiches_liees", "modeles_lies", "donnees", "images", "image", "sources")
INTERDITS = [(re.compile(r"[—–]"), "tiret long"), (re.compile(r"\b(what changed|why it matters|key takeaways?)\b", re.I), "intertitre passe-partout"),
             (re.compile(r"\b\d+[- ]min(ute)?s? read\b", re.I), "temps de lecture")]


class Blocage(Exception):
    """La publication s'arrête, data/ n'a pas bougé."""


def empreinte(x):
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


def textes(v, cle=None):
    """Tous les textes qu'un visiteur lira."""
    if cle in HORS_TEXTE:
        return []
    if isinstance(v, dict):
        return [t for k, x in v.items() for t in textes(x, k)]
    if isinstance(v, list):
        return [t for x in v for t in textes(x)]
    return [v] if isinstance(v, str) else [str(v)] if isinstance(v, (int, float)) and not isinstance(v, bool) else []


def nombres(texte):
    return {float(n.replace(",", "")) for n in re.findall(r"\d+(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?", texte)}


def elements(brouillon):
    inconnus = set(brouillon) - set(TYPES)
    if inconnus:
        raise Blocage(f"rubrique inconnue : {', '.join(sorted(inconnus))}")
    return [(f, x) for f in TYPES for x in brouillon.get(f, [])]


def preparer(dossier=DOSSIER):
    """Contrôles automatiques, puis le dossier remis au vérificateur."""
    sortie, erreurs = [], []
    for f, x in elements(lire_json(dossier / "brouillon.json", {})):
        lectures, lu = [], ""
        for s in x.get("sources", []):
            p = fichier(s["url"], dossier)
            if p.is_file():
                lectures.append({"url": s["url"], "texte": p.as_posix()})
                lu += "\n" + p.read_text(encoding="utf-8")
            else:
                erreurs.append(f"{x['id']} : source non lue, {s['url']}")
        if not lectures:
            erreurs.append(f"{x['id']} : aucune source lue")
        affiche = "\n".join(textes(x))
        erreurs += [f"{x['id']} : {quoi}" for motif, quoi in INTERDITS if motif.search(affiche)]
        erreurs += [f"{x['id']} : champ géré par le code, {c}" for c in GERES if c in x]
        sortie.append({"rubrique": f, "id": x["id"], "empreinte": empreinte(x), "contenu": x, "lectures": lectures,
                       "nombres_absents_des_sources": sorted(nombres(affiche) - nombres(lu))})
    if erreurs:
        raise Blocage("\n".join(erreurs))
    ecrire_json(dossier / "a_verifier.json", sortie)
    return sortie


def integrer(donnees, x, jour, rubrique):
    """Ajoute ou met à jour un élément dans la liste `donnees`."""
    x = dict(x)
    changement = x.pop("changement", None)
    ancien = next((a for a in donnees if a["id"] == x["id"]), None)
    if ancien and ancien["statut"] == "publie":
        if not changement:
            raise Blocage(f"{x['id']} est déjà publié : ajouter « changement » pour le modifier")
        dates = {k: ancien[k] for k in ("cree_le", "date_collecte") if k in ancien}
    else:
        dates = {"cree_le": ancien["cree_le"] if ancien else jour} | ({"date_collecte": jour} if rubrique == "nouvelles" else {})
    historique = (ancien["historique"] if ancien else []) + [{"date": jour, "changement": changement or "Published"}]
    complet = {"id": x["id"], "statut": "publie", **dates, "maj_le": jour, **x, "historique": historique}
    if ancien:
        donnees[donnees.index(ancien)] = complet
    else:
        donnees.append(complet)


def valider(data):
    r = subprocess.run([sys.executable, "-X", "utf8", str(RACINE / "build.py"), "--verifier", "--data", str(data)],
                       capture_output=True, text=True, encoding="utf-8", timeout=60)
    if r.returncode:
        raise Blocage(r.stderr.strip()[-2000:])


def publier(journal, jour=None, dossier=DOSSIER, data=RACINE / "data"):
    """Publie les éléments acceptés. Renvoie (publiés, refusés)."""
    jour = (jour or dt.date.today()).isoformat()
    brouillon = lire_json(dossier / "brouillon.json", None)
    if brouillon is None:
        raise Blocage("collecte/brouillon.json est absent")
    avis = {(v["id"], v["empreinte"]): v for v in lire_json(dossier / "verification.json", [])}
    acceptes, refuses = [], []
    for f, x in elements(brouillon):
        v = avis.get((x["id"], empreinte(x)))
        if v is None:
            raise Blocage(f"{x['id']} : pas de vérification pour ce texte exact. Relancer --preparer, puis le vérificateur")
        (acceptes if v["verdict"] == "accepte" and not v["ecarts"] else refuses).append((f, x, v["ecarts"]))
    with tempfile.TemporaryDirectory() as t:  # tout se contrôle sur une copie
        copie = Path(t) / "data"
        shutil.copytree(data, copie, ignore=shutil.ignore_patterns("brut"))
        modifies = {}
        for f, x, _ in acceptes:
            modifies.setdefault(f, lire_json(copie / f"{f}.json", []))
            integrer(modifies[f], x, jour, f)
            for nom in re.findall(r'"(images/[a-z0-9-]+\.jpg)"', json.dumps(x)):
                prete = dossier / "photos" / "pret" / Path(nom).name
                if prete.is_file():
                    shutil.copy2(prete, copie / nom)
        for f, liste in modifies.items():
            ecrire_json(copie / f"{f}.json", liste)
        valider(copie)
        for p in (copie / "images").glob("*.jpg"):  # les photos d'abord : un texte ne cite jamais une photo absente
            cible = data / "images" / p.name
            if not cible.is_file() or cible.read_bytes() != p.read_bytes():
                shutil.copy2(p, cible)
        for f in modifies:
            shutil.copy2(copie / f"{f}.json", data / f"{f}.json")
    for c in lire_json(dossier / "choix.json", []):
        journal.noter("tri", c["raison"], sujet=c["titre"], retenu=c["retenu"])
    for f, x, _ in acceptes:
        journal.noter("publication", "publié", rubrique=f, element=x["id"])
    for f, x, ecarts in refuses:
        journal.noter("vérification", "refusé", "alerte", rubrique=f, element=x["id"], ecarts=ecarts)
    for nom in ("brouillon", "verification", "a_verifier", "choix"):  # ces sujets ont été jugés
        (dossier / f"{nom}.json").unlink(missing_ok=True)
    ecrire_json(dossier / "sujets.json", [])
    return [x["id"] for _, x, _ in acceptes], [(x["id"], e) for _, x, e in refuses]
