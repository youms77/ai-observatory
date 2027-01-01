"""Les recherches web de la semaine et le tableau de couverture par région et par thème.

Exemples :
    python -m agents --recherches        affiche les recherches à faire, dates remplies
    python -m agents --couverture        compte les sujets de collecte/sujets.json par région et par thème
"""
import collections
import datetime as dt
import tomllib
from pathlib import Path

from .collecte import DOSSIER, FENETRE, lire_json

MOIS = {
    None: "January February March April May June July August September October November December".split(),
    "français": "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split(),
    "espagnol": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split(),
    "portugais": "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split(),
    "arabe": "يناير فبراير مارس أبريل مايو يونيو يوليو أغسطس سبتمبر أكتوبر نوفمبر ديسمبر".split(),
    "chinois": [f"{n}月" for n in range(1, 13)],
}


def charger_liste():
    return tomllib.loads(Path(__file__).with_name("recherches.toml").read_text(encoding="utf-8"))


def requetes(jour=None, fenetre=FENETRE):
    """Les recherches, dates remplies. Le mois est celui du milieu de la période : en début de mois, c'est le précédent."""
    jour = jour or dt.date.today()
    depuis, milieu = jour - dt.timedelta(days=fenetre), jour - dt.timedelta(days=fenetre // 2)
    return [{**r, "requete": r["requete"].format(mois=MOIS[r.get("langue")][milieu.month - 1], annee=milieu.year, depuis=depuis.isoformat()),
             "depuis": depuis.isoformat()} for r in charger_liste()["recherche"]]


def couverture(sujets):
    """Tableau (texte) : une ligne par région, une par thème. Zéro est écrit, car c'est ce qu'il faut voir."""
    noms = charger_liste()
    lignes = []
    for cle, titre, liste in (("region", "Région", noms["regions"]), ("theme", "Thème", noms["themes"])):
        flux = collections.Counter(s.get(cle, "") for s in sujets if s["source"] != "recherche-web")
        web = collections.Counter(s.get(cle, "") for s in sujets if s["source"] == "recherche-web")
        lignes += [f"{titre:<32}{'flux':>6}{'web':>6}{'total':>7}"]
        lignes += [f"{nom:<32}{flux[i]:>6}{web[i]:>6}{flux[i] + web[i]:>7}{'   faible' if flux[i] + web[i] < 3 else ''}" for i, nom in liste.items()]
        reste = sum(v for c in (flux, web) for i, v in c.items() if i not in liste)
        lignes += [f"{'Non classé':<32}{reste:>19}"] * bool(reste) + [""]
    return "\n".join(lignes)


def couverture_actuelle(dossier=DOSSIER):
    """Les sujets en attente. Le tri (choix.json) corrige la région et le thème donnés par défaut par la source."""
    corriges = {c["id"]: c for c in lire_json(dossier / "choix.json", []) if "id" in c}
    return couverture([{**s, **{k: corriges[s["id"]][k] for k in ("region", "theme") if k in corriges.get(s["id"], {})}} for s in lire_json(dossier / "sujets.json", [])])
