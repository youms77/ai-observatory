"""Garde le texte d'une source ouverte dans collecte/lectures/ (jamais envoyé sur GitHub).

Exemples :
    python -m agents --lire https://deepmind.google/blog/...
    python -m agents --lire https://www.gov.za/... --page                      une seule page, hors de la liste
    python -m agents --lire https://openai.com/index/... --depuis page.txt     texte copié depuis le navigateur
"""
import hashlib
import html
import re
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .collecte import DOSSIER, adresse, sources
from .config import charger
from .reseau import Panne, Refus, Reseau


def fichier(url, dossier=DOSSIER):
    """Un fichier par adresse : le contrôle des chiffres retrouve ainsi la lecture de chaque source."""
    cle = adresse(url)
    return dossier / "lectures" / f"{re.sub(r'[^a-z0-9]+', '-', cle.lower())[:60].strip('-')}-{hashlib.sha256(cle.encode()).hexdigest()[:6]}.txt"


def en_texte(page):
    page = re.sub(r"(?is)<(script|style|noscript|svg|nav|footer)\b.*?</\1>", " ", page)
    page = re.sub(r"(?i)<(br|/p|/h\d|/li|/tr|/div)\b[^>]*>", "\n", page)
    page = html.unescape(re.sub(r"<[^>]+>", " ", page))
    return "\n".join(x for x in (re.sub(r"\s+", " ", ligne).strip() for ligne in page.split("\n")) if len(x) > 1)


def hotes_permis():
    """Sites que le script peut ouvrir : ceux de sources.toml dont lecture = "script", et ceux de config.toml."""
    return set(charger()["lecture"]["hotes"]) | {h for s in sources().values() if s["lecture"] == "script"
            for h in [urllib.parse.urlsplit(s["url"]).netloc, *s.get("hotes", [])]}


LECTEUR = ("Claude-User",)  # le nom sous lequel Claude ouvre une page à la demande d'une personne


def lire_lot(urls, page=False, dossier=DOSSIER):
    """Plusieurs adresses à la fois, une seule requête à la fois par site. Renvoie [(adresse, fichier et taille, ou l'erreur)]."""
    reseau = Reseau(charger()["collecte"])
    def une(url):
        try:
            return url, lire(url, dossier=dossier, page=page, reseau=reseau)
        except (Refus, Panne, OSError) as e:
            return url, e
    with ThreadPoolExecutor(12) as file:
        return list(file.map(une, urls))


def lire(url, depuis=None, dossier=DOSSIER, page=False, reseau=None):
    """page=True : une seule page d'un site hors liste, si robots.txt accepte aussi Claude et si le site n'est pas refusé."""
    if depuis:
        texte = Path(depuis).read_text(encoding="utf-8")
    elif page:
        reglages = charger()
        texte = en_texte((reseau or Reseau(reglages["collecte"])).lire(url, aussi=LECTEUR, refuses=reglages["lecture"]["refuses"]))
    else:
        if urllib.parse.urlsplit(url).netloc not in hotes_permis():
            raise Refus("ce site n'est pas dans la liste : ajouter --page pour ouvrir cette seule page, ou la copier du navigateur, puis --depuis")
        texte = en_texte((reseau or Reseau(charger()["collecte"])).lire(url, hotes_permis()))
    if len(texte) < 200:
        raise Refus("moins de 200 caractères lus : la page n'a pas livré son texte")
    f = fichier(url, dossier)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(texte, encoding="utf-8", newline="\n")
    return f, len(texte)
