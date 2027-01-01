"""Prépare le fond de carte de l'Europe (projection équivalente de Lambert, centrée sur 52° N, 10° E).

Entrée : data/brut/world-atlas_countries-50m_*.json. Sortie : data/valeurs/fond-europe.json.
Exemple : python outils/carte_europe.py
"""
import json
from math import cos, radians, sin, sqrt
from pathlib import Path

R = Path(__file__).resolve().parents[1]
L, H = 1000, 620            # cadre, en unités de dessin
ECHELLE, CX, CY = 840, 500, 335
# Codes ISO numériques de world-atlas vers codes Eurostat
CODES = dict(zip("056 100 203 208 276 233 372 300 724 250 191 380 196 428 440 442 348 470 528 040 616 620 642 705 703 246 752 578 498 499 792 688 008".split(),
                 "BE BG CZ DK DE EE IE EL ES FR HR IT CY LV LT LU HU MT NL AT PL PT RO SI SK FI SE NO MD ME TR RS AL".split()))
t = json.loads(next((R / "data/brut").glob("world-atlas_countries-50m_*.json")).read_text(encoding="utf-8"))
(kx, ky), (tx, ty) = t["transform"]["scale"], t["transform"]["translate"]
arcs = []
for a in t["arcs"]:
    x = y = 0
    arcs.append([((x := x + p[0]) * kx + tx, (y := y + p[1]) * ky + ty) for p in a])


def projeter(lon, lat):
    l, p, p0 = radians(lon - 10), radians(lat), radians(52)
    c = sin(p0) * sin(p) + cos(p0) * cos(p) * cos(l)
    if c < 0.3:             # trop loin de l'Europe
        return None
    k = sqrt(2 / (1 + c)) * ECHELLE
    return CX + k * cos(p) * sin(l), CY - k * (cos(p0) * sin(p) - sin(p0) * cos(p) * cos(l))


def decouper(pts):
    """Découpe un polygone au cadre (Sutherland-Hodgman)."""
    for axe, borne, s in ((0, -5, 1), (0, L + 5, -1), (1, -5, 1), (1, H + 5, -1)):
        dedans, res = lambda p: (p[axe] - borne) * s >= 0, []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            if dedans(a) != dedans(b):
                f = (borne - a[axe]) / (b[axe] - a[axe])
                m = (a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]))
                res += [m] if dedans(a) else [m, b]
                if dedans(a):
                    continue
            elif dedans(b):
                res.append(b)
        pts = res
        if not pts:
            break
    return pts


pays = []
for g in t["objects"]["countries"]["geometries"]:
    if g["properties"]["name"] in ("Greenland", "Canada"):
        continue            # hors sujet, et la légende se place là
    polys = [g["arcs"]] if g["type"] == "Polygon" else g.get("arcs", [])
    traces, grand = [], (0, None)
    for anneau in (p[0] for p in polys):
        pts = [projeter(*q) for i in anneau for q in (arcs[i] if i >= 0 else arcs[~i][::-1])[:-1]]
        pts = decouper([p for p in pts if p])
        net = []
        for p in pts:
            if not net or abs(p[0] - net[-1][0]) + abs(p[1] - net[-1][1]) > 1:
                net.append(p)
        if len(net) < 3:
            continue
        paires = list(zip(net, net[1:] + net[:1]))
        aire = sum(a[0] * b[1] - b[0] * a[1] for a, b in paires) / 2
        if abs(aire) < 4:
            continue
        if abs(aire) > grand[0]:
            c = [sum((a[k] + b[k]) * (a[0] * b[1] - b[0] * a[1]) for a, b in paires) / (6 * aire) for k in (0, 1)]
            grand = (abs(aire), [round(v) for v in c])
        traces.append("M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in net) + "Z")
    if traces:
        pays.append({"code": CODES.get(str(g.get("id")), ""), "nom": g["properties"]["name"], "centre": grand[1], "d": "".join(traces)})
s = R / "data/valeurs/fond-europe.json"
s.write_text(json.dumps({"largeur": L, "hauteur": H, "pays": pays}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
manquants = set(CODES.values()) - {p["code"] for p in pays}
print(f"{len(pays)} pays tracés, {s.stat().st_size // 1024} Ko. Pays d'Eurostat absents du tracé : {', '.join(sorted(manquants)) or 'aucun'}")
