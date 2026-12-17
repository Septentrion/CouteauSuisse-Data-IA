"""Stockage des réservations : une version en mémoire et une version SQLite."""

import sqlite3
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Protocol

from gpu_booking.domain import Creneau, Reservation


class Depot(Protocol):
    def ajouter(self, reservation: Reservation) -> Reservation: ...
    def obtenir(self, reservation_id: int) -> Reservation | None: ...
    def supprimer(self, reservation_id: int) -> None: ...
    def lister_par_gpu(self, gpu_id: str) -> list[Reservation]: ...
    def lister_par_utilisateur(self, utilisateur: str) -> list[Reservation]: ...


class DepotMemoire:
    """Dépôt en mémoire : un « fake » rapide, idéal pour les tests unitaires."""

    def __init__(self) -> None:
        self._donnees: dict[int, Reservation] = {}
        self._prochain_id = 1

    def ajouter(self, reservation: Reservation) -> Reservation:
        enregistree = replace(reservation, id=self._prochain_id)
        self._donnees[self._prochain_id] = enregistree
        self._prochain_id += 1
        return enregistree

    def obtenir(self, reservation_id: int) -> Reservation | None:
        return self._donnees.get(reservation_id)

    def supprimer(self, reservation_id: int) -> None:
        self._donnees.pop(reservation_id, None)

    def lister_par_gpu(self, gpu_id: str) -> list[Reservation]:
        return [r for r in self._donnees.values() if r.gpu_id == gpu_id]

    def lister_par_utilisateur(self, utilisateur: str) -> list[Reservation]:
        return [r for r in self._donnees.values() if r.utilisateur == utilisateur]


class DepotSQLite:
    """Dépôt persistant, utilisé par l'application."""

    def __init__(self, chemin: str | Path) -> None:
        self._cnx = sqlite3.connect(chemin, check_same_thread=False)
        self._cnx.execute(
            """CREATE TABLE IF NOT EXISTS reservations (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   utilisateur TEXT NOT NULL,
                   gpu_id TEXT NOT NULL,
                   debut TEXT NOT NULL,
                   fin TEXT NOT NULL,
                   cout REAL NOT NULL)"""
        )
        self._cnx.commit()

    @staticmethod
    def _ligne_vers_reservation(ligne: tuple) -> Reservation:
        id_, utilisateur, gpu_id, debut, fin, cout = ligne
        creneau = Creneau(datetime.fromisoformat(debut), datetime.fromisoformat(fin))
        return Reservation(id_, utilisateur, gpu_id, creneau, cout)

    def ajouter(self, reservation: Reservation) -> Reservation:
        curseur = self._cnx.execute(
            "INSERT INTO reservations (utilisateur, gpu_id, debut, fin, cout) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                reservation.utilisateur,
                reservation.gpu_id,
                reservation.creneau.debut.isoformat(),
                reservation.creneau.fin.isoformat(),
                reservation.cout,
            ),
        )
        self._cnx.commit()
        return replace(reservation, id=curseur.lastrowid)

    def _select(self, condition: str, valeur) -> list[Reservation]:
        lignes = self._cnx.execute(
            "SELECT id, utilisateur, gpu_id, debut, fin, cout FROM reservations "
            f"WHERE {condition} = ? ORDER BY debut",
            (valeur,),
        ).fetchall()
        return [self._ligne_vers_reservation(ligne) for ligne in lignes]

    def obtenir(self, reservation_id: int) -> Reservation | None:
        resultats = self._select("id", reservation_id)
        return resultats[0] if resultats else None

    def supprimer(self, reservation_id: int) -> None:
        self._cnx.execute("DELETE FROM reservations WHERE id = ?", (reservation_id,))
        self._cnx.commit()

    def lister_par_gpu(self, gpu_id: str) -> list[Reservation]:
        return self._select("gpu_id", gpu_id)

    def lister_par_utilisateur(self, utilisateur: str) -> list[Reservation]:
        return self._select("utilisateur", utilisateur)
