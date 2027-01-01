"""Télécharge une page en respectant robots.txt et une pause entre deux requêtes vers le même site.

Exemple : Reseau(charger()["collecte"]).lire("https://deepmind.google/blog/rss.xml")
"""
import collections
import gzip
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser

TAILLE_MAX = 8_000_000  # octets


class Refus(Exception):
    """Le site n'autorise pas la lecture automatique."""


class Panne(Exception):
    """Le site n'a pas répondu correctement."""


class Reseau:
    def __init__(self, reglages):
        self.agent, self.pause, self.delai = reglages["agent_utilisateur"], reglages["pause_s"], reglages["delai_max_s"]
        self._robots, self._derniere = {}, {}
        self._verrous = collections.defaultdict(threading.Lock)  # un site à la fois, même quand plusieurs sources se lisent en parallèle

    def _ouvrir(self, url):
        """Renvoie (code, octets, adresse finale)."""
        hote = urllib.parse.urlsplit(url).netloc
        attente = self._derniere.get(hote, -1e9) + self.pause - time.monotonic()
        if attente > 0:
            time.sleep(attente)
        demande = urllib.request.Request(url, headers={"User-Agent": self.agent, "Accept-Encoding": "gzip"})
        try:
            try:
                r = urllib.request.urlopen(demande, timeout=self.delai)
            except urllib.error.HTTPError as e:
                r = e
            with r:
                corps = r.read(TAILLE_MAX + 1)
                if r.headers.get("Content-Encoding") == "gzip":
                    corps = gzip.decompress(corps)
                code, finale = r.status, r.geturl()
        except (OSError, EOFError, ValueError) as e:
            raise Panne(f"{hote} : {type(e).__name__}") from None
        finally:
            self._derniere[hote] = time.monotonic()
        if len(corps) > TAILLE_MAX:
            raise Panne(f"{hote} : page trop lourde")
        return code, corps, finale

    def _regles(self, url):
        """Lit robots.txt une fois par site. Absent : tout est permis. Refusé : rien ne l'est."""
        p = urllib.parse.urlsplit(url)
        if p.netloc not in self._robots:
            code, corps, _ = self._ouvrir(f"{p.scheme}://{p.netloc}/robots.txt")
            if code >= 500 or code == 429:
                raise Panne(f"{p.netloc} : robots.txt répond {code}")
            regles = urllib.robotparser.RobotFileParser()
            texte = corps.decode("utf-8", "replace")
            if code in (401, 403):
                regles.disallow_all = True
            elif code >= 400 or "<html" in texte[:500].lower():
                regles.allow_all = True
            else:
                regles.parse(texte.splitlines())
            self._robots[p.netloc] = regles
        return self._robots[p.netloc]

    def lire(self, url, hotes=None, aussi=(), refuses=()):
        """Texte de la page. `hotes` limite les sites permis, redirections comprises.
        `aussi` : autres noms de robots que robots.txt doit accepter. `refuses` : sites à ne jamais ouvrir."""
        interdit = lambda u: any(h == r or h.endswith("." + r) for h in [urllib.parse.urlsplit(u).netloc] for r in refuses)
        if not url.startswith("https://"):
            raise Refus(f"adresse non sécurisée : {url}")
        if hotes is not None and urllib.parse.urlsplit(url).netloc not in hotes:
            raise Refus(f"site hors de la liste : {url}")
        if interdit(url):
            raise Refus("les conditions de ce site interdisent les robots")
        with self._verrous[urllib.parse.urlsplit(url).netloc]:
            if not all(self._regles(url).can_fetch(a, url) for a in (self.agent, *aussi)):
                raise Refus(f"robots.txt interdit {url}")
            code, corps, finale = self._ouvrir(url)
        if hotes is not None and urllib.parse.urlsplit(finale).netloc not in hotes:
            raise Refus(f"redirection hors de la liste : {finale}")
        if interdit(finale):
            raise Refus(f"redirection vers un site qui interdit les robots : {finale}")
        if aussi and urllib.parse.urlsplit(finale).netloc != urllib.parse.urlsplit(url).netloc and not all(self._regles(finale).can_fetch(a, finale) for a in (self.agent, *aussi)):
            raise Refus(f"robots.txt interdit {finale}")
        if code in (401, 403):
            raise Refus(f"le site répond {code}")
        if code != 200:
            raise Panne(f"le site répond {code}")
        return corps.decode("utf-8", "replace")
