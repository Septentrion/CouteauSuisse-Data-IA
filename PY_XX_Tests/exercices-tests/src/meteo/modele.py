"""Un petit modèle qui prédit la pluie du lendemain."""

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import StandardScaler

COLONNES = ["humidite", "pression", "station"]  # station : identifiant, sans lien avec la pluie


def generer_donnees(n: int = 2000, graine: int = 0) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(graine)
    humidite = rng.uniform(20, 100, n)
    pression = rng.normal(1013, 10, n)
    station = rng.integers(1, 21, n)
    logit = 0.12 * (humidite - 70) - 0.15 * (pression - 1013)
    pluie = rng.random(n) < 1 / (1 + np.exp(-logit))
    return np.column_stack([humidite, pression, station]), pluie.astype(int)


def entrainer(X: np.ndarray, y: np.ndarray) -> Pipeline:
    return make_pipeline(StandardScaler(), LogisticRegression()).fit(X, y)
