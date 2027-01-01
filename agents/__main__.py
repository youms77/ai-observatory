"""Les outils de la mise à jour. La marche à suivre est dans .claude/skills/mets-a-jour/SKILL.md.

    python -m agents --essai              contrôle l'installation, sans internet
    python -m agents --collecte           lit les sources, garde les sujets nouveaux
    python -m agents --recherches         les recherches web à faire, dates remplies
    python -m agents --ajouter            range collecte/trouves.json (résultats des recherches) avec les sujets
    python -m agents --couverture         sujets par région et par thème
    python -m agents --lire ADRESSE       garde le texte d'une source (plusieurs adresses possibles ; --page : site hors liste ; --depuis FICHIER : texte copié du navigateur)
    python -m agents --photo NOM          prépare une photo déjà téléchargée
    python -m agents --preparer           contrôle le brouillon et prépare la vérification
    python -m agents --publier            publie ce que le vérificateur a accepté
    python -m agents --reste              avancement de « complète le site »

--preparer et --publier acceptent --lot NOM. --collecte, --recherches et --ajouter acceptent --jours N.
--collecte --blanc essaie la collecte dans collecte/essai/ sans rien retenir : ni sujets, ni état des sources.
"""
import argparse
import json
import shutil
import sys

from .collecte import DOSSIER, FENETRE, ajouter, collecter, lire_json
from .config import RACINE, ErreurConfig, charger
from .journal import Journal, masquer
from .lecture import lire, lire_lot
from .photos import preparer as preparer_photo
from .recherches import couverture, couverture_actuelle, requetes
from .publication import Blocage, dossier_du_lot, preparer, publier, reste, valider
from .reseau import Panne, Refus


def essai():
    journal = Journal(essai=True)
    for nom, controle, bon in (("configuration", charger, "réglages corrects"),
                               ("données", lambda: valider(RACINE / "data"), "data/ respecte les schémas")):
        try:
            controle()
            message, niveau = bon, "info"
        except (ErreurConfig, Blocage, OSError) as e:
            message, niveau = str(e), "erreur"
        journal.noter(nom, message, niveau)
        print(f"{'OK    ' if niveau == 'info' else 'ERREUR'} {nom} : {masquer(message)}")
    print("Aucun appel payant.")
    return 1 if journal.erreurs else 0


def collecte(jours, blanc):
    dossier, data = DOSSIER, RACINE / "data"
    if blanc:  # tout se passe dans une copie : rien n'est retenu, et aucun sujet n'est « déjà vu »
        dossier = DOSSIER / "essai"
        data = dossier / "data"
        data.mkdir(parents=True, exist_ok=True)
        for f in ("sujets.json", "vues.json", "etat.json"):
            (dossier / f).unlink(missing_ok=True)
        for f in ("sources", "nouvelles", "modeles", "indicateurs"):
            shutil.copy2(RACINE / "data" / f"{f}.json", data)
    bilan, sujets, alertes, rappels = collecter(dossier=dossier, data=data, fenetre=jours, journal=Journal(essai=blanc))
    for ident, nouveaux, message in bilan:
        print(f"{'PANNE' if nouveaux is None else f'{nouveaux:>5}'}  {ident} : {message}")
    for titre, liste in (("ALERTE", alertes), ("À FAIRE", rappels)):
        for x in liste:
            print(f"{titre} : {x}")
    print(f"\n{len(sujets)} sujet(s) à trier, dans {(dossier / 'sujets.json').relative_to(RACINE).as_posix()}\n\n{couverture(sujets)}")


def main():
    for flux in (sys.stdout, sys.stderr):
        flux.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(prog="python -m agents", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = p.add_mutually_exclusive_group(required=True)
    for nom in ("essai", "collecte", "recherches", "ajouter", "couverture", "preparer", "publier", "reste"):
        g.add_argument(f"--{nom}", action="store_true")
    g.add_argument("--lire", metavar="ADRESSE", nargs="+")
    g.add_argument("--photo", metavar="NOM")
    p.add_argument("--depuis", metavar="FICHIER", help="avec --lire : texte déjà copié")
    p.add_argument("--page", action="store_true", help="avec --lire : une seule page d'un site hors de la liste")
    p.add_argument("--jours", type=int, default=FENETRE, help="période couverte, en jours")
    p.add_argument("--blanc", action="store_true", help="avec --collecte : essai sans rien retenir")
    p.add_argument("--lot", metavar="NOM", help="avec --preparer ou --publier")
    o = p.parse_args()
    try:
        if o.essai:
            return essai()
        if o.collecte:
            collecte(o.jours, o.blanc)
        elif o.recherches:
            for i, r in enumerate(requetes(fenetre=o.jours), 1):
                print(f"{i:>2}. [{r['region']}, {r['theme']}{', ' + r['langue'] if 'langue' in r else ''}] {r['requete']}")
            print(f"\nNe garder que ce qui date du {r['depuis']} ou d'après.")
        elif o.ajouter:
            n, refuses = ajouter(lire_json(DOSSIER / "trouves.json", []), fenetre=o.jours)
            print(f"{n} sujet(s) ajouté(s)" + "".join(f"\nécarté : {t} ({raison})" for t, raison in refuses))
        elif o.couverture:
            print(couverture_actuelle())
        elif o.lire:
            if o.depuis and len(o.lire) > 1:
                raise ValueError("--depuis va avec une seule adresse")
            lus = [(o.lire[0], lire(o.lire[0], o.depuis))] if o.depuis else lire_lot(o.lire, page=o.page)
            for url, r in lus:
                print(f"REFUS {url} : {r}" if isinstance(r, Exception) else f"{r[1]} caractères dans {r[0].relative_to(RACINE).as_posix()}")
            return 1 if all(isinstance(r, Exception) for _, r in lus) else 0
        elif o.photo:
            print(json.dumps(preparer_photo(o.photo), ensure_ascii=False, indent=2))
        elif o.preparer:
            for x in preparer(dossier_du_lot(o.lot), DOSSIER):
                absents = x["nombres_absents_des_sources"]
                print(f"{x['id']} : prêt" + (f" ; nombres absents des sources, à justifier : {absents}" if absents else ""))
        elif o.reste:
            for nom, titre, a_faire, total in reste():
                print(f"{total - len(a_faire):>2}/{total}  {nom} : {titre}" + (f" ; reste {', '.join(a_faire)}" if a_faire else ""))
        else:
            publies, refuses = publier(Journal(), dossier=dossier_du_lot(o.lot), commun=DOSSIER)
            print("Publié : " + (", ".join(publies) or "rien"))
            for ident, ecarts in refuses:
                print(f"Refusé : {ident} : {' ; '.join(ecarts)}")
    except (Blocage, Refus, Panne, ErreurConfig, ValueError, OSError) as e:
        print(f"ARRÊT : {masquer(str(e))}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
