"""Calcule les mesures ajoutées à « AI around the world » à partir de data/brut/.

Sorties dans data/valeurs/ : recherche-par-habitant.csv, usage-entreprises.csv (cartes) ; investissement.csv, energie.csv (barres).
Une carte a les colonnes code,pays,valeur,rang ; des barres ont nom,avant,valeur,genre (genre = monde ou zone).
Exemple : python outils/mesures_monde.py
"""
import json

from carte_monde import A2, BRUT, ecrire_csv, lire_csv

JOUR = "2027-01-01"
EUROSTAT = {"EL": "GR", "UK": "GB"}  # codes propres à Eurostat


def classer(lignes):
    """Rang commun en cas d'égalité, du plus grand au plus petit."""
    lignes.sort(key=lambda l: -l["valeur"])
    for l in lignes:
        l["rang"] = 1 + sum(x["valeur"] > l["valeur"] for x in lignes)
    return lignes


def owid(nom):
    lignes = lire_csv(BRUT / f"owid_{nom}_{JOUR}.csv")
    colonne = list(lignes[0])[3]
    return [(l["Entity"], l["Code"], int(l["Year"]), float(l[colonne])) for l in lignes if l[colonne]]


def recherche():
    lignes = [x for x in owid("recherche") if x[2] == 2024]
    pays = [{"code": "XKX" if c == "OWID_KOS" else c, "pays": e, "valeur": round(v, 1)} for e, c, _, v in lignes if c and (c == "OWID_KOS" or not c.startswith("OWID"))]
    monde = next(round(v, 1) for _, c, _, v in lignes if c == "OWID_WRL")
    return classer(pays) + [{"code": "WLD", "pays": "World", "valeur": monde, "rang": ""}]


def entreprises():
    d = json.loads((BRUT / f"eurostat_isoc_e_aits_2026_{JOUR}.json").read_text(encoding="utf-8"))
    ordre = {k: d["dimension"][k]["category"]["index"] for k in d["id"]}
    fixe = {"sizeclas": "GE10", "ai_tech": "ANY", "unit": "PC_ENT"}
    sortie = []
    for geo, nom in d["dimension"]["geo"]["category"]["label"].items():
        i = 0
        for k, n in zip(d["id"], d["size"]):  # position dans la liste à plat du format JSON-stat
            i = i * n + (ordre[k][geo] if k == "geo" else ordre[k].get(fixe.get(k), 0))
        v = d["value"].get(str(i))
        if v is not None and geo not in ("EU27_2020", "EA"):
            sortie.append({"code": A2[EUROSTAT.get(geo, geo)] if EUROSTAT.get(geo, geo) in A2 else {"MT": "MLT"}[geo], "pays": nom, "valeur": v})
    return classer(sortie)


def barres(nom, avant, apres, noms, echelle=1):
    v = {(e, a): x for e, _, a, x in owid(nom)}
    lignes = [{"nom": affiche, "avant": round(v[e, avant] / echelle, 2), "valeur": round(v[e, apres] / echelle, 2), "genre": "monde" if e == "World" else "zone"} for e, affiche in noms.items()]
    return sorted(lignes, key=lambda l: (l["genre"] == "monde", -l["valeur"]))


if __name__ == "__main__":
    ecrire_csv("recherche-par-habitant.csv", recherche())
    ecrire_csv("usage-entreprises.csv", entreprises())
    ecrire_csv("investissement.csv", barres("investissement", 2024, 2025, {"United States": "United States", "Europe": "Europe", "China": "China", "World": "World"}, 1e9))
    ecrire_csv("energie.csv", barres("energie", 2020, 2025, {"United States": "United States", "China": "China", "World": "World", "North America (IEA)": "North America", "Europe (IEA)": "Europe",
               "Asia Pacific (IEA)": "Asia Pacific", "Africa (IEA)": "Africa", "Middle East (IEA)": "Middle East", "Central and South America (IEA)": "Central and South America"}))
