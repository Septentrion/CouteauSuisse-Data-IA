"""Démarre l'API météo (avec le client factice) pour les tests de bout en bout."""

import os
import socket
import subprocess
import sys
import time

import pytest


@pytest.fixture(scope="session")
def base_url():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    serveur = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "meteo.api:app", "--port", str(port)],
        env=os.environ | {"METEO_FAKE": "1"},
    )
    for _ in range(100):
        try:
            socket.create_connection(("127.0.0.1", port), timeout=0.1).close()
            break
        except OSError:
            time.sleep(0.1)
    yield f"http://127.0.0.1:{port}"
    serveur.terminate()
    serveur.wait()
