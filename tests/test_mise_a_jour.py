"""Collecte et publication, sans internet. Lancer : python -m unittest discover tests"""
import datetime as dt
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from agents import collecte, lecture, photos, publication
from agents.config import RACINE
from agents.journal import Journal
from agents.reseau import Panne, Refus, Reseau

JOUR = dt.date(2027, 1, 8)
FLUX = """<?xml version="1.0"?><rss><channel>
<item><title>A new AI model</title><link>https://ex.org/a/?utm_source=x</link><pubDate>Thu, 07 Jan 2027 10:00:00 GMT</pubDate><description>&lt;p&gt;Text&lt;/p&gt;</description></item>
<item><title>Toys and games</title><link>https://ex.org/b</link><pubDate>Thu, 07 Jan 2027 10:00:00 GMT</pubDate></item>
<item><title>An old AI story</title><link>https://ex.org/c</link><pubDate>Thu, 07 Jan 2021 10:00:00 GMT</pubDate></item>
</channel></rss>"""
LISTE = {"openai": {"format": "flux", "url": "https://ex.org/1", "filtre": True}, "mistral": {"format": "flux", "url": "https://ex.org/2"}}


class Dossier(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name)
        self.dossier, self.data = self.t / "collecte", self.t / "data"
        self.data.mkdir()
        for p in (RACINE / "data").glob("*.json"):
            shutil.copy2(p, self.data)
        self.journal = Journal(dossier=self.t / "journal")


class TestCollecte(Dossier):
    def collecter(self, lire, jour=JOUR):
        return collecte.collecter(jour, lire, self.dossier, self.data, self.journal, LISTE)

    def registre(self, ident):
        return next(s for s in collecte.lire_json(self.data / "sources.json", []) if s["id"] == ident)

    def test_deux_fois_de_suite_et_source_en_panne(self):
        def lire(url):
            if url.endswith("2"):
                raise Panne("muet")
            return FLUX
        _, sujets, alertes, _ = self.collecter(lire)
        self.assertEqual([s["titre"] for s in sujets], ["A new AI model"])  # ni hors sujet, ni ancien
        self.assertEqual(sujets[0]["extrait"], "Text")
        self.assertEqual(alertes, [])
        self.assertEqual(len(self.collecter(lire)[1]), 1)
        self.assertEqual(self.registre("mistral")["etat"], "partiel")
        self.assertEqual(len(self.collecter(lire, JOUR + dt.timedelta(7))[2]), 1)  # deux semaines de suite : alerte
        self.collecter(lambda u: FLUX, JOUR + dt.timedelta(8))
        self.assertEqual(self.registre("mistral")["etat"], "accessible")
        self.assertNotIn("remarque", self.registre("mistral"))

    def test_titres(self):
        self.assertTrue(collecte.meme_titre("Introducing the new Gemini model", "Introducing the new Gemini model."))
        self.assertFalse(collecte.meme_titre("Introducing GPT-6.2 for everyone", "Introducing GPT-6.3 for everyone"))

    def test_flux_piege(self):
        for texte in ("<!DOCTYPE x [<!ENTITY a 'b'>]><rss/>", "<rss><channel/></rss>", "pas du xml"):
            with self.subTest(texte=texte), self.assertRaises(Panne):
                collecte.lire_flux(texte)


class TestReseau(unittest.TestCase):
    def test_robots(self):
        for code, robots, permis in ((200, b"User-agent: *\nDisallow: /prive", False), (403, b"", False), (404, b"", True)):
            r = Reseau({"agent_utilisateur": "essai", "pause_s": 0.001, "delai_max_s": 1})
            r._ouvrir = lambda url: (code, robots, url) if url.endswith("robots.txt") else (200, b"ok", url)
            with self.subTest(code=code):
                if permis:
                    self.assertEqual(r.lire("https://ex.org/prive"), "ok")
                else:
                    self.assertRaises(Refus, r.lire, "https://ex.org/prive")

    def test_redirection_hors_liste(self):
        r = Reseau({"agent_utilisateur": "essai", "pause_s": 0.001, "delai_max_s": 1})
        r._ouvrir = lambda url: (404, b"", url) if url.endswith("robots.txt") else (200, b"ok", "https://ailleurs.org/")
        self.assertRaises(Refus, r.lire, "https://ex.org/a", {"ex.org"})


