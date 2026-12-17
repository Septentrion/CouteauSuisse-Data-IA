"""Calculs purs sur des températures."""


def celsius_vers_fahrenheit(celsius: float) -> float:
    return celsius * 9 / 5 + 32


def fahrenheit_vers_celsius(fahrenheit: float) -> float:
    return (fahrenheit - 32) * 5 / 9


def moyenne(valeurs: list[float]) -> float:
    if not valeurs:
        raise ValueError("impossible de calculer la moyenne d'une liste vide")
    return sum(valeurs) / len(valeurs)


def normaliser(valeurs: list[float]) -> list[float]:
    """Ramène les valeurs dans [0, 1] (normalisation min-max)."""
    mini, maxi = min(valeurs), max(valeurs)
    return [(v - mini) / (maxi - mini) for v in valeurs]
