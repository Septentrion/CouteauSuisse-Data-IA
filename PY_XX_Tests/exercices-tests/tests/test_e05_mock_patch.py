"""E5 - Mock et patch (4 min)

alerter_si_canicule(ville, client, destinataire) appelle envoyer_alerte(...)
au-delà de 35 °C. La vraie fonction lève une erreur (pas de serveur SMTP) :
il faut la remplacer.

1. Avec la fixture `mocker` (pytest-mock), patchez envoyer_alerte, puis vérifiez
   qu'elle est appelée une fois, avec les bons arguments, pour 38 °C.
2. Vérifiez qu'elle n'est PAS appelée pour 18 °C.

Piège : quelle cible donner à mocker.patch(...) ?
"meteo.notifications.envoyer_alerte" ou "meteo.alertes.envoyer_alerte" ? Essayez les deux.
"""

from unittest.mock import Mock

import pytest

from meteo.alertes import alerter_si_canicule


def test_une_canicule_declenche_une_alerte(mocker):
    pytest.skip("à compléter")


def test_pas_d_alerte_par_temps_doux(mocker):
    pytest.skip("à compléter")
