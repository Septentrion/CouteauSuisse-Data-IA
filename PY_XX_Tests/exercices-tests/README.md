# Exercices : tests automatisés en Python

Fil rouge : un petit service météo (`src/meteo/`). Chaque exercice correspond à un fichier
`tests/test_eXX_*.py` : la consigne est dans la docstring du fichier, et les tests à écrire
sont marqués `pytest.skip("à compléter")`.

## Installation

```bash
uv sync                              # installe Python 3.12 si besoin et les dépendances
uv run playwright install chromium   # pour l'exercice E8
```

## Les exercices

| # | Thème | Module testé | Durée |
|---|---|---|---|
| E1 | `assert`, `parametrize`, `raises`, `approx` | `conversions.py` | 3 min |
| E2 *(bonus)* | fixtures, `tmp_path` | `mesures.py` | 3 min |
| E3 | bouchon (stub) avec `Mock` | `alertes.py` | 3 min |
| E4 *(bonus)* | simuler HTTP avec `respx` | `client.py` | 4 min |
| E5 | mock et `patch` (pytest-mock) | `alertes.py` | 4 min |
| E6 *(bonus)* | figer le temps avec `time-machine` | `horaires.py` | 3 min |
| E7 | `TestClient` et `dependency_overrides` | `api.py` | 5 min |
| E8 | de bout en bout avec Playwright | `api.py` (page web) | 4 min |
| E9 | propriétés avec Hypothesis | `conversions.py` | 4 min |
| E10 | tests d'un modèle de ML | `modele.py` | 4 min |

```bash
uv run pytest tests/test_e01_parametrize.py -v   # un exercice
uv run pytest                                     # tous les exercices
```
