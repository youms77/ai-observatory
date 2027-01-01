"""Lit et contrôle agents/config.toml.

Exemple : charger()["modeles"]["trieur"]  ->  "claude-sonnet-5-6"
"""
import os
import tomllib
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
FICHIER = Path(__file__).with_name("config.toml")
ROLES = ("trieur", "redacteur", "verificateur")
TARIFS = ("entree", "sortie", "cache_ecriture", "cache_lecture")
VARIABLE_CLE = "ANTHROPIC_API_KEY"


class ErreurConfig(Exception):
    """Réglage absent ou impossible."""


def _positif(section, nom, ou):
    v = section.get(nom)
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v <= 0:
        raise ErreurConfig(f"{ou}.{nom} doit être un nombre supérieur à 0")


def charger(fichier=FICHIER):
    try:
        c = tomllib.loads(Path(fichier).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ErreurConfig(f"{fichier} est absent") from None
    except tomllib.TOMLDecodeError as e:
        raise ErreurConfig(f"{Path(fichier).name} est mal formé : {e}") from None
    for section in ("depense", "modeles", "prix", "collecte", "lecture"):
        if not isinstance(c.get(section), dict):
            raise ErreurConfig(f"section [{section}] absente")
    _positif(c["depense"], "plafond_usd", "depense")
    for role in ROLES:
        modele = c["modeles"].get(role)
        if modele not in c["prix"]:  # sans prix, le plafond de dépense ne pourrait pas agir
            raise ErreurConfig(f"modeles.{role} : aucun prix pour « {modele} »")
        for t in TARIFS:
            _positif(c["prix"][modele], t, f"prix.{modele}")
    for nom in ("pause_s", "delai_max_s"):
        _positif(c["collecte"], nom, "collecte")
    if not c["collecte"].get("agent_utilisateur"):
        raise ErreurConfig("collecte.agent_utilisateur est vide")
    return c


def cle_presente():
    """Dit si la clé existe. Ne la renvoie jamais."""
    return bool(os.environ.get(VARIABLE_CLE, "").strip())
