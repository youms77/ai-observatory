"""Valide data/ avec schemas/, puis assemble dist/ : index.html (anglais), fr/index.html (français) et leurs photos.

Exemples :
    python build.py                  valide puis assemble
    python build.py --verifier       valide sans rien écrire
    python build.py --data dossier   valide un autre dossier de données
"""
import argparse
import csv
import datetime as dt
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

import langues

RACINE = Path(__file__).resolve().parent
TYPES = ["pages", "domaines", "fiches", "notions", "modeles", "nouvelles", "indicateurs", "test", "sources", "blocs"]
MAX_NOUVELLES = 10  # par semaine
TITRES = {"en": "AI Observatory", "fr": "Observatoire de l'IA"}  # le site s'écrit en anglais ; le français vient de data/fr/ (voir langues.py)
# (fichier, champ, fichier visé) : tout identifiant cité doit exister
LIENS = [
    ("nouvelles", "domaine", "domaines"), ("nouvelles", "fiches_liees", "fiches"), ("nouvelles", "modeles_lies", "modeles"),
    ("fiches", "domaine", "domaines"), ("fiches", "prerequis", "fiches"), ("fiches", "fiches_liees", "fiches"),
    ("domaines", "liens", "domaines"), ("notions", "domaine", "domaines"), ("notions", "fiche", "fiches"), ("test", "fiche_liee", "fiches"), ("blocs", "page", "pages"),
]


def semaine(date):
    """Semaine ISO d'une date, par exemple '2026-S53'."""
    a, s, _ = dt.date.fromisoformat(date).isocalendar()
    return f"{a}-S{s:02d}"


def controler_schemas(donnees, dossier_schemas):
    schemas = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in dossier_schemas.glob("*.json")}
    registre = Registry().with_resources((n, Resource.from_contents(s)) for n, s in schemas.items())
    erreurs = []
    for nom, elements in donnees.items():
        v = Draft202012Validator(schemas[f"{nom}.schema.json"], registry=registre, format_checker=FormatChecker())
        for e in sorted(v.iter_errors(elements), key=lambda e: [str(x) for x in e.absolute_path]):
            chemin = list(e.absolute_path)
            qui = nom + ".json"
            if chemin and isinstance(elements, list):
                el = elements[chemin[0]]
                ident = el.get("id") if isinstance(el, dict) else None
                qui += f", élément « {ident or 'n° ' + str(chemin[0] + 1)} »"
            champ = ".".join(str(x) for x in chemin[1:])
            erreurs.append(f"{qui}{', champ ' + champ if champ else ''} : {traduire(e)}")
    return erreurs


def traduire(e):
    """Les messages les plus fréquents de jsonschema, en français."""
    val = json.dumps(e.instance, ensure_ascii=False)[:80]
    return {
        "required": lambda: "champ obligatoire absent : " + ", ".join(k for k in e.validator_value if k not in e.instance),
        "enum": lambda: f"{val} n'est pas permis ; valeurs possibles : {', '.join(map(str, e.validator_value))}",
        "type": lambda: f"{val} devrait être de type {e.validator_value}",
        "pattern": lambda: f"{val} n'a pas la forme attendue ({e.validator_value})",
        "format": lambda: f"{val} n'est pas une date valide",
        "minItems": lambda: f"au moins {e.validator_value} élément(s) attendu(s)",
        "maxItems": lambda: f"au plus {e.validator_value} élément(s) attendu(s)",
        "minLength": lambda: "texte vide",
        "maxLength": lambda: f"texte trop long (limite : {e.validator_value} caractères)",
        "maximum": lambda: f"{val} dépasse le maximum de {e.validator_value}",
        "not": lambda: "un élément publié ne garde pas le champ « prevu »",
        "additionalProperties": lambda: "champ inconnu : " + ", ".join(
            k for k in e.instance if k not in e.schema.get("properties", {})),
    }.get(e.validator, lambda: e.message[:200])()


def photos(v):
    """Tous les fichiers d'images cités dans les données, où qu'ils soient."""
    if isinstance(v, dict):
        return {v["fichier"]} if str(v.get("fichier", "")).startswith("images/") else set().union(*map(photos, v.values()))
    return set().union(*map(photos, v)) if isinstance(v, list) else set()


