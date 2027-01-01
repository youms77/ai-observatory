"""Version française. Lancer : python -m unittest discover tests"""
import unittest

import langues


class TestLangues(unittest.TestCase):
    def test_site_traduit(self):
        """Aucun texte ni libellé sans français, aucun écart repérable par programme."""
        manque, revoir = langues.bilan()
        self.assertEqual((manque, revoir), ({}, []))

    def test_nombres(self):
        self.assertEqual(langues.controler("It costs $1,200, or 32.5%.", "Le prix est de 1 200 $, soit 32,5 %."), [])
        self.assertTrue(langues.controler("It costs $8.", "Le prix est de 9 $."))

    def test_style(self):
        for texte, champ in (("Ce que change le modèle", "titre"), ("Comment agir", "nom"), ("Un modèle \u2014 encore", None), ("", None)):
            with self.subTest(texte=texte):
                self.assertTrue(langues.controler("A model", texte, champ))
        self.assertEqual(langues.controler("How a model learns", "Apprentissage d'un modèle", "titre"), [])

    def test_phrase_modifiee(self):
        """Une phrase anglaise retouchée redevient à traduire."""
        d, fr = langues.anglais(), langues.charger()
        x = next(x for x in d["nouvelles"] if x["statut"] == "publie")
        x["resume"] += " One more sentence."
        self.assertEqual(list(langues.traduire(d, fr)[1]["nouvelles"]), [x["id"]])


if __name__ == "__main__":
    unittest.main()
