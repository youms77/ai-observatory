"""Les outils de la mise à jour. La marche à suivre est dans .claude/skills/mets-a-jour/SKILL.md.

    python -m agents --essai              contrôle l'installation, sans internet
    python -m agents --collecte           lit les sources, garde les sujets nouveaux
    python -m agents --lire ADRESSE       garde le texte d'une source (--depuis FICHIER : texte copié du navigateur)
    python -m agents --photo NOM          prépare une photo déjà téléchargée
    python -m agents --preparer           contrôle le brouillon et prépare la vérification
    python -m agents --publier            publie ce que le vérificateur a accepté
    python -m agents --reste              avancement de « complète le site »

--preparer et --publier acceptent --lot NOM.
"""
import argparse
import json
import sys

from .collecte import DOSSIER, collecter
from .config import RACINE, ErreurConfig, charger
from .journal import Journal, masquer
from .lecture import lire
from .photos import preparer as preparer_photo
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


def collecte():
    bilan, sujets, alertes, rappels = collecter()
    for ident, nouveaux, message in bilan:
        print(f"{'PANNE' if nouveaux is None else f'{nouveaux:>5}'}  {ident} : {message}")
    for titre, liste in (("ALERTE", alertes), ("À FAIRE", rappels)):
        for x in liste:
            print(f"{titre} : {x}")
    print(f"\n{len(sujets)} sujet(s) à trier, dans collecte/sujets.json")


def main():
    for flux in (sys.stdout, sys.stderr):
        flux.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(prog="python -m agents", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = p.add_mutually_exclusive_group(required=True)
    for nom in ("essai", "collecte", "preparer", "publier", "reste"):
        g.add_argument(f"--{nom}", action="store_true")
    g.add_argument("--lire", metavar="ADRESSE")
    g.add_argument("--photo", metavar="NOM")
    p.add_argument("--depuis", metavar="FICHIER", help="avec --lire : texte déjà copié")
    p.add_argument("--lot", metavar="NOM", help="avec --preparer ou --publier")
    o = p.parse_args()
    try:
        if o.essai:
            return essai()
        if o.collecte:
            collecte()
        elif o.lire:
            f, n = lire(o.lire, o.depuis)
            print(f"{n} caractères dans {f.relative_to(RACINE).as_posix()}")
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
