"""Envoi d'alertes. En production : un vrai courriel."""


def envoyer_alerte(destinataire: str, message: str) -> None:
    raise RuntimeError("serveur SMTP non configuré : on n'envoie pas de courriel depuis un test !")
