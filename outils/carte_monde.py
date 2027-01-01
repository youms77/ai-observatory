"""Prépare la page « AI around the world » : planisphère Equal Earth et valeurs des deux indicateurs.

Entrées : data/brut/ (les fichiers absents sont téléchargés, ceux présents ne sont jamais réécrits).
Sorties : data/valeurs/fond-monde.json, usage-ia-generative.csv, puissance-calcul.csv.
Exemple : python outils/carte_monde.py
"""
import csv
import json
import urllib.request
from datetime import date
from math import asin, cos, radians, sin, sqrt
from pathlib import Path

R = Path(__file__).resolve().parents[1]
BRUT, VALEURS = R / "data/brut", R / "data/valeurs"
OWID = "https://ourworldindata.org/grapher/estimated-share-people-generative-ai{}?v=1&csvType=full&useColumnShortNames=false"
ATLAS = "https://cdn.jsdelivr.net/npm/world-atlas@2/countries-{}.json"
SOURCES = {  # préfixe dans data/brut : (extension, adresse)
    "owid_usage-ia-generative": (".csv", OWID.format(".csv")),
    "owid_usage-ia-generative-meta": (".metadata.json", OWID.format(".metadata.json")),
    "epoch_ai-chip-trade-by-country": (".csv", "https://epoch.ai/data/ai_chip_trade/ai_chip_trade_by_country.csv"),
    "world-atlas_countries-110m": (".json", ATLAS.format("110m")),
    "world-atlas_countries-50m": (".json", ATLAS.format("50m")),  # position des très petits pays
}
SEUIL_H100E = 1000  # Epoch AI juge trop incertaines les destinations sous ce seuil

