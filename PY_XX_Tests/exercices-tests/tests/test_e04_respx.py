"""E4 (bonus) - Simuler l'API HTTP avec respx (4 min)

ClientMeteo.temperature fait un vrai GET sur {URL_API}/actuel?ville=...
Avec le décorateur @respx.mock, interceptez la requête :

    respx.get(f"{URL_API}/actuel").mock(return_value=httpx.Response(200, json={...}))

1. Réponse 200 {"temperature": 21.5} -> 21.5, et la route a bien été appelée.
2. Réponse 404 -> VilleInconnue.
3. Réponse 503 -> httpx.HTTPStatusError.
"""

import httpx
import pytest
import respx

from meteo.client import URL_API, ClientMeteo, VilleInconnue


def test_temperature_lue_dans_la_reponse():
    pytest.skip("à compléter")


def test_ville_inconnue():
    pytest.skip("à compléter")


def test_erreur_serveur():
    pytest.skip("à compléter")
