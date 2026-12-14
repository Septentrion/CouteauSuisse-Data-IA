# Installation et configuration de Python

## Installation

### Installation de Python seul

Dans les systèmes de type UNIX, comme les distributions de Linux ou macOS, une version de Python est généralement pré-installée. Néanmoins, si vous souhaitez installer votre propre version, ou plusieurs versions parallèles, vous pouvez utiliser des gestionnaires de paquetages.

Sous Linux :
```bash
sudo apt install python
# Verifier la version
python --version
```

ous macOS :
```bash
brew install python
# Ou une version spécifique
brew install python@3.14
# Verifier la version
python --version
```

Sous Windows, normalement, vous n'aurez pas d'autre choix que detéklécharger l'installeur qui fera tout pour vous.

> **N.B.** Une fois l'installation terminée, vous devre peut-être créer des alias système pour accéder à la version de Python que vous venez d'installer.

L'installation de Python comprend également celle de `pip`, le gestionnaire de paquetages de Python.

### Environnements Python

Au-delà du langage lui-même, il existe des environnemments plus sophistiqués pour, en particulier :
- gérer les paquetages
- gérer les environnements virtuels

L'environnement historique de Python s'appelle **Anaconda**. Un nouvel outil, plus léger, appelé *uv*, est maintenant disponible.

Ces outils ne sont pas indispensables, mais permettent de gérer plus facilement l'écosystème Python de votre machine, d'autant plus complexe que le langage privilégie la création d'environnements d'exécution isolés, appelés **environnements virutels**.

#### Anaconda

**Anaconda** est une distribution d'outils de programmation Open Source, principalement utilisée en science des données, pour les langages Python et R. Il simplifie la gestion et le déploiement des packages en fournissant un ensemble complet de bibliothèques et de logiciels, permettant aux utilisateurs de travailler plus facilement sur des projets de science des données, d'apprentissage automatique et de calcul scientifique. Elle permet :
- la gestion des paquetages : Anaconda est livré avec son gestionnaire de paquetages appelé `conda`. Il permet aux utilisateurs d'installer, de mettre à jour et de gérer facilement les bibliothèques et les dépendances.
- la gestion des environnements virtuels : Anaconda permet la création d'environnements isolés, où des versions spécifiques de Python et des bibliothèques peuvent être installées. Cela permet d’éviter les conflits entre différents projets.
- l'utilisation d'une interface graphique, avec **Anaconda Navigator**
- l'exécution d'environnements de développement : Anaconda inclut des IDE de science des données populaires comme **Jupyter Notebook**, **Spyder** et d'autres, offrant un environnement rationalisé pour le codage et l'analyse.

Installer Anaconda demande juste de téléchager l'application sur le site officiel : https://www.anaconda.com/download

Vous pouvez ensuite l'utiliser en ligne de commande ou via Navigator.

> **N.B.** Il existe une version plus légère d'Anaconda, appelée **miniconda**

#### uv

**uv** est une bibliothèque moderne, écrite en **Rust**, qui est une alternative à Anaconda. C'està la fois un gestionnaire de paquetages et un gestionnaire de projets.
Elle intègre dans un seul outil la plupart des fonctionnalités fournies par des outils tels que pip, pip-tools, pipx, poetry, pyenv, twine, virtualenv, et plus encore. Par conséquent, uv est une solution tout-en-un.

Voici une liste rapide des fonctionnalités clés de l'uv pour la gestion de vos projets Python:
- **Installation de dépendance rapide** : Installe des dépendances très rapidement, ce qui est particulièrement utile pour les grands arbres de dépendance.
- **Gestion de l'environnement virtuel** : crée et gère automatiquement des environnements virtuels.
- **Gestion des versions Python** : Permet l'installation et la gestion de plusieurs versions Python.
- **Initialisation du projet** : crée des squelettes de projets Python complets, y compris le répertoire racine Git, le dépôt Git, l'environnement virtuel, pyproject.toml, README, et plus encore.
- **Gestion des dépendances** : installe, met à jour, supprime et verrouille les dépendances directes et transitives, ce qui permet une reproductibilité de l'environnement.
- **Générations de paquets et gestion de publication** : vous permet de construire et de publier des paquets dans les dépôts de paquets comme Python Package Index (PyPI).
- **Support d'outillage de développeur** : installe et vous permet d'exécuter des outils de développement, tels que pytest, Black, et Ruff.

