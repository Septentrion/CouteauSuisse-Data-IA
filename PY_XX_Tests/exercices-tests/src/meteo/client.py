"""Client du service web météo (une API HTTP externe)."""

import httpx

URL_API = "https://api.meteo.example/v1"


class VilleInconnue(Exception):
    pass


class ClientMeteo:
    def __init__(self, url: str = URL_API) -> None:
        self.url = url

    def temperature(self, ville: str) -> float:
        reponse = httpx.get(f"{self.url}/actuel", params={"ville": ville}, timeout=5)
        if reponse.status_code == 404:
            raise VilleInconnue(ville)
        reponse.raise_for_status()
        return reponse.json()["temperature"]


class ClientFactice:
    """Fake utilisé pour la démonstration et les tests de bout en bout."""

    DONNEES = {"paris": 12.5, "lyon": 9.0, "marseille": 36.0}

    def temperature(self, ville: str) -> float:
        try:
            return self.DONNEES[ville.lower()]
        except KeyError:
            raise VilleInconnue(ville) from None
