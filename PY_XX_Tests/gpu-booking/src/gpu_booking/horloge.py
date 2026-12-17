"""L'horloge est une dépendance : on l'injecte pour pouvoir la remplacer en test."""

from datetime import datetime
from typing import Protocol


class Horloge(Protocol):
    def maintenant(self) -> datetime: ...


class HorlogeSysteme:
    def maintenant(self) -> datetime:
        return datetime.now().replace(microsecond=0)
