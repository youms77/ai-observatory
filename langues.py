"""La version française : chaque texte anglais de data/ a sa traduction dans data/fr/.

data/fr/<rubrique>.json : {"identifiant": {"texte anglais": "texte français"}}
data/fr/dessins.json et data/fr/lieux.json : {"texte anglais": "texte français"}
src/fr.json : les libellés de l'interface, {0} et {1} étant les valeurs à insérer

La clé est la phrase anglaise elle-même. Si elle change, sa traduction n'est plus trouvée et le texte redevient « à traduire ».

    python langues.py                  ce qui manque et ce qui est à revoir
    python langues.py --a-traduire     écrit collecte/a_traduire.json, à remplir
    python langues.py --integrer       contrôle ce fichier, puis le range dans data/fr/
"""
import csv
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent
RUBRIQUES = ("pages", "domaines", "notions", "fiches", "modeles", "nouvelles", "indicateurs", "test", "sources", "blocs")
# Champs jamais affichés, ou identiques dans les deux langues. Les titres des sources restent ceux des pages citées.
GARDES = {"id", "statut", "cree_le", "maj_le", "historique", "sources", "prevu", "url", "fichier", "fichier_valeurs", "page", "licence", "licence_url", "auteur", "cadrage",
          "domaine", "region", "fiche", "fiche_liee", "fiches_liees", "modeles_lies", "prerequis", "liens", "importance", "preuve", "genre", "icone", "code", "date", "date_sortie",
          "date_evenement", "date_collecte", "origine", "representation", "type", "mode_collecte", "frequence", "derniere_verification", "etat", "question_page", "description",
          "fournisseur", "famille", "version", "version_precedente", "organisme", "devise", "disponibilite", "zone", "niveau"}
CHIFFRES = re.compile(r"[\d.,$%/+\- ]+")
INTERDITS = [(re.compile(r"[—–]"), "tiret long"), (re.compile(r"[“”\"]"), "guillemets anglais"),
             (re.compile(r"\b(aucun chiffre n'est inventé|il est important de noter|il convient de noter|force est de constater|en conclusion)\b", re.I), "formule convenue")]
TITRES = {"titre", "titre_court", "nom", "nom_court"}
TITRE_BANNI = re.compile(r"^(ce que|ce qu'|pourquoi|comment|quand|qui |quel)|\?$", re.I)


def lire(chemin, defaut):
    return json.loads(chemin.read_text(encoding="utf-8")) if chemin.is_file() else defaut


