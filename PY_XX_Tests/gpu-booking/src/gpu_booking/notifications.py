"""Envoi de notifications. En production on enverrait un courriel ou un message."""

import logging
from typing import Protocol

journal = logging.getLogger("gpu_booking.notifications")


class Notificateur(Protocol):
    def envoyer(self, destinataire: str, message: str) -> None: ...


class NotificateurJournal:
    """Implémentation minimale : écrit la notification dans le journal."""

    def envoyer(self, destinataire: str, message: str) -> None:
        journal.info("Notification pour %s : %s", destinataire, message)
