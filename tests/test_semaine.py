"""Collecte élargie, tri sans quota et semaine chargée, sans internet. Lancer : python -m unittest discover tests"""
import datetime as dt
import json
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

from agents import collecte, lecture, photos, publication, recherches
from agents.config import RACINE
from agents.journal import Journal
from agents.reseau import Refus, Reseau

JOUR = dt.date(2027, 1, 8)


class TestFiltre(unittest.TestCase):
    def test_plusieurs_langues(self):
        for t in ("New AI model for hospitals", "L'intelligence artificielle au Sénégal", "Startup de IA levanta fundos", "Ley de inteligencia artificial en Chile",
                  "人工智能机器人亮相", "生成AIの新モデル", "الذكاء الاصطناعي في المغرب", "Humanoid robots enter a factory"):
            with self.subTest(t=t):
                self.assertTrue(collecte.parle_d_ia(t))
        for t in ("Toys and games", "Robo a un banco en Bogotá", "J'ai mangé du pain", "El aire de Madrid"):
            with self.subTest(t=t):
                self.assertFalse(collecte.parle_d_ia(t))

    def test_date_dans_l_adresse(self):
        debut = dt.date(2026, 12, 22)
        self.assertTrue(collecte.ancien("https://ex.org/2026/07/21/un-proces", debut))
        self.assertFalse(collecte.ancien("https://ex.org/2026/12/30/un-proces", debut))
        self.assertFalse(collecte.ancien("https://ex.org/un-proces", debut))


class TestListes(unittest.TestCase):
    def test_chaque_source_est_inscrite_et_classee(self):
        registre = {s["id"] for s in json.loads((RACINE / "data" / "sources.json").read_text(encoding="utf-8"))}
        traduites = json.loads((RACINE / "data" / "fr" / "sources.json").read_text(encoding="utf-8"))
        self.assertTrue(traduites)
        liste, noms = tomllib.loads((RACINE / "agents" / "sources.toml").read_text(encoding="utf-8")), recherches.charger_liste()
        sources = {k: v for k, v in liste.items() if isinstance(v, dict) and "url" in v}
        self.assertGreater(len(sources), 50)
        for ident, s in sources.items():
            with self.subTest(source=ident):
                self.assertIn(ident, registre)
                self.assertIn(s["region"], noms["regions"])
                self.assertIn(s["theme"], noms["themes"])

    def test_une_recherche_par_region_et_par_theme(self):
        r, noms = recherches.requetes(JOUR), recherches.charger_liste()
        self.assertEqual({x["region"] for x in r if x.get("region")} - set(noms["regions"]), set())
        for cle, attendus in (("region", noms["regions"]), ("theme", noms["themes"])):
            manquent = set(attendus) - {x.get(cle) for x in r} - {"monde", "autre"}
            self.assertEqual(manquent, set(), f"{cle} sans recherche")
        for langue in ("français", "espagnol", "portugais", "arabe", "chinois"):
            self.assertTrue(any(x.get("langue") == langue for x in r), langue)
        self.assertFalse(any("{" in x["requete"] for x in r))


class TestReseauElargi(unittest.TestCase):
    def test_un_site_de_la_liste_des_refus(self):
        from agents.config import charger
        refuses = charger()["lecture"]["refuses"]
        self.assertTrue(refuses)
        with tempfile.TemporaryDirectory() as t, self.assertRaises(Refus):
            lecture.lire(f"https://{refuses[0]}/article", dossier=Path(t), page=True)


