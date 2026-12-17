"""Lecture d'un fichier CSV de relevés : une ligne `ville,temperature` par mesure."""

import csv
from pathlib import Path


def lire_mesures(chemin: str | Path) -> dict[str, list[float]]:
    """Regroupe les températures par ville."""
    resultat: dict[str, list[float]] = {}
    with open(chemin, newline="", encoding="utf-8") as f:
        for ligne in csv.DictReader(f):
            resultat.setdefault(ligne["ville"], []).append(float(ligne["temperature"]))
    return resultat
