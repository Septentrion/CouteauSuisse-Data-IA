"""E7 - Tester une route FastAPI (5 min)

GET /temperature/{ville} utilise la dépendance get_client.

1. Écrivez une fixture `http` qui remplace get_client par un Mock
   (app.dependency_overrides[get_client] = lambda: faux_client),
   renvoie un TestClient(app), puis nettoie les surcharges.
2. 12.5 °C -> statut 200 et {"ville": "Paris", "bulletin": "Paris : 12.5 °C"}.
3. VilleInconnue -> statut 404.
"""

from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from meteo.api import app, get_client
from meteo.client import VilleInconnue


def test_temperature_d_une_ville():
    pytest.skip("à compléter")


def test_ville_inconnue():
    pytest.skip("à compléter")
