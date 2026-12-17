"""Règles d'alerte, qui s'appuient sur un client météo."""

from meteo.notifications import envoyer_alerte

SEUIL_CANICULE = 35.0


def bulletin(ville: str, client) -> str:
    t = client.temperature(ville)
    if t >= SEUIL_CANICULE:
        return f"{ville} : {t} °C, canicule"
    if t <= 0:
        return f"{ville} : {t} °C, gel"
    return f"{ville} : {t} °C"


def alerter_si_canicule(ville: str, client, destinataire: str) -> bool:
    t = client.temperature(ville)
    if t >= SEUIL_CANICULE:
        envoyer_alerte(destinataire, f"Canicule à {ville} : {t} °C")
        return True
    return False
