"""E3 - Bouchon / stub (3 min)

bulletin(ville, client) appelle client.temperature(ville). Pas question
d'appeler le vrai service web : remplacez le client par un Mock dont
`temperature` renvoie une valeur préparée (return_value).

1. 38 °C -> "Nice : 38.0 °C, canicule" ; -3 °C -> "... gel" ; 20 °C -> "Nice : 20.0 °C".
2. Avec side_effect, faites lever VilleInconnue au client : bulletin doit la laisser passer.
"""

from unittest.mock import Mock

import pytest

from meteo.alertes import bulletin
from meteo.client import VilleInconnue


def test_bulletin():
    pytest.skip("à compléter")


def test_bulletin_pour_une_ville_inconnue():
    pytest.skip("à compléter")
