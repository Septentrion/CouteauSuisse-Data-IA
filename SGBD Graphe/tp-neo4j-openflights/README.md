# TP : bases de données graphe avec Neo4j, Cypher et Python

Jeu de données : OpenFlights (aéroports, compagnies, routes aériennes). Durée indicative : 4 heures.

## Prérequis

- [Docker](https://docs.docker.com/get-docker/) (Docker Desktop sous Windows et macOS)
- [uv](https://docs.astral.sh/uv/), qui installe lui-même la bonne version de Python
- Environ 4 Go de mémoire libre et une connexion Internet

## Démarrer

```bash
# Installer uv (une seule fois)
curl -LsSf https://astral.sh/uv/install.sh | sh                                      # macOS, Linux
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"   # Windows

# Dans ce dossier
uv sync                 # crée .venv et installe les dépendances (et uv.lock au premier lancement)
docker compose up -d    # démarre Neo4j (http://localhost:7474, neo4j / graphes2026)
uv run jupyter lab      # ouvre JupyterLab ; ouvrir TP_Neo4j_OpenFlights.ipynb
```

## Partie 9 (IA générative)

Les bibliothèques de la partie 9 (PyTorch, sentence-transformers, openai, neo4j-graphrag) pèsent environ 1 Go. Elles sont dans un groupe à part :

```bash
uv sync --group ia
uv run --group ia jupyter lab
```

Sous Linux, PyTorch est pris sur l'index « CPU seulement » de PyTorch, pour éviter plusieurs Go de bibliothèques CUDA.

## Commandes utiles

| Besoin | Commande |
|---|---|
| Ajouter une bibliothèque | `uv add nom_du_paquet` |
| Mettre à jour les dépendances | `uv lock --upgrade` puis `uv sync` |
| Repartir d'un environnement propre | supprimer `.venv`, puis `uv sync` |
| Arrêter Neo4j / le relancer | `docker compose stop` / `docker compose start` |
| Tout supprimer, base comprise | `docker compose down`, puis effacer `./neo4j` |

## Contenu

| Fichier | Rôle |
|---|---|
| `pyproject.toml` | version de Python et dépendances du projet |
| `.python-version` | version de Python utilisée par uv (3.12) |
| `docker-compose.yml` | conteneur Neo4j avec APOC et GDS |
| `TP_Neo4j_OpenFlights.ipynb` | le carnet du TP |
