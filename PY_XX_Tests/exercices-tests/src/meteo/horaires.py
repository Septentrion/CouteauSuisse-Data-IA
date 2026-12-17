"""Tarification de l'API selon l'heure (UTC)."""

from datetime import UTC, datetime


def periode_tarifaire() -> str:
    heure = datetime.now(UTC).hour
    return "creuse" if heure >= 22 or heure < 6 else "pleine"