def controler_coherence(donnees, dossier):
    """Ce que les schémas ne voient pas : doublons, liens cassés, limites éditoriales."""
    err = [f"image {p} introuvable" for p in sorted(photos(donnees)) if not (dossier / p).is_file()]
    ids = {n: {x["id"] for x in els} for n, els in donnees.items()}
    for n, els in donnees.items():
        for i, k in Counter(x["id"] for x in els).items():
            if k > 1:
                err.append(f"{n}.json : identifiant « {i} » utilisé {k} fois")
    for n, champ, cible in LIENS:
        for x in donnees[n]:
            v = x.get(champ, [])
            for i in [v] if isinstance(v, str) else v:
                if i not in ids[cible]:
                    err.append(f"{n}.json, élément « {x['id']} », champ {champ} : « {i} » n'existe pas dans {cible}.json")
    for x in donnees["notions"]:
        d = dossier / x["dessin"]["fichier"]
        if not d.is_file():
            err.append(f"notions.json, élément « {x['id']} » : dessin {d.name} introuvable")
        elif re.search(r"<script|<foreignObject|\son\w+=|href", d.read_text(encoding="utf-8"), re.I):
            err.append(f"dessin {d.name} : script ou lien interdit")
    publiees = [x for x in donnees["nouvelles"] if x["statut"] == "publie"]
    for s, k in Counter(semaine(x["date_collecte"]) for x in publiees).items():
        if k > MAX_NOUVELLES:
            err.append(f"nouvelles.json : {k} nouveautés en {s}, la limite est de {MAX_NOUVELLES}")
    for x in donnees["test"]:
        if x["statut"] == "publie" and x["bonne_reponse"] >= len(x["choix"]):
            err.append(f"test.json, élément « {x['id']} » : bonne_reponse ne désigne aucun choix")
    for x in donnees["blocs"]:
        for q in x.get("contenu", {}).get("questions", []):
            if q["fiche_liee"] not in ids["fiches"]:
                err.append(f"blocs.json, élément « {x['id']} » : fiche « {q['fiche_liee']} » absente")
    for x in donnees["indicateurs"]:
        if x["statut"] == "publie" and not (dossier / x["fichier_valeurs"]).is_file():
            err.append(f"indicateurs.json, élément « {x['id']} » : fichier {x['fichier_valeurs']} introuvable")
    for x in donnees["nouvelles"]:
        valeurs = x.get("images", {}).get("schema", {}).get("donnees", {}).get("fichier_valeurs")
        if valeurs and not (dossier / valeurs).is_file():
            err.append(f"nouvelles.json, élément « {x['id']} » : fichier {valeurs} introuvable")
    return err


def typographie(v, langue="en", cle=None):
    """Apostrophes et guillemets courbes, plus les espaces insécables en français. Ni adresses, ni identifiants."""
    if isinstance(v, dict):
        return {k: typographie(x, langue, k) for k, x in v.items()}
    if isinstance(v, list):
        return [typographie(x, langue, cle) for x in v]
    if not isinstance(v, str) or cle in ("url", "id", "fichier_valeurs", "fichier", "page", "licence_url", "code", "d"):
        return v
    v = re.sub(r"(?<=\w)'(?=\w)", "’", v)
    v = re.sub(r"\b(Opus|Sonnet|Gemini|GPT|December|January) (?=\d)", "\\1\u00a0", v)  # nom et numéro restent ensemble
    if langue == "en":
        return re.sub(r'"', "”", re.sub(r'(^|(?<=[\s(]))"', "“", v))
    v = re.sub(r" (?=[;?!])", "\u202f", v)
    v = re.sub(r" (?=[:%»$€])", "\u00a0", v)
    v = re.sub(r"« ", "«\u00a0", v)
    return re.sub(r"(?<=\d) (?=\d{3}\b)", "\u202f", v)


