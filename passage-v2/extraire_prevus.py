"""Liste les éléments « Prévu » directement depuis data/. Écrit le tableau dans CAHIER_V2.md, entre les deux repères.

Exemple : python passage-v2/extraire_prevus.py
"""
import json
import re
from pathlib import Path

R = Path(__file__).resolve().parents[1]
NOMS = {"nouvelles": "Nouveautés", "fiches": "Fiches", "modeles": "Modèles", "indicateurs": "Indicateurs", "test": "Questions", "blocs": "Blocs de page"}
lignes = []
for f, titre in NOMS.items():
    xs = [x for x in json.loads((R / f"data/{f}.json").read_text(encoding="utf-8")) if x["statut"] == "prevu"]
    nom = lambda x: x.get("titre") or x.get("nom") or f"{x['famille']} {x['version']}"
    if xs:
        sources = sorted({(x["prevu"]["source_envisagee"], x["prevu"]["frequence"]) for x in xs})
        lignes.append(f"- **{titre} ({len(xs)})** : " + " ; ".join(nom(x) for x in xs) + ".\n  Sources et rythme : " + " ; ".join(f"{a} ({b.lower()})" for a, b in sources) + ".")
p = R / "passage-v2/CAHIER_V2.md"
t = p.read_text(encoding="utf-8")
p.write_text(re.sub(r"(<!-- PREVUS -->\n).*?(<!-- /PREVUS -->)", lambda m: m[1] + "\n".join(lignes) + "\n" + m[2], t, flags=re.S), encoding="utf-8")
print("\n".join(lignes)[:600])