class TestSemaineChargee(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name)
        self.data, self.dossier = self.t / "data", self.t / "collecte"
        shutil.copytree(RACINE / "data", self.data, ignore=shutil.ignore_patterns("brut"))
        self.base = next(x for x in json.loads((self.data / "nouvelles.json").read_text(encoding="utf-8")) if x["id"] == "gemini-helium-sortie")

    def brouillon(self, n):
        xs = [{k: v for k, v in self.base.items() if k not in publication.GERES} | {"id": f"essai-{k}", "sources": self.base["sources"][:1]} for k in range(n)]
        collecte.ecrire_json(self.dossier / "brouillon.json", {"nouvelles": xs})
        f = lecture.fichier(self.base["sources"][0]["url"], self.dossier)
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("texte", encoding="utf-8")

    def accepter(self, n, entrees):
        collecte.ecrire_json(self.dossier / f"verification-{n}.json", [{"id": e["id"], "empreinte": e["empreinte"], "verdict": "accepte", "ecarts": []} for e in entrees])

    def test_trente_nouveautes_en_quatre_lots(self):
        self.brouillon(30)
        publication.preparer(self.dossier)
        lots = sorted(self.dossier.glob("a_verifier-*.json"))
        self.assertEqual(len(lots), 4)
        for k, p in enumerate(lots, 1):
            self.accepter(k, json.loads(p.read_text(encoding="utf-8")))
        publies, refuses = publication.publier(Journal(dossier=self.t / "journal"), JOUR, self.dossier, self.data)
        self.assertEqual((len(publies), refuses), (30, []))
        self.assertEqual(list(self.dossier.glob("*verif*.json")), [])

    def test_seuls_les_textes_corriges_repartent(self):
        self.brouillon(10)
        e = publication.preparer(self.dossier)
        self.accepter(1, e[:9])
        publication.preparer(self.dossier)
        restent = json.loads((self.dossier / "a_verifier-1.json").read_text(encoding="utf-8"))
        self.assertEqual([x["id"] for x in restent], ["essai-9"])

    def test_un_refus_l_emporte(self):
        self.brouillon(1)
        e = publication.preparer(self.dossier)
        self.accepter(1, e)
        collecte.ecrire_json(self.dossier / "verification-2.json", [{"id": e[0]["id"], "empreinte": e[0]["empreinte"], "verdict": "refuse", "ecarts": ["faux"]}])
        self.assertEqual([v["verdict"] for v in publication.verdicts(self.dossier)], ["refuse"])

    def test_la_photo_ne_change_pas_l_empreinte_mais_le_texte_oui(self):
        x = {"id": "a", "titre": "T", "images": {"grande": {"fichier": "a"}, "schema": {"v": 1}}}
        self.assertEqual(publication.empreinte(x), publication.empreinte(x | {"images": {"grande": {"fichier": "b"}, "schema": {"v": 1}}}))
        self.assertNotEqual(publication.empreinte(x), publication.empreinte(x | {"images": {"grande": {"fichier": "a"}, "schema": {"v": 2}}}))
        self.assertNotEqual(publication.empreinte(x), publication.empreinte(x | {"titre": "U"}))


class TestPhotos(unittest.TestCase):
    def preparees(self, image):
        from PIL import Image
        with tempfile.TemporaryDirectory() as t:
            d, mesures = Path(t), []
            for nom in ("sujet", "sujet-2"):
                image.convert("RGB").save(d / f"{nom}.jpg")
                (d / f"{nom}.json").write_text(json.dumps({"licence": "CC BY 4.0", "auteur": "A", "licence_url": "", "page": "p"}), encoding="utf-8")
                photos.preparer(nom, d)
                with Image.open(d / "pret" / f"{nom}.jpg") as prete:
                    mesures.append((prete.width, (d / "pret" / f"{nom}.jpg").stat().st_size))
            return mesures

    def test_la_seconde_photo_est_plus_petite(self):
        from PIL import Image
        (a, _), (b, _) = self.preparees(Image.linear_gradient("L").resize((2000, 1200)))
        self.assertEqual((a, b), (photos.LARGEUR, photos.SECONDE))

    def test_une_photo_tres_detaillee_passe_sous_la_limite_de_poids(self):
        from PIL import Image
        for largeur, poids in self.preparees(Image.effect_noise((2000, 1200), 90)):
            self.assertLessEqual(poids, photos.POIDS_MAX)
            self.assertGreater(largeur, 800)


if __name__ == "__main__":
    unittest.main()