# Code ISO numérique (world-atlas) : code à 3 lettres (Our World in Data) et à 2 lettres (Epoch AI)
ISO = dict(c.split(":") for c in """
004:AFG.AF 008:ALB.AL 012:DZA.DZ 024:AGO.AO 031:AZE.AZ 032:ARG.AR 036:AUS.AU 040:AUT.AT 044:BHS.BS 048:BHR.BH
050:BGD.BD 051:ARM.AM 056:BEL.BE 064:BTN.BT 068:BOL.BO 070:BIH.BA 072:BWA.BW 076:BRA.BR 084:BLZ.BZ 090:SLB.SB
096:BRN.BN 100:BGR.BG 104:MMR.MM 108:BDI.BI 112:BLR.BY 116:KHM.KH 120:CMR.CM 124:CAN.CA 136:CYM.KY 140:CAF.CF
144:LKA.LK 148:TCD.TD 152:CHL.CL 156:CHN.CN 158:TWN.TW 170:COL.CO 178:COG.CG 180:COD.CD 188:CRI.CR 191:HRV.HR
192:CUB.CU 196:CYP.CY 203:CZE.CZ 204:BEN.BJ 208:DNK.DK 214:DOM.DO 218:ECU.EC 222:SLV.SV 226:GNQ.GQ 231:ETH.ET
232:ERI.ER 233:EST.EE 238:FLK.FK 242:FJI.FJ 246:FIN.FI 250:FRA.FR 260:ATF.TF 262:DJI.DJ 266:GAB.GA 268:GEO.GE
270:GMB.GM 275:PSE.PS 276:DEU.DE 288:GHA.GH 300:GRC.GR 304:GRL.GL 320:GTM.GT 324:GIN.GN 328:GUY.GY 332:HTI.HT
340:HND.HN 348:HUN.HU 352:ISL.IS 356:IND.IN 360:IDN.ID 364:IRN.IR 368:IRQ.IQ 372:IRL.IE 376:ISR.IL 380:ITA.IT
384:CIV.CI 388:JAM.JM 392:JPN.JP 398:KAZ.KZ 400:JOR.JO 404:KEN.KE 408:PRK.KP 410:KOR.KR 414:KWT.KW 417:KGZ.KG
418:LAO.LA 422:LBN.LB 426:LSO.LS 428:LVA.LV 430:LBR.LR 434:LBY.LY 440:LTU.LT 442:LUX.LU 450:MDG.MG 454:MWI.MW
458:MYS.MY 466:MLI.ML 478:MRT.MR 484:MEX.MX 496:MNG.MN 498:MDA.MD 499:MNE.ME 504:MAR.MA 508:MOZ.MZ 512:OMN.OM
516:NAM.NA 524:NPL.NP 528:NLD.NL 540:NCL.NC 548:VUT.VU 554:NZL.NZ 558:NIC.NI 562:NER.NE 566:NGA.NG 578:NOR.NO
586:PAK.PK 591:PAN.PA 598:PNG.PG 600:PRY.PY 604:PER.PE 608:PHL.PH 616:POL.PL 620:PRT.PT 624:GNB.GW 626:TLS.TL
630:PRI.PR 634:QAT.QA 642:ROU.RO 643:RUS.RU 646:RWA.RW 682:SAU.SA 686:SEN.SN 688:SRB.RS 694:SLE.SL 702:SGP.SG
703:SVK.SK 704:VNM.VN 705:SVN.SI 706:SOM.SO 710:ZAF.ZA 716:ZWE.ZW 724:ESP.ES 728:SSD.SS 729:SDN.SD 732:ESH.EH
740:SUR.SR 748:SWZ.SZ 752:SWE.SE 756:CHE.CH 760:SYR.SY 762:TJK.TJ 764:THA.TH 768:TGO.TG 780:TTO.TT 784:ARE.AE
788:TUN.TN 792:TUR.TR 795:TKM.TM 800:UGA.UG 804:UKR.UA 807:MKD.MK 818:EGY.EG 826:GBR.GB 834:TZA.TZ 840:USA.US
854:BFA.BF 858:URY.UY 860:UZB.UZ 862:VEN.VE 887:YEM.YE 894:ZMB.ZM
""".split())
A2 = {v.split(".")[1]: v.split(".")[0] for v in ISO.values()}
UE = "AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT NLD POL PRT ROU SVK SVN ESP SWE".split()
NOMS = {"W. Sahara": "Western Sahara", "Falkland Is.": "Falkland Islands", "Fr. S. Antarctic Lands": "French Southern Territories",
        "N. Cyprus": "Northern Cyprus", "Solomon Is.": "Solomon Islands", "Eq. Guinea": "Equatorial Guinea",
        "Macedonia": "North Macedonia", "eSwatini": "Eswatini"}


def brut(prefixe):
    """Dernier fichier brut de ce préfixe ; le télécharge s'il manque."""
    ext, url = SOURCES[prefixe]
    nom = prefixe.removesuffix("-meta")
    trouves = sorted(BRUT.glob(f"{nom}_????-??-??{ext}"))
    if not trouves:
        p = BRUT / f"{nom}_{date.today()}{ext}"
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "observatoire-ia"}), timeout=60) as r:
            p.write_bytes(r.read())
        trouves = [p]
    return trouves[-1]


def lire_csv(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def ecrire_csv(nom, lignes):
    with (VALEURS / nom).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)


def rang(v, toutes):
    return 1 + sum(x > v for x in toutes)


# --- Carte -------------------------------------------------------------------
A1, A2_, A3, A4, M = 1.340264, -0.081106, 0.000893, 0.003796, sqrt(3) / 2
LARGEUR = 1000
K = LARGEUR / 2 / (3.14159265358979 / (M * A1))  # échelle : 180° à l'équateur = demi-largeur


def equal_earth(lon, lat):
    t = asin(M * sin(radians(lat)))
    t2, t6 = t * t, t ** 6
    x = radians(lon) * cos(t) / (M * (A1 + 3 * A2_ * t2 + t6 * (7 * A3 + 9 * A4 * t2)))
    y = t * (A1 + A2_ * t2 + t6 * (A3 + A4 * t2))
    return x * K, -y * K