class TestPublication(Dossier):
    def setUp(self):
        super().setUp()
        for d in ("images", "valeurs", "dessins"):
            shutil.copytree(RACINE / "data" / d, self.data / d)
        modele = next(x for x in collecte.lire_json(self.data / "nouvelles.json", []) if x["id"] == "gemini-helium-sortie")
        self.x = {k: v for k, v in modele.items() if k not in publication.GERES} | {"id": "sujet-essai", "resume": "The price fell to $1.50 in 2026, a drop of 77%."}
        f = lecture.fichier(self.x["sources"][0]["url"], self.dossier)
        f.parent.mkdir(parents=True)
        f.write_text("The price is $1.50 in 2026.", encoding="utf-8")
        self.x["sources"] = self.x["sources"][:1]
        self.ecrire()

    def ecrire(self):
        collecte.ecrire_json(self.dossier / "brouillon.json", {"nouvelles": [self.x]})

    def verifier(self, verdict="accepte", ecarts=()):
        d = publication.preparer(self.dossier)
        collecte.ecrire_json(self.dossier / "verification.json", [{"id": e["id"], "empreinte": e["empreinte"], "verdict": verdict, "ecarts": list(ecarts)} for e in d])
        return d

    def publier(self, jour=JOUR):
        return publication.publier(self.journal, jour, self.dossier, self.data)

    def ids(self):
        return {x["id"]: x for x in collecte.lire_json(self.data / "nouvelles.json", [])}

    def test_accepte(self):
        self.assertIn(77.0, self.verifier()[0]["nombres_absents_des_sources"])
        self.assertEqual(self.publier(), (["sujet-essai"], []))
        self.assertEqual(self.ids()["sujet-essai"]["date_collecte"], "2027-01-08")
        self.assertFalse((self.dossier / "brouillon.json").exists())

    def test_refuse(self):
        self.verifier("refuse", ["77% is not in the source"])
        self.assertEqual(self.publier()[0], [])
        self.assertNotIn("sujet-essai", self.ids())

    def test_ecart_malgre_accord(self):
        self.verifier("accepte", ["wrong date"])
        self.assertEqual(self.publier()[0], [])

    def test_texte_modifie_apres_verification(self):
        self.verifier()
        self.x["resume"] += " It is the best."
        self.ecrire()
        self.assertRaises(publication.Blocage, self.publier)
        self.assertNotIn("sujet-essai", self.ids())

    def test_schema_refuse_rien_ne_bouge(self):
        self.x["resume"] = "a" * 500
        self.ecrire()
        self.verifier()
        avant = (self.data / "nouvelles.json").read_bytes()
        self.assertRaises(publication.Blocage, self.publier)
        self.assertEqual(avant, (self.data / "nouvelles.json").read_bytes())

    def test_deja_publie(self):
        self.x["id"] = "gemini-helium-sortie"
        self.ecrire()
        self.verifier()
        self.assertRaises(publication.Blocage, self.publier)
        self.x["changement"] = "Price corrected"
        self.ecrire()
        self.verifier()
        self.publier()
        x = self.ids()["gemini-helium-sortie"]
        self.assertEqual((x["historique"][-1]["changement"], x["date_collecte"]), ("Price corrected", "2027-01-01"))

    def test_source_non_lue_et_style(self):
        for champ, valeur in (("sources", self.x["sources"] + [{"titre": "x", "url": "https://ex.org/", "date_publication": None, "date_consultation": "2027-01-08"}]), ("titre", "A model — again")):
            garde, self.x[champ] = self.x[champ], valeur
            self.ecrire()
            with self.subTest(champ=champ):
                self.assertRaises(publication.Blocage, publication.preparer, self.dossier)
            self.x[champ] = garde


    def test_lot_separe(self):
        """Un lot lit les lectures communes et ne vide pas les sujets de la semaine."""
        lot = self.dossier / "lots" / "fiches-1"
        collecte.ecrire_json(lot / "brouillon.json", {"nouvelles": [self.x]})
        collecte.ecrire_json(self.dossier / "sujets.json", [{"id": "a"}])
        d = publication.preparer(lot, self.dossier)
        collecte.ecrire_json(lot / "verification.json", [{"id": e["id"], "empreinte": e["empreinte"], "verdict": "accepte", "ecarts": []} for e in d])
        self.assertEqual(publication.publier(self.journal, JOUR, lot, self.data, self.dossier)[0], ["sujet-essai"])
        self.assertEqual(len(collecte.lire_json(self.dossier / "sujets.json", [])), 1)
        self.assertRaises(publication.Blocage, publication.dossier_du_lot, "../data")

    def test_lots_complets(self):
        """Chaque élément prévu appartient à un lot et à un seul."""
        import tomllib
        lots = tomllib.loads((RACINE / "agents" / "lots.toml").read_text(encoding="utf-8"))
        dans = [(f, i) for lot in lots.values() for f in publication.TYPES for i in lot.get(f, [])]
        self.assertEqual(len(dans), len(set(dans)))
        connus = {(f, x["id"]): x["statut"] for f in publication.TYPES for x in collecte.lire_json(self.data / f"{f}.json", [])}
        self.assertEqual(set(dans) - set(connus), set())
        self.assertEqual({k for k, s in connus.items() if s == "prevu"} - set(dans), set())


class TestPhotos(Dossier):
    def test_licences(self):
        from PIL import Image
        Image.new("RGB", (1920, 1080)).save(self.t / "x.jpg")
        for licence, permis in (("CC BY-SA 4.0", True), ("Public domain", True), ("CC BY-NC 2.0", False), ("CC BY-NC-SA 4.0", False), ("", False)):
            (self.t / "x.json").write_text(json.dumps({"licence": licence, "auteur": "A", "licence_url": "", "page": "https://commons.wikimedia.org/x"}), encoding="utf-8")
            with self.subTest(licence=licence):
                if permis:
                    self.assertEqual(photos.preparer("x", self.t)["fichier"], "images/x.jpg")
                else:
                    self.assertRaises(ValueError, photos.preparer, "x", self.t)


if __name__ == "__main__":
    unittest.main()
