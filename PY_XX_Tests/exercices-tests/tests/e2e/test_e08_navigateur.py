"""E8 - De bout en bout avec Playwright (4 min)

Le conftest.py voisin démarre l'API (avec un client factice : Paris = 12.5 °C)
et fixe base_url. La fixture `page` est fournie par pytest-playwright.

1. Ouvrez "/", saisissez Paris dans le champ « Ville », cliquez sur « Afficher » ;
   attendez que la zone de rôle "status" affiche "Paris : 12.5 °C".
2. Même parcours avec Atlantis : le message contient "ville inconnue".

Utilisez get_by_label, get_by_role et expect(...).
Pour regarder : uv run pytest tests/e2e --headed --slowmo 500
"""

import pytest
from playwright.sync_api import Page, expect


def test_afficher_la_meteo_d_une_ville(page: Page):
    pytest.skip("à compléter")


def test_ville_inconnue(page: Page):
    pytest.skip("à compléter")