def charger(dossier=RACINE / "data"):
    """Lit, contrôle et prépare les données. Arrête le programme si une erreur est trouvée."""
    donnees, err = {}, []
    for n in TYPES:
        try:
            donnees[n] = json.loads((dossier / f"{n}.json").read_text(encoding="utf-8"))
        except FileNotFoundError:
            err.append(f"{n}.json : fichier absent")
        except json.JSONDecodeError as e:
            err.append(f"{n}.json, ligne {e.lineno} : JSON mal formé ({e.msg})")
    err = err or controler_schemas(donnees, RACINE / "schemas") or controler_coherence(donnees, dossier)
    if err:
        print(f"ÉCHEC : {len(err)} erreur(s) dans {dossier}", file=sys.stderr)
        for e in err:
            print("  - " + e, file=sys.stderr)
        sys.exit(1)
    donnees["dessins"] = {x["dessin"]["fichier"]: (dossier / x["dessin"]["fichier"]).read_text(encoding="utf-8").strip() for x in donnees["notions"]}
    donnees["valeurs"] = {}
    for p in sorted((dossier / "valeurs").glob("*.csv")):
        with p.open(encoding="utf-8", newline="") as f:
            donnees["valeurs"][f"valeurs/{p.name}"] = list(csv.DictReader(f))
    for p in sorted((dossier / "valeurs").glob("*.json")):  # fond de carte
        donnees["valeurs"][f"valeurs/{p.name}"] = json.loads(p.read_text(encoding="utf-8"))
    donnees["collecte"] = json.loads((RACINE / "collecte" / "etat.json").read_text(encoding="utf-8"))  # état des sources, tenu par agents
    donnees["fichiers"] = {p: p for p in sorted(photos(donnees))}  # adresses relatives : assembler() copie les photos
    return donnees


def dans_la_langue(donnees, langue):
    """Données prêtes à afficher : traduites s'il le faut, puis mises en typographie."""
    if langue == "fr":
        fr = langues.charger()
        donnees, _ = langues.traduire(donnees, fr)
        donnees = donnees | {"libelles": fr["interface"], "fichiers": {k: "../" + p for k, p in donnees["fichiers"].items()}}
    brut = {k: donnees[k] for k in ("dessins", "valeurs", "collecte", "fichiers")}
    if langue == "fr":
        brut["dessins"] = {k: re.sub(r">([^<>]+)</text>", lambda m: f">{typographie(m[1], 'fr')}</text>", v) for k, v in brut["dessins"].items()}
        donnees["libelles"] = {en: typographie(f, "fr") for en, f in donnees["libelles"].items()}
        brut["libelles"] = donnees["libelles"]  # les clés gardent leur forme exacte
    return {k: typographie(v, langue) for k, v in donnees.items() if k not in brut} | brut


def en_script(donnees):
    """JSON inséré dans une balise <script> sans pouvoir la refermer."""
    return json.dumps(donnees, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def page(donnees, langue):
    src = RACINE / "src"
    lire = lambda d, ext: "\n".join(p.read_text(encoding="utf-8") for p in sorted((src / d).glob(f"*.{ext}")))
    page = (src / "base.html").read_text(encoding="utf-8")
    for cle, texte in {"LANGUE": langue, "TITRE": typographie(TITRES[langue]), "RACINE": "../" if langue == "fr" else "", "PASSER": "Aller au contenu" if langue == "fr" else "Skip to content", "CHERCHER": "Recherche" if langue == "fr" else "Search",
                       "STYLES": lire("styles", "css"),
                       "DONNEES": en_script(dans_la_langue(donnees, langue)), "SCRIPTS": lire("composants", "js") + "\n" + lire("pages", "js")}.items():
        page = page.replace("{{" + cle + "}}", texte)
    return page


def assembler(donnees, dossier=RACINE / "data", sortie=RACINE / "dist"):
    """Écrit dist/index.html, dist/fr/index.html et dist/images/. Renvoie les deux pages."""
    images = sortie / "images"
    shutil.rmtree(images, ignore_errors=True)  # dist/ se refabrique toujours en entier
    images.mkdir(parents=True)
    for p in donnees["fichiers"]:
        shutil.copy2(dossier / p, sortie / p)
    pages = {"en": sortie / "index.html", "fr": sortie / "fr" / "index.html"}
    for langue, f in pages.items():
        f.parent.mkdir(exist_ok=True)
        f.write_text(page(donnees, langue), encoding="utf-8", newline="\n")
    return list(pages.values())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--verifier", action="store_true", help="valider sans écrire dist/")
    a.add_argument("--data", type=Path, default=RACINE / "data", help="dossier de données")
    o = a.parse_args()
    donnees = charger(o.data)
    for n in TYPES:
        c = Counter(x["statut"] for x in donnees[n])
        print(f"{n:<12} {c['publie']:>3} publié(s) {c['prevu']:>3} prévu(s)")
    if not o.verifier:
        manque, revoir = langues.bilan()
        if manque or revoir:
            n = sum(len(t) for ids in manque.values() for t in ids.values())
            sys.exit(f"ÉCHEC : la version française n'est pas à jour ({n} texte(s) à traduire, {len(revoir)} à revoir). Détail : python langues.py")
        for s in assembler(donnees, o.data):
            print(f"Page écrite : {s} ({s.stat().st_size // 1024} Ko)")