HAUT, BAS = equal_earth(0, 84)[1], equal_earth(0, -57)[1]


def formes(fichier):
    """{(code, nom): [anneaux en (lon, lat)]}. La Guyane est séparée de la France, comme dans les données d'usage."""
    t = json.loads(fichier.read_text(encoding="utf-8"))
    (kx, ky), (tx, ty) = t["transform"]["scale"], t["transform"]["translate"]
    arcs = []
    for a in t["arcs"]:
        x = y = 0
        arcs.append([((x := x + p[0]) * kx + tx, (y := y + p[1]) * ky + ty) for p in a])
    res = {}
    for g in t["objects"]["countries"]["geometries"]:
        nom = g["properties"]["name"]
        if nom == "Antarctica":
            continue
        code = ISO.get(str(g.get("id")), "").split(".")[0]
        polys = [g["arcs"]] if g["type"] == "Polygon" else g.get("arcs", [])
        for poly in polys:
            anneau = [q for i in poly[0] for q in (arcs[i] if i >= 0 else arcs[~i][::-1])[:-1]]
            cle = (code, NOMS.get(nom, nom))
            if code == "FRA" and -60 < anneau[0][0] < -50 and 0 < anneau[0][1] < 10:
                cle = ("GUF", "French Guiana")
            res.setdefault(cle, []).append(anneau)
    return res


def couper_antimeridien(anneau):
    """Un anneau qui franchit le 180e méridien (Russie, Fidji) devient deux morceaux, sinon il barre la carte."""
    suite = [anneau[0]]
    for lon, lat in anneau[1:]:
        suite.append((lon - 360 * round((lon - suite[-1][0]) / 360), lat))
    if all(-180.01 <= x <= 180.01 for x, _ in suite):
        return [suite]
    morceaux = []
    for tour in (-360, 0, 360):
        pts = [(x + tour, y) for x, y in suite]
        for borne, s in ((-180, 1), (180, -1)):  # Sutherland-Hodgman
            res = []
            for a, b in zip(pts, pts[1:] + pts[:1]):
                da, db = (a[0] - borne) * s >= 0, (b[0] - borne) * s >= 0
                if da != db:
                    res.append((borne, a[1] + (borne - a[0]) / (b[0] - a[0]) * (b[1] - a[1])))
                if db:
                    res.append(b)
            pts = res
        if len(pts) > 2:
            morceaux.append(pts)
    return morceaux


def dessiner(anneaux):
    """Tracé SVG et centre du plus grand polygone, avec son aire."""
    traces, grand = [], (0, None)
    for a in (m for entier in anneaux for m in couper_antimeridien(entier)):
        pts = [(x + LARGEUR / 2, y - HAUT) for x, y in (equal_earth(*q) for q in a)]
        paires = list(zip(pts, pts[1:] + pts[:1]))
        aire = sum(p[0] * q[1] - q[0] * p[1] for p, q in paires) / 2
        if abs(aire) > 1e-9:
            if abs(aire) > grand[0]:
                c = [sum((p[k] + q[k]) * (p[0] * q[1] - q[0] * p[1]) for p, q in paires) / (6 * aire) for k in (0, 1)]
                grand = (abs(aire), [round(v, 1) for v in c])
        elif grand[1] is None:
            grand = (0, [round(v, 1) for v in pts[0]])
        traces.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z")
    return "".join(traces), grand[1], grand[0]