def ecrire(chemin, v):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(v, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def nombre_francais(v):
    """« $8 / $40 » devient « 8 $ / 40 $ », « 47.3% » devient « 47,3 % »."""
    v = re.sub(r"(?<=\d),(?=\d{3})", " ", v)
    v = re.sub(r"(?<=\d)\.(?=\d)", ",", v)
    return re.sub(r"(?<=\d)%", " %", re.sub(r"\$([\d, ]*\d)", r"\1 $", v))


def appliquer(v, rendre, cle=None, rubrique=None):
    """Copie v en passant chaque texte affiché à rendre(texte, champ)."""
    if cle in GARDES or (rubrique == "pages" and cle == "question"):
        return v
    if isinstance(v, dict):
        return {k: appliquer(x, rendre, k, rubrique) for k, x in v.items()}
    if isinstance(v, list):
        return [appliquer(x, rendre, cle, rubrique) for x in v]
    if not isinstance(v, str) or not v.strip():
        return v
    return nombre_francais(v) if CHIFFRES.fullmatch(v) else rendre(v, cle)


def charger(data=RACINE / "data"):
    fr = {r: lire(data / "fr" / f"{r}.json", {}) for r in RUBRIQUES}
    return fr | {k: lire(data / "fr" / f"{k}.json", {}) for k in ("dessins", "lieux")} | {"interface": lire(RACINE / "src" / "fr.json", {})}


def traduire(donnees, fr):
    """Données anglaises, avant typographie → (données françaises, {rubrique: {identifiant: {texte: champ}}} à traduire)."""
    manque = {}

    def traducteur(rubrique, ident, textes):
        def rendre(t, champ=None):
            if t not in textes:
                manque.setdefault(rubrique, {}).setdefault(ident, {})[t] = champ
            return textes.get(t, t)
        return rendre

    sortie = dict(donnees)
    for r in RUBRIQUES:
        sortie[r] = [appliquer(x, traducteur(r, x["id"], fr[r].get(x["id"], {})), rubrique=r) if x["statut"] == "publie" else x for x in donnees[r]]
    dessin, lieu = traducteur("dessins", "", fr["dessins"]), traducteur("lieux", "", fr["lieux"])
    sortie["dessins"] = {f: re.sub(r">([^<>]+)</text>", lambda m: f">{m[1] if CHIFFRES.fullmatch(m[1]) else dessin(m[1])}</text>", s) for f, s in donnees["dessins"].items()}
    sortie["valeurs"] = {}
    for f, v in donnees["valeurs"].items():
        if isinstance(v, list):  # un tableau
            sortie["valeurs"][f] = [{k: lieu(x) if k in ("pays", "nom") else x for k, x in ligne.items()} for ligne in v]
        else:  # un fond de carte
            sortie["valeurs"][f] = {**v, "pays": [{**p, "nom": lieu(p["nom"])} for p in v["pays"]]}
    return sortie, manque


def libelles():
    """Les libellés passés à dit("…") dans src/."""
    code = "\n".join(p.read_text(encoding="utf-8") for p in (RACINE / "src").rglob("*.js"))
    return sorted({json.loads(f'"{x}"') for x in re.findall(r'\bdit\("((?:[^"\\]|\\.)*)"', code)})


def nombres(texte, francais=False):
    if francais:
        texte = re.sub(r"(?<=\d),(?=\d)", ".", re.sub(r"(?<=\d)[ \u00a0\u202f](?=\d{3}(?!\d))", "", texte))
    return {float(n.replace(",", "")) for n in re.findall(r"\d+(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?", texte)}


def controler(anglais, francais, champ=None):
    """Ce qu'un programme peut voir : nombres différents, signes interdits, titre en question."""
    if not francais.strip():
        return ["vide"]
    err = [quoi for motif, quoi in INTERDITS if motif.search(francais)]
    a, f = nombres(anglais), nombres(francais, True)
    if a != f:
        err.append(f"nombres différents : {sorted(a ^ f)}")
    if champ in TITRES and TITRE_BANNI.search(francais):
        err.append("titre à rendre nominal")
    return err


def anglais(data=RACINE / "data"):
    """Les textes anglais, tels qu'ils sont écrits."""
    d = {r: lire(data / f"{r}.json", []) for r in RUBRIQUES}
    d["dessins"] = {p.name: p.read_text(encoding="utf-8") for p in sorted((data / "dessins").glob("*.svg"))}
    d["valeurs"] = {p.name: list(csv.DictReader(p.open(encoding="utf-8", newline=""))) for p in sorted((data / "valeurs").glob("*.csv"))}
    return d | {"valeurs": d["valeurs"] | {p.name: lire(p, {}) for p in sorted((data / "valeurs").glob("*.json"))}}


def bilan(data=RACINE / "data"):
    """(à traduire, à revoir) pour tout le site."""
    fr, d = charger(data), anglais(data)
    _, manque = traduire(d, fr)
    libres = [x for x in libelles() if x not in fr["interface"]]
    if libres:
        manque["interface"] = {"": dict.fromkeys(libres)}
    _, tout = traduire(d, {k: {} for k in fr})
    champs = {(r, i, t): c for r, ids in tout.items() for i, ts in ids.items() for t, c in ts.items()}
    revoir = []
    for r, contenu in fr.items():
        for i, ts in (contenu.items() if r in RUBRIQUES else [("", contenu)]):
            revoir += [f"{r}, {i or 'commun'}, « {t[:60]} » : {e}" for t, f in ts.items() if r != "interface" and (r, i, t) in champs for e in controler(t, f, champs[r, i, t])]
            revoir += [f"interface, « {t[:60]} » : {e}" for t, f in ts.items() if r == "interface" for e in controler(t, f)]
    return manque, revoir


def integrer(fichier, data=RACINE / "data"):
    recu, err = lire(fichier, {}), []
    for r, ids in recu.items():
        for i, ts in ids.items():
            err += [f"{r}, {i}, « {t[:60]} » : {e}" for t, f in ts.items() for e in controler(t, f)]
    if err:
        return err
    fr, d = charger(data), anglais(data)
    for r, ids in recu.items():
        for i, ts in ids.items():
            (fr[r].setdefault(i, {}) if r in RUBRIQUES else fr[r]).update(ts)
    _, vivants = traduire(d, {k: {} for k in fr})  # les phrases disparues de l'anglais s'en vont aussi du français
    for r in fr:
        if r == "interface":
            ecrire(RACINE / "src" / "fr.json", {t: fr[r][t] for t in libelles() if t in fr[r]})
        elif r in RUBRIQUES:
            ecrire(data / "fr" / f"{r}.json", {i: {t: fr[r][i][t] for t in ts if t in fr[r].get(i, {})} for i, ts in vivants.get(r, {}).items() if fr[r].get(i)})
        else:
            ecrire(data / "fr" / f"{r}.json", {t: fr[r][t] for t in vivants.get(r, {}).get("", {}) if t in fr[r]})
    return []


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    attente = RACINE / "collecte" / "a_traduire.json"
    if "--integrer" in sys.argv:
        erreurs = integrer(attente)
        print("\n".join(erreurs) or "Traductions rangées dans data/fr/")
        if erreurs:
            sys.exit(1)
        attente.unlink()
    manque, revoir = bilan()
    n = sum(len(ts) for ids in manque.values() for ts in ids.values())
    print(f"{n} texte(s) à traduire" + "".join(f"\n  {r} : {', '.join(i or 'commun' for i in ids)}" for r, ids in manque.items()))
    print("\n".join(["À revoir :", *revoir]) if revoir else "Rien à revoir")
    if "--a-traduire" in sys.argv and n:
        ecrire(attente, {r: {i: dict.fromkeys(ts, "") for i, ts in ids.items()} for r, ids in manque.items()})
        print(f"À remplir : {attente}")
    sys.exit(1 if n or revoir else 0)
