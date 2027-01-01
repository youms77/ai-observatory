"""Photos libres de Wikimedia Commons, pour beaucoup de sujets à la fois.

1. Chercher : python outils/planche_photos.py chercher collecte/photos/essai demandes.txt
   demandes.txt, une ligne par photo voulue : nom|Catégorie;Autre catégorie si la première ne suffit pas
   Résultat : des planches planche-1.png, planche-2.png… Cinq candidats numérotés de 0 à 4 par ligne.
2. Prendre : python outils/planche_photos.py prendre collecte/photos/essai choix.txt
   choix.txt, une ligne par photo : identifiant|nom numéro     (« <id> » pour la grande photo, « <id>-2 » pour la seconde)
   Résultat : collecte/photos/<identifiant>.jpg et sa fiche de licence. Ensuite : python -m agents --photo <identifiant>

Une seule requête à la fois, avec les pauses demandées par le site. Un travail interrompu reprend où il en était.
"""
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw

AGENT = {"User-Agent": "static-site-image-search/1.0"}
LICENCE = re.compile(r"^(cc0|cc by(-sa)? [1-4]|public domain|pd)", re.I)
PAR_LIGNE, PAR_PLANCHE = 5, 14


def telecharger(url):
    for _ in range(6):
        try:
            octets = urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=25).read()
            time.sleep(0.7)
            return octets
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            time.sleep(min(60, int(e.headers.get("Retry-After") or 15) + 2))
    raise OSError("le site demande d'attendre : relancer plus tard")


def categorie(nom):
    """Les photos en largeur, assez grandes et libres, d'une catégorie."""
    q = dict(action="query", format="json", generator="categorymembers", gcmtitle="Category:" + nom, gcmtype="file", gcmlimit=60, prop="imageinfo",
             iiprop="url|size|extmetadata|mime", iiextmetadatafilter="LicenseShortName", iiurlwidth=250)
    pages = json.loads(telecharger("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(q))).get("query", {}).get("pages", {})
    bonnes = []
    for p in pages.values():
        i = p.get("imageinfo", [{}])[0]
        licence = i.get("extmetadata", {}).get("LicenseShortName", {}).get("value", "")
        if i.get("mime") == "image/jpeg" and i["width"] >= 1300 and 1.2 < i["width"] / i["height"] < 2.2 and LICENCE.match(licence):
            bonnes.append([p["title"][5:], i["thumburl"], licence])
    return bonnes[::max(1, len(bonnes) // PAR_LIGNE)][:PAR_LIGNE]


def chercher(dossier, demandes):
    dossier.mkdir(parents=True, exist_ok=True)
    noms = []
    for ligne in demandes:
        nom, categories = ligne.split("|", 1)
        fiche = dossier / f"{nom}.json"
        if not fiche.is_file():
            trouvees = []
            for c in categories.split(";"):
                if len(trouvees) < PAR_LIGNE:
                    try:
                        trouvees += categorie(c.strip())
                    except (OSError, ValueError) as e:
                        print("ÉCHEC", nom, c, e, flush=True)
            trouvees = trouvees[:PAR_LIGNE]
            for k, (_, vignette, _) in enumerate(trouvees):
                (dossier / f"{nom}_{k}.jpg").write_bytes(telecharger(vignette))
            if trouvees:
                fiche.write_text(json.dumps(trouvees, ensure_ascii=False), encoding="utf-8")
            print(nom, len(trouvees) or "RIEN : essayer une autre catégorie", flush=True)
        if fiche.is_file():
            noms.append(nom)
    for n in range(0, len(noms), PAR_PLANCHE):
        lot = noms[n:n + PAR_PLANCHE]
        planche = Image.new("RGB", (PAR_LIGNE * 216 + 130, len(lot) * 132), "white")
        d = ImageDraw.Draw(planche)
        for r, nom in enumerate(lot):
            d.text((3, r * 132 + 55), nom, fill="black")
            for k in range(PAR_LIGNE):
                if (p := dossier / f"{nom}_{k}.jpg").is_file():
                    with Image.open(p) as im:
                        im = im.convert("RGB")
                    im.thumbnail((212, 128))
                    planche.paste(im, (130 + k * 216, r * 132))
                    d.text((133 + k * 216, r * 132 + 2), str(k), fill="red")
        planche.save(dossier / f"planche-{n // PAR_PLANCHE + 1}.png")
        print("planche", dossier / f"planche-{n // PAR_PLANCHE + 1}.png")


def prendre(dossier, choix, sortie=Path("collecte/photos")):
    for ligne in choix:
        ident, reste = ligne.split("|")
        nom, k = reste.split()
        titre = json.loads((dossier / f"{nom}.json").read_text(encoding="utf-8"))[int(k)][0]
        fiche = sortie / f"{ident}.json"
        if fiche.is_file() and json.loads(fiche.read_text(encoding="utf-8")).get("titre") == titre:
            continue
        r = subprocess.run([sys.executable, "-I", str(Path(__file__).with_name("photo_commons.py")), "1920", str(sortie), f"{titre}|{ident}"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        print((r.stdout or r.stderr[-200:]).strip(), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 4 or sys.argv[1] not in ("chercher", "prendre"):
        sys.exit(__doc__)
    lignes = [x.strip() for x in Path(sys.argv[3]).read_text(encoding="utf-8").splitlines() if "|" in x]
    {"chercher": chercher, "prendre": prendre}[sys.argv[1]](Path(sys.argv[2]), lignes)