En dehors de ces fonctionnalités, **uv** est un binaire autonome qui permet une installation fluide et des mises à niveau rapides. Vous n'avez pas besoin d'avoir Python installé sur votre système pour installer uv.

Pour installer `uv`, il existe diverses méthodes, qui détaillées dans la [documentation](https://docs.astral.sh/uv/getting-started/installation/).

## Gestionnaires de paquetages

### pip

Python est installé avec un outil appelé **pip**, dont le rôle est de gérer l'installation des paquetages.

Comme `apt`, `homebrew`, et les autres outils du même genre, il permet d'installer, de mettre à jour et de supprimer des pbliothèques tierces dans un environnement donné. Esemples :
```bash
# Installation
pip install numpy
# Liste des paquetages installés
pip list
# Suppression
pip uninstall numpy
```

### pipx

**pipx** est une variante de `pip`, conçue pour installer des applications putôt que des bibliothèques. Son intérêt est l'exécution automatique de tout le processus d'amorçage des applications, comme :
- l'exécution du script `setup.py`
- l'installation de dépendances listées dans le fichier `requirements.txt`

### poetry

**poetry** est un outil encore un peu plus général que pipx, à mi-chemin d'**uv**.
`poetry` peut être installé via pipx :
```
pipx install poetry
```


## Environnements virtuels

Il est possible de créer des « environnemments virtuels », c'est-à-dire des conteneurs isolés, dans lesquels il sera possible d'installer des versions spécifiques de Python ou de modules divers. Cela est possible dans n'importe quel dossier du système.

Python encourage vivement l'encapsulation des projets dans des environnements virtuels, ce qui leur permet d'être totalement autonomes. Néanmoins, vous pouvez être amenés à installer plusieurs fois la même bibliothèque, et donc encombrer le disque dur de votre machine. il y a donc souvent un arbitrage à faire entre des bibliothèques globales, qui sont utilisées dans beaucoup de projets, et des bibliothèques plus spécifiques (ou avec des versions précises), locales à un environnement.

La procédure est très simple :
```python
# Créer l'environnement
# Le nom (ici .venv) est arbitraire
python -m venv .venv
```

> Cela signifie : Exécute le module (`-m`) `venv` et crée un dossier `.venv`. Le nom de ce dossier est arbitraire, mais `venv` ou `.venv` (le caractère `.` , conventionnel, désignant le fait que c'est un dossier de configuration) est une convention pertinente.

Deuxième étape, il faut activer l'environnement virtuel, sans quoi l'on restera attaché à la version globale de Python et des paquetages.
```python
# Activation
. .venv/bin/activate
```

> **N.B.** Attention le premier point est une commande et l'espace entre les deux points n'est pas une erreur !
> Vous remarquerez que l'invite du shell change pour indiquer que vous êtes entrés dans le nouvel environnement virtuel.

Maintenant, vous pouvez installer les modules dont vous avez besoin :
```python
# Installation de Flask, par exemple
pip install flask
```

Si vous voulez quitter l'environnement virtuel, il suffit d'exécuter :
```python
deactivate
```

Si vous n'avez plus besoin du projet, il suffit d'effacer tout le dossier (ou, _a minima_, le dossier `.venv`).

## Ressources

- Python
    - [Installation de Python](https://docs.python.org/fr/3/using/)
- Environnements
    - [Doxumentation d'Anaconda](https://www.anaconda.com/docs/tools/anaconda-org/user-guide/main)
    - [Documentation d'uv](https://docs.astral.sh/uv/)
    - [Tutoriel sur uv](https://realpython.com/python-uv/)
- Gestionnaires de paquetage
    - [Documentation de poetry](https://python-poetry.org/docs/)
Bibliothèques tierces
    - [Python Package Index](https://pypi.org)
