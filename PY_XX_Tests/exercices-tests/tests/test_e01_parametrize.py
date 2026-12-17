"""E1 - Premiers tests (3 min)

1. Testez celsius_vers_fahrenheit avec @pytest.mark.parametrize sur au moins
   quatre cas : 0 -> 32, 100 -> 212, -40 -> -40, 37 -> 98.6.
   Attention aux flottants : utilisez pytest.approx.
2. Testez moyenne([10, 12, 14]).
3. Vérifiez que moyenne([]) lève ValueError (pytest.raises).

Lancer : uv run pytest tests/test_e01_parametrize.py -v
"""

import pytest

from meteo.conversions import (celsius_vers_fahrenheit, moyenne)


@pytest.mark.parametrize(
    "celsius, fahrenheit",
    [(0, 32), (100, 212), (-40, -40), (37, 98.6)],
)
def test_conversion(celsius, fahrenheit):
    resultat = celsius_vers_fahrenheit(celsius)
    assert resultat == pytest.approx(fahrenheit)


def test_moyenne_d_une_liste_vide():
    with pytest.raises(ValueError, match="vide"):
        moyenne([])
