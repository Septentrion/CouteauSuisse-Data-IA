"""E9 - Tests par propriétés avec Hypothesis (4 min)

Plutôt que des exemples, on énonce des propriétés vraies pour TOUTE entrée ;
Hypothesis génère des centaines de cas et réduit le contre-exemple trouvé.

1. Aller-retour : fahrenheit_vers_celsius(celsius_vers_fahrenheit(t)) ≈ t
   pour t dans st.floats(min_value=-100, max_value=100).
2. normaliser(valeurs) conserve la longueur et donne des valeurs dans [0, 1],
   pour st.lists(st.floats(min_value=-1e6, max_value=1e6), min_size=1).
   Lancez : quel contre-exemple Hypothesis trouve-t-il ?
   Corrigez meteo/conversions.py, puis relancez.
"""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from meteo.conversions import celsius_vers_fahrenheit, fahrenheit_vers_celsius, normaliser


def test_aller_retour_celsius_fahrenheit():
    pytest.skip("à compléter")


def test_normaliser_reste_dans_zero_un():
    pytest.skip("à compléter")
