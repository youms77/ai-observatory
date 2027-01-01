"""Calcule les mesures ajoutées à « AI around the world » à partir de data/brut/.

Sorties dans data/valeurs/ : recherche-par-habitant.csv, usage-entreprises.csv (cartes) ; investissement.csv, energie.csv (barres) ;
opinion-publique.csv, preparation-etats.csv (points).
Une carte a les colonnes code,pays,valeur,rang ; des barres ont nom,avant,valeur,genre ; des points ont pays,valeur,genre (genre = monde ou zone).
pew_plus-inquiets est recopié à la main depuis le graphique de Pew. La page d'Oxford Insights, tous droits réservés, reste hors du dépôt :
sans elle, preparation-etats.csv est gardé tel quel.
Exemple : python outils/mesures_monde.py
"""
import json
import re

from carte_monde import BRUT, ecrire_csv, lire_csv

JOUR = "2027-01-01"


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
            sortie.append({"code": geo, "pays": nom, "valeur": v})  # codes d'Eurostat, ceux de fond-europe.json
    return classer(sortie)


def barres(nom, avant, apres, noms, echelle=1):
    v = {(e, a): x for e, _, a, x in owid(nom)}
    lignes = [{"nom": affiche, "avant": round(v[e, avant] / echelle, 1), "valeur": round(v[e, apres] / echelle, 1), "genre": "monde" if e == "World" else "zone"} for e, affiche in noms.items()]
    return sorted(lignes, key=lambda l: (l["genre"] == "monde", -l["valeur"]))


# Pays membres du G20 ; l'indice d'Oxford Insights emploie les noms des Nations unies
G20 = {"Argentina": "", "Australia": "", "Brazil": "", "Canada": "", "China": "", "France": "", "Germany": "", "India": "", "Indonesia": "", "Italy": "", "Japan": "", "Mexico": "",
       "Republic of Korea": "South Korea", "Russian Federation": "Russia", "Saudi Arabia": "", "South Africa": "", "Türkiye": "Turkey",
       "United Kingdom of Great Britain and Northern Ireland": "United Kingdom", "United States of America": "United States"}


def opinion():
    lignes = [{"pays": l["pays"], "valeur": int(l["plus_inquiets"]), "genre": "zone"} for l in lire_csv(BRUT / f"pew_plus-inquiets_{JOUR}.csv")]
    return lignes + [{"pays": "Median", "valeur": sorted(l["valeur"] for l in lignes)[len(lignes) // 2], "genre": "monde"}]


def etats(page):
    trouves = re.findall(r'"name":"([^"]+)","code":"\w\w","region":\[[^\]]*\],"income_group":\[[^\]]*\],"average":\[\],"total":([\d.]+)', page.read_text(encoding="utf-8"))
    total = {json.loads(f'"{n}"'): float(v) for n, v in trouves}
    return sorted(({"pays": affiche or n, "valeur": round(total[n], 1), "genre": "zone"} for n, affiche in G20.items()), key=lambda l: -l["valeur"])


if __name__ == "__main__":
    ecrire_csv("opinion-publique.csv", opinion())
    page = BRUT / f"oxford-insights_readiness-2026_{JOUR}.html"
    if page.is_file():
        ecrire_csv("preparation-etats.csv", etats(page))
    ecrire_csv("recherche-par-habitant.csv", recherche())
    ecrire_csv("usage-entreprises.csv", entreprises())
    ecrire_csv("investissement.csv", barres("investissement", 2024, 2025, {"United States": "United States", "Europe": "Europe", "China": "China", "World": "World"}, 1e9))
    ecrire_csv("energie.csv", barres("energie", 2020, 2025, {"United States": "United States", "China": "China", "World": "World", "North America (IEA)": "North America", "Europe (IEA)": "Europe",
               "Asia Pacific (IEA)": "Asia Pacific", "Africa (IEA)": "Africa", "Middle East (IEA)": "Middle East", "Central and South America (IEA)": "Central and South America"}))
