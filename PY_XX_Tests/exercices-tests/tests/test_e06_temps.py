"""E6 (bonus) - Figer le temps (3 min)

periode_tarifaire() dépend de l'heure courante (UTC). Avec time_machine.travel,
testez les bornes : 5 h 30 -> "creuse", 6 h 30 -> "pleine",
21 h 30 -> "pleine", 22 h 30 -> "creuse".

    with time_machine.travel(datetime(2027, 1, 12, 5, 30, tzinfo=UTC), tick=False):
        ...
"""

from datetime import UTC, datetime

import pytest
import time_machine

from meteo.horaires import periode_tarifaire


def test_periode_tarifaire():
    pytest.skip("à compléter")
