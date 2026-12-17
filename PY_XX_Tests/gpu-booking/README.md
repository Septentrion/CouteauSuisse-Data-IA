# GPU Booking : TP tests automatisés et TDD

Application FastAPI de réservation de créneaux GPU, à développer en Test-Driven Development.
L'énoncé complet se trouve dans le carnet **`TP_GPU_Booking.ipynb`**.

## 1. Installer uv (une seule fois)

uv gère à la fois la version de Python, l'environnement virtuel et les dépendances.

- **macOS / Linux** : `curl -LsSf https://astral.sh/uv/install.sh | sh` (ou `brew install uv`)
- **Windows** (PowerShell) : `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"` (ou `winget install --id=astral-sh.uv -e`)

Fermez puis rouvrez le terminal, et vérifiez avec `uv --version`.

## 2. Préparer le projet

Depuis ce dossier :

```bash
uv sync                              # installe Python 3.12 si besoin, crée .venv, installe les dépendances de uv.lock
uv run playwright install chromium   # navigateur utilisé par les tests de bout en bout
uv run jupyter lab                   # puis ouvrir TP_GPU_Booking.ipynb
```

## 3. Commandes utiles

| Commande | Effet |
|---|---|
| `uv run pytest` | toute la suite de tests |
| `uv run pytest -m "not e2e"` | sans les tests de bout en bout (les plus lents) |
| `uv run pytest tests/unit -v` | un dossier, en mode verbeux |
| `uv run pytest -k quota` | les tests dont le nom contient « quota » |
| `uv run pytest --cov=gpu_booking --cov-report=term-missing` | couverture de code |
| `uv run pytest tests/e2e --headed --slowmo 500` | voir le navigateur pendant les tests E2E |
| `uv run uvicorn gpu_booking.api:app --reload` | lancer l'application sur http://127.0.0.1:8000 |

## 4. Organisation

```
src/gpu_booking/     code de l'application (domain, service et api sont à écrire)
tests/unit/          tests unitaires (domaine, service avec doublures)
tests/integration/   tests d'intégration (dépôt SQLite)
tests/functional/    tests fonctionnels de l'API (TestClient)
tests/e2e/           tests de bout en bout (Playwright)
```
