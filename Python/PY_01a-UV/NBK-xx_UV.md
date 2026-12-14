# Gestion de projet Python avec uv

> Document vérifié avec **uv 0.13.15** (décembre 2026) et la [documentation officielle](https://docs.astral.sh/uv/).
> `uv` évolue vite : en cas de doute, `uv help <commande>` fait foi.

## Introduction

L'écosystème du langage Python évolue et profite de nouveaux outils, dont beaucoup sont maintenant développés en **Rust**.
Parmi ceux-ci, on trouve par exemple :
- **Ruff**, un « *linter* » et formateur de code moderne (de la société Astral, comme `uv`)
- **ty**, un vérificateur de types statique (également d'Astral)
- **Polars**, une bibliothèque de *DataFrames* qui se pose en alternative à Pandas
- etc.

L'idée est de construire des outils plus rapides que ceux programmés en Python (même compilés).

Dans cette perspective, **uv** est un nouveau gestionnaire de paquetages et de projets, qui vient suppléer **pip** ou **Anaconda**.
D'après les mesures publiées par Astral, `uv` est 10 à 100 fois plus rapide que `pip` (sans cache comme avec cache).

`uv` vise à unifier tous les outils dont on se sert habituellement pour gérer des projets écrits en Python : pip, pip-tools, pipx, poetry, pyenv, twine, virtualenv, et plus encore.

Voici une liste rapide des fonctionnalités clés fournies par `uv` :
- **Installation rapide des dépendances** : particulièrement utile pour les grands arbres de dépendances, grâce à un cache global partagé entre projets.
- **Gestion de l'environnement virtuel** : crée et gère automatiquement des environnements virtuels.
- **Gestion des versions de Python** : installation et gestion de plusieurs versions de Python (à la manière de `pyenv`).
- **Initialisation du projet** : échafaudage d'un projet Python complet, y compris le dépôt `git`, le fichier de configuration `pyproject.toml`, le fichier README, et plus encore.
- **Gestion des dépendances** : installe, met à jour, supprime et verrouille les dépendances directes et transitives, ce qui permet la reproductibilité de l'environnement.
- **Scripts autonomes** : exécution de scripts qui déclarent eux-mêmes leurs dépendances (PEP 723).
- **Construction et publication de paquets** : permet de construire et de publier des paquets dans des dépôts comme le *Python Package Index* (PyPI).
- **Outils de développement** : installe et exécute des outils tels que `pytest`, `Black` ou `Ruff` (à la manière de `pipx`) ; formate, vérifie les types et audite le projet.

`uv` est un binaire autonome qui permet une installation fluide et des mises à niveau rapides. Vous n'avez même pas besoin d'avoir déjà installé Python sur votre système pour faire fonctionner `uv` : il sait télécharger lui-même la version de Python dont le projet a besoin.

## Installation

Il existe beaucoup de manières d'installer `uv`.

> [Installer `uv`](https://docs.astral.sh/uv/getting-started/installation/)

Typiquement, voici ce que vous ferez :

1. avec l'installeur autonome (macOS, Linux)
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
# ou encore
wget -qO- https://astral.sh/uv/install.sh | sh
```
   Sous Windows (PowerShell) :
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```
2. avec `pipx` (ou `pip install uv`)
```bash
pipx install uv
```
3. avec Homebrew (macOS)
```bash
brew install uv
```
4. avec WinGet ou Scoop (Windows)
```powershell
winget install --id=astral-sh.uv -e
scoop install main/uv
```
5. avec `cargo`, si vous avez installé Rust sur votre machine (compilation depuis les sources)
```bash
cargo install --locked uv
```

Si vous installez `uv` directement avec l'installeur autonome, vous bénéficierez d'une sous-commande de mise à jour :
```bash
uv self update
```
Avec les autres méthodes, on passe par le gestionnaire utilisé (`brew upgrade uv`, `pipx upgrade uv`, etc.).

La commande `uv` (ou `uv help`) fournit une documentation sommaire de l'utilisation du gestionnaire de paquetages, que nous allons explorer ci-après. `uv help <commande>` donne l'aide détaillée d'une commande.

Pour activer l'autocomplétion dans le terminal (ici pour `zsh`) :
```bash
echo 'eval "$(uv generate-shell-completion zsh)"' >> ~/.zshrc
```

## Gestion des versions de Python

`uv` peut installer et gérer lui-même plusieurs versions de Python, ce qui remplace avantageusement `pyenv`.

```bash
uv python list              # versions disponibles et installées
uv python install 3.12      # installe Python 3.12
uv python install 3.12 --default   # installe aussi les commandes `python` et `python3`
uv python upgrade 3.12      # passe à la dernière version corrective (3.12.x)
uv python uninstall 3.12
uv python find 3.12         # chemin de l'interpréteur utilisé
```

Pour fixer la version de Python d'un projet, on écrit le fichier `.python-version` :
```bash
uv python pin 3.12            # dans le projet courant
uv python pin --global 3.12   # par défaut pour l'utilisateur
```

Notez que la plupart des commandes acceptent l'option `--python` (ou `-p`) : `uv run --python 3.13 main.py`.
Si la version demandée n'est pas présente, `uv` la télécharge automatiquement.

## Création d'un projet Python

Un nouveau projet Python se déclare simplement comme :
```bash
uv init cgol
```

On peut préciser la version de Python dès la création :
```bash
uv init cgol --python 3.12
```

Depuis la version 0.12 de `uv`, cette commande crée par défaut un projet **empaqueté** (avec un système de construction), selon la structure dite *src layout* :
```
cgol/
├── .git/
├── .gitignore
├── .python-version
├── README.md
├── pyproject.toml
└── src/
    └── cgol/
        └── __init__.py
```

- un dépôt `git` est initialisé (option `--vcs none` pour s'en passer)
- le fichier `.python-version` contient la version de Python utilisée par le projet
- le code source se trouve dans le paquetage `src/cgol/` ; la fonction `main()` de `__init__.py` est l'embryon du point d'entrée de l'application, déclaré dans la section `[project.scripts]` du `pyproject.toml`
- le fichier `pyproject.toml` au format **TOML** (standard PEP 621) décrit le projet : nom, version, version de Python requise, dépendances, système de construction (`uv_build`), etc. Il remplace à la fois le traditionnel `requirements.txt` et le `setup.py`.

Pour lancer l'application, on passe maintenant par `uv` et le nom de la commande déclarée :
```bash
uv run cgol
```

Si l'on préfère un simple projet « à plat », non destiné à être distribué, on utilise l'option `--no-package` :
```bash
uv init cgol --no-package
```
```
cgol/
├── .git/
├── .gitignore
├── .python-version
├── README.md
├── main.py
└── pyproject.toml
```
On lance alors directement le fichier :
```bash
uv run main.py
```

Autres variantes utiles :
- `uv init --lib` : une bibliothèque destinée à être publiée (avec un fichier `py.typed`)
- `uv init --bare` : uniquement le fichier `pyproject.toml`
- `uv init --build-backend hatch` (ou `setuptools`, `maturin`, `scikit`…) : choix d'un autre système de construction ; `maturin` est utile pour des extensions en Rust, `scikit` (scikit-build-core) pour des extensions en C/C++

Vous pourrez remarquer en passant qu'`uv` s'occupe silencieusement de l'environnement virtuel.
Lorsque vous exécutez l'application avec `uv run`, `uv` vérifie l'existence d'un dossier `.venv`.
Si celui-ci n'existe pas, `uv` le crée ; dans tous les cas, il met à jour le fichier de verrouillage `uv.lock` et synchronise l'environnement avant d'exécuter la commande.
Il n'est donc pas nécessaire d'activer l'environnement virtuel (`source .venv/bin/activate`), même si cela reste possible.

## La gestion des dépendances

### Installer une bibliothèque tierce

Installer une bibliothèque est très simple :
```bash
uv add httpx
uv add "httpx>=0.28,<1"     # avec une contrainte de version
uv add -r requirements.txt  # reprise d'un ancien projet
```
En faisant cela, `uv` met à jour la liste des dépendances (section `dependencies`) dans le fichier `pyproject.toml`, ainsi que le fichier `uv.lock`, puis installe la bibliothèque dans `.venv`.

On peut par ailleurs installer des bibliothèques pour la phase de développement, comme `pytest`, typiquement.
```bash
uv add --dev pytest
```
Ces dépendances sont rangées dans le **groupe de dépendances** `dev` (section `[dependency-groups]`, standard PEP 735). Elles ne font pas partie du paquet publié.
On peut créer d'autres groupes :
```bash
uv add --group lint ruff
uv add --group docs sphinx
```

On peut aussi déclarer des **dépendances optionnelles** (*extras*), que les utilisateurs du paquet installeront à la demande (`pip install cgol[viz]`) :
```bash
uv add --optional viz matplotlib
```

Ce qui donne, dans le `pyproject.toml` :
```toml
[project]
dependencies = [
    "httpx>=0.29.0",
]

[project.optional-dependencies]
viz = [
    "matplotlib>=3.11.2",
]

[dependency-groups]
dev = [
    "pytest>=9.2.0",
]
lint = [
    "ruff>=0.17.7",
]
```

Comme vous le verrez, `uv` est tout à fait compatible avec pip, en termes de dénomination des paquetages : il utilise par défaut le même index (PyPI). Il installe également les dépendances _transitives_, c'est-à-dire les paquetages dont vos dépendances directes ont besoin.

Pour visualiser l'arbre des dépendances :
```bash
uv tree
uv tree --outdated   # signale les versions plus récentes disponibles
```

Comme beaucoup d'autres gestionnaires de projet, `uv` gère un fichier nommé `uv.lock` qui trace les versions exactes de toutes les dépendances résolues. Ce fichier est également au format **TOML**.
Il est *universel* (valable pour tous les systèmes d'exploitation et toutes les versions de Python compatibles), il est géré par `uv` et ne doit pas être modifié à la main, mais il doit être **versionné dans git**.

### Mettre à jour et supprimer une bibliothèque

Les contraintes du `pyproject.toml` restent inchangées ; c'est le fichier `uv.lock` que l'on met à jour.

Pour mettre à jour une bibliothèque (dans les limites des contraintes déclarées) :
```bash
uv lock --upgrade-package httpx
```

Pour mettre à jour toutes les bibliothèques :
```bash
uv lock --upgrade
```

Pour changer la contrainte elle-même, on réutilise `uv add` :
```bash
uv add "httpx>=0.29"
```

Pour supprimer une bibliothèque :
```bash
uv remove httpx
uv remove --dev pytest
```

### Verrouillage et synchronisation

Vous pouvez verrouiller votre projet, de manière à créer un environnement reproductible, quel que soit le contexte.
Par exemple :
```bash
# Verrouillage du projet : résolution des dépendances et écriture de uv.lock
uv lock
```
Et inversement :
```bash
# Restauration de l'environnement .venv dans l'état capturé par uv.lock
uv sync
```

`uv run`, `uv add` et `uv remove` font ces deux opérations automatiquement : on n'a besoin de `uv lock` et `uv sync` explicitement que dans des cas particuliers, par exemple après un `git clone`, ou en intégration continue.

Quelques options utiles :
```bash
uv sync --locked        # échoue si uv.lock n'est pas à jour (idéal en CI)
uv sync --frozen        # utilise uv.lock tel quel, sans le vérifier
uv sync --no-dev        # sans les dépendances de développement (production)
uv sync --all-groups    # avec tous les groupes de dépendances
uv sync --extra viz     # avec les dépendances optionnelles « viz »
uv lock --check         # vérifie seulement que uv.lock est à jour
```

Par défaut, `uv sync` supprime de `.venv` les paquets qui ne figurent pas dans le verrou ; l'option `--inexact` les conserve.

### Exporter le verrou

Pour les outils qui ne connaissent pas `uv`, on peut exporter le verrou :
```bash
uv export --format requirements.txt > requirements.txt
uv export --format pylock.toml         # format standard PEP 751
```

### Index de paquets alternatifs : l'exemple de PyTorch

En Data/IA, on a souvent besoin de PyTorch compilé pour CUDA, qui est distribué sur un index propre. On le déclare dans le `pyproject.toml` :
```toml
[[tool.uv.index]]
name = "pytorch-cu128"
url = "https://download.pytorch.org/whl/cu128"
explicit = true

[tool.uv.sources]
torch = [
  { index = "pytorch-cu128", marker = "sys_platform == 'linux' or sys_platform == 'win32'" },
]
torchvision = [
  { index = "pytorch-cu128", marker = "sys_platform == 'linux' or sys_platform == 'win32'" },
]
```
- `explicit = true` réserve cet index aux paquets qui le désignent explicitement ; tout le reste vient de PyPI.
- le marqueur `marker` évite d'utiliser cet index sur macOS, pour lequel il n'existe pas de version CUDA.

Puis :
```bash
uv add torch torchvision
```

La section `[tool.uv.sources]` sert aussi à installer une dépendance depuis un dépôt git ou un dossier local :
```bash
uv add git+https://github.com/encode/httpx
uv add --editable ../ma-bibliotheque
```

## Exécuter des commandes et des scripts

### `uv run`

`uv run` exécute n'importe quelle commande dans l'environnement du projet :
```bash
uv run python            # interpréteur du projet
uv run pytest            # tests
uv run -- python -m cgol --verbose
```

On peut ajouter ponctuellement une dépendance, sans la déclarer dans le projet :
```bash
uv run --with rich python -c "import rich; rich.print('[bold]Bonjour[/bold]')"
```

### Scripts autonomes (PEP 723)

Un script isolé peut déclarer ses propres dépendances dans un commentaire spécial, en tête de fichier :
```bash
uv init --script analyse.py --python 3.12
uv add --script analyse.py httpx polars
```
```python
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "httpx>=0.29.0",
#     "polars>=1.30",
# ]
# ///

import httpx
import polars as pl
...
```
```bash
uv run analyse.py
```
`uv` crée alors un environnement temporaire (mis en cache) avec les bonnes dépendances. C'est idéal pour partager un script avec des collègues.
On peut même verrouiller les dépendances d'un script : `uv lock --script analyse.py`.

## Outils en ligne de commande : `uv tool` et `uvx`

`uv` remplace aussi `pipx`, pour installer des outils en ligne de commande, chacun dans son propre environnement isolé.

Exécution ponctuelle, sans installation durable :
```bash
uvx ruff check .            # uvx est un alias de « uv tool run »
uvx --from httpie http GET https://pypi.org
uvx ruff@latest --version
```

Installation durable :
```bash
uv tool install ruff
uv tool list
uv tool upgrade --all
uv tool uninstall ruff
```

## Jupyter

Pour lancer JupyterLab avec accès aux dépendances du projet, sans l'ajouter au projet :
```bash
uv run --with jupyter jupyter lab
```

Pour disposer d'un noyau dédié au projet (par exemple dans VS Code) :
```bash
uv add --dev ipykernel
uv run ipython kernel install --user --env VIRTUAL_ENV $(pwd)/.venv --name=cgol
```

## Qualité de code

Les versions récentes de `uv` intègrent directement les autres outils d'Astral :
```bash
uv format            # formate le code avec Ruff (expérimental)
uv format --check    # vérifie sans modifier
uv check             # vérification de types avec ty (expérimental)
uv audit             # recherche les vulnérabilités connues dans les dépendances
```
Ces commandes sont récentes : `uv format` et `uv check` affichent encore un avertissement « *experimental* » et peuvent évoluer.

## L'interface compatible pip

Pour les habitudes anciennes, ou pour un environnement géré sans `pyproject.toml`, `uv` propose une interface qui imite `pip`, `pip-tools` et `virtualenv` :
```bash
uv venv --python 3.12                   # crée .venv
uv pip install pandas                   # installe dans .venv
uv pip install -r requirements.txt
uv pip list
uv pip freeze
uv pip compile requirements.in -o requirements.txt
uv pip sync requirements.txt
```
Ces commandes ne modifient ni `pyproject.toml` ni `uv.lock` : pour un projet, on leur préférera `uv add`, `uv lock` et `uv sync`.

## Publication de paquetages

`uv` permet aussi de construire et de publier des paquetages, notamment sur PyPI.

Gestion du numéro de version :
```bash
uv version                  # affiche la version
uv version --bump minor     # 1.2.3 -> 1.3.0
uv version --bump patch --bump beta   # 1.3.0 -> 1.3.1b1
```

Construction des archives (*sdist* et *wheel*) dans le dossier `dist/` :
```bash
uv build --no-sources
```
L'option `--no-sources` vérifie que le paquet se construit sans les sources particulières de `[tool.uv.sources]`, comme le feront ses utilisateurs.

Publication sur PyPI, avec un jeton d'API (ou la variable d'environnement `UV_PUBLISH_TOKEN`) :
```bash
uv publish --token pypi-xxxxxxxx
```

Pour publier d'abord sur TestPyPI, on déclare l'index dans le `pyproject.toml` :
```toml
[[tool.uv.index]]
name = "testpypi"
url = "https://test.pypi.org/simple/"
publish-url = "https://test.pypi.org/legacy/"
explicit = true
```
```bash
uv publish --index testpypi --token pypi-xxxxxxxx
```

Depuis GitHub Actions, la *publication de confiance* (*trusted publishing*) évite de manipuler un jeton.

Pour vérifier que le paquet publié s'installe et s'importe correctement :
```bash
uv run --with cgol --no-project -- python -c "import cgol"
```

## Espaces de travail (*workspaces*)

Pour un dépôt contenant plusieurs paquets liés (par exemple une bibliothèque et une API qui l'utilise), `uv` gère des espaces de travail à la manière de Cargo : un seul `uv.lock` pour l'ensemble.
```toml
# pyproject.toml à la racine
[tool.uv.workspace]
members = ["packages/*"]
```
```bash
uv init packages/api        # ajoute automatiquement le membre
uv workspace list           # liste les membres
uv run --package api pytest
```

## Le cache

`uv` partage un cache global entre tous les projets, ce qui explique en partie sa rapidité et économise de l'espace disque.
```bash
uv cache dir      # emplacement du cache
uv cache size     # taille du cache
uv cache prune    # supprime les entrées inutilisées
uv cache clean    # vide entièrement le cache
```

## Aide-mémoire

| Besoin | Commande |
|---|---|
| Créer un projet | `uv init nom --python 3.12` |
| Installer Python | `uv python install 3.12` |
| Ajouter une dépendance | `uv add paquet` |
| Dépendance de développement | `uv add --dev paquet` |
| Supprimer une dépendance | `uv remove paquet` |
| Mettre à jour une dépendance | `uv lock --upgrade-package paquet` |
| Exécuter | `uv run commande` |
| Recréer l'environnement | `uv sync` |
| Voir l'arbre des dépendances | `uv tree` |
| Script autonome | `uv add --script s.py paquet` puis `uv run s.py` |
| Outil ponctuel | `uvx outil` |
| Exporter vers pip | `uv export --format requirements.txt` |
| Publier | `uv build` puis `uv publish` |
| Mettre à jour uv | `uv self update` |
