"""Lancer : python -m unittest discover tests"""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from agents import config
from agents.journal import Journal


class TestJournal(unittest.TestCase):
    def test_cle_et_dossier_personnel_masques(self):
        fausse = "cle-factice-123"
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {config.VARIABLE_CLE: fausse}):
            j = Journal(dossier=d)
            j.noter("x", f"refus de {fausse}", "erreur", url=["a", {"b": fausse + " sk-ant-api03-Ab_9"}],
                    chemin=Path.home() / "projet", repr=repr(str(Path.home())))
            texte = j.fichier.read_text(encoding="utf-8")
        for secret in (fausse, "sk-ant-", Path.home().name):
            self.assertNotIn(secret, texte)
        self.assertEqual(json.loads(texte)["niveau"], "erreur")
        self.assertEqual(j.erreurs, 1)


class TestConfig(unittest.TestCase):
    def charger(self, avant, apres):
        texte = config.FICHIER.read_text(encoding="utf-8")
        self.assertIn(avant, texte)
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "config.toml"
            f.write_text(texte.replace(avant, apres), encoding="utf-8")
            return config.charger(f)

    def test_config_du_projet(self):
        self.assertGreater(config.charger()["depense"]["plafond_usd"], 0)

    def test_refus(self):
        for avant, apres in (("plafond_usd = 2.00", "plafond_usd = 0"), ("plafond_usd = 2.00", "plafond_usd = true"),
                             ('trieur = "claude-sonnet-5-6"', 'trieur = "modele-sans-prix"'), ("sortie = 10.00", ""), ("[collecte]", "[collecte")):
            with self.subTest(apres=apres), self.assertRaises(config.ErreurConfig):
                self.charger(avant, apres)


if __name__ == "__main__":
    unittest.main()
