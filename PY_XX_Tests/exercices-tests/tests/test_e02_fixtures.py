"""E2 (bonus) - Fixtures et tmp_path (3 min)

lire_mesures(chemin) lit un CSV « ville,temperature » et regroupe par ville.

1. Écrivez une fixture `fichier_mesures` qui crée, dans tmp_path, un fichier :
       ville,temperature
       Paris,12.5
       Lyon,9
       Paris,14.5
   et renvoie son chemin.
2. Vérifiez que lire_mesures renvoie {"Paris": [12.5, 14.5], "Lyon": [9.0]}.
3. Vérifiez qu'un fichier réduit à l'en-tête donne {}.
"""

import pytest

from meteo.mesures import lire_mesures


def test_les_mesures_sont_regroupees_par_ville():
    pytest.skip("à compléter")


def test_un_fichier_sans_mesure():
    pytest.skip("à compléter")