# --- Valeurs -----------------------------------------------------------------
def usage():
    brut("owid_usage-ia-generative-meta")
    lignes = lire_csv(brut("owid_usage-ia-generative"))
    col = "Estimated share of working-age adults who use generative AI"
    fin = max(l["Day"] for l in lignes)
    der = [l for l in lignes if l["Day"] == fin and l[col]]
    pays = [l for l in der if l["Code"] and not l["Code"].startswith("OWID")]
    v = [float(l[col]) for l in pays]
    res = [{"code": l["Code"], "pays": l["Entity"], "valeur": l[col], "rang": rang(float(l[col]), v)} for l in pays]
    res.sort(key=lambda l: (l["rang"], l["pays"]))
    res += [{"code": "WLD", "pays": "World", "valeur": l[col], "rang": ""} for l in der if l["Code"] == "OWID_WRL"]
    ecrire_csv("usage-ia-generative.csv", res)
    return res, fin


def calcul():
    lignes = lire_csv(brut("epoch_ai-chip-trade-by-country"))
    col = "Cumulative compute capacity (H100e)"
    fin = max(l["Quarter"] for l in lignes)
    der = [l for l in lignes if l["Quarter"] == fin]
    total = sum(float(l[col] or 0) for l in der)  # toutes les destinations, montrées ou non
    gros = sorted((l for l in der if float(l[col] or 0) >= SEUIL_H100E), key=lambda l: -float(l[col]))
    v = [float(l[col]) for l in gros]
    res = [{"code": "EU27" if l["Country"] == "European Union" else A2[l["Country code"]], "pays": l["Country"],
            "part": f"{float(l[col]) / total * 100:.4f}", "h100e": round(float(l[col])),
            "bas": round(float(l[col + " (low)"])), "haut": round(float(l[col + " (high)"])),
            "rang": rang(float(l[col]), v)} for l in gros]
    ecrire_csv("puissance-calcul.csv", res)
    return res, fin, total


if __name__ == "__main__":
    u, fin_u = usage()
    c, fin_c, total = calcul()
    petits = {code: (nom, a) for (code, nom), a in formes(brut("world-atlas_countries-50m")).items() if code}
    pays, ue = [], []
    noms = {l["code"]: l["pays"] for l in u}
    for (code, nom), anneaux in formes(brut("world-atlas_countries-110m")).items():
        d, centre, aire = dessiner(anneaux)
        code = code or "x-" + nom.lower().replace(" ", "-").replace(".", "")
        pays.append({"code": code, "nom": noms.get(code, nom), "d": d, "c": centre})
        if code in UE:
            ue.append((aire, centre))
    # Pays qui ont une valeur mais pas de forme à 1:110m : un point, placé d'après le fichier à 1:50m
    traces = {p["code"] for p in pays}
    valeurs = {l["code"]: l["pays"] for l in c + u if l["code"] not in ("EU27", "WLD")}
    sans_forme = sorted(set(valeurs) - traces)
    for code in sans_forme:
        pays.append({"code": code, "nom": valeurs[code], "d": "", "c": dessiner(petits[code][1])[1]})
    centre_ue = [round(sum(a * p[k] for a, p in ue) / sum(a for a, _ in ue), 1) for k in (0, 1)]
    (VALEURS / "fond-monde.json").write_text(json.dumps(
        {"largeur": LARGEUR, "hauteur": round(BAS - HAUT), "ue": UE, "centre_ue": centre_ue, "pays": pays},
        ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Usage : {fin_u}, {sum(l['code'] != 'WLD' for l in u)} économies. Calcul : {fin_c}, {len(c)} destinations, total {total:.0f} H100e.")
    print(f"Fond : {len(pays)} formes, {(VALEURS / 'fond-monde.json').stat().st_size // 1024} Ko.")
    print("Valeurs sans forme à 110m (dessinées en point) :", ", ".join(f"{valeurs[k]}" for k in sans_forme))
    sans_u = sorted(p["nom"] for p in pays if p["d"] and p["code"] not in {l["code"] for l in u})
    print(f"Formes sans donnée d'usage ({len(sans_u)}) :", ", ".join(sans_u))
    codes_c = {l["code"] for l in c}
    sans_c = [p["nom"] for p in pays if p["code"] not in codes_c and p["code"] not in UE]
    print(f"Formes sans part de calcul : {len(sans_c)}")
