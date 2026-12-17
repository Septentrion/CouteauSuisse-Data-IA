"""E10 - Tester un modèle de ML (4 min)

Le modèle prédit la pluie à partir des colonnes [humidite, pression, station].
La fixture `jeu` (portée module : on n'entraîne qu'une fois) est fournie.

Écrivez :
1. un test de performance minimale : exactitude >= 0.80 sur le jeu de test ;
2. un test d'invariance : remplacer la station par une autre valeur change
   la probabilité de pluie de moins de 0.05 (la station ne doit pas compter) ;
3. un test directionnel : +10 points d'humidité ne fait jamais baisser
   la probabilité de pluie.
"""

import numpy as np
import pytest
from sklearn.model_selection import train_test_split

from meteo.modele import entrainer, generer_donnees

HUMIDITE, PRESSION, STATION = 0, 1, 2


@pytest.fixture(scope="module")
def jeu():
    X, y = generer_donnees(graine=0)
    X_app, X_test, y_app, y_test = train_test_split(X, y, test_size=0.25, random_state=0)
    return entrainer(X_app, y_app), X_test, y_test


def test_performance_minimale(jeu):
    pytest.skip("à compléter")


def test_invariance_a_la_station(jeu):
    pytest.skip("à compléter")


def test_plus_humide_donc_plus_de_pluie(jeu):
    pytest.skip("à compléter")
