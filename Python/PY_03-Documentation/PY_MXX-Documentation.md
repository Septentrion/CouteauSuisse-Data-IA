# Documenter un projet Python

> **Public** : M2 Data/IA · **Version de Python** : 3.12 · **Durée** : environ 1 h
>
> **Objectifs** : à l'issue de cette séance, vous saurez
> 1. distinguer commentaire et documentation, et écrire l'un comme l'autre à bon escient ;
> 2. rédiger des *docstrings* conformes à la PEP 257, dans un format reconnu (NumPy ou Google) ;
> 3. rendre vos exemples exécutables et vérifiables avec `doctest` ;
> 4. organiser la documentation d'un projet (README, dossier `docs/`) ;
> 5. produire un site de documentation avec Sphinx.

---

## 1. Pourquoi documenter ?

> « Le code est plus souvent lu qu'écrit. » — Guido van Rossum

Vous écrivez du code pour deux publics :

- les **utilisateurs**, qui veulent savoir *quoi* appeler et *comment* l'appeler, sans lire l'implémentation ;
- les **développeurs** (dont vous-même dans six mois), qui doivent comprendre *pourquoi* le code est écrit ainsi pour le maintenir.

Une bibliothèque excellente mais mal documentée ne sera pas utilisée :

> « Peu importe la qualité de votre logiciel : si la documentation n'est pas assez bonne, les gens ne l'utiliseront pas. » — Daniele Procida

En Data/IA, l'enjeu est encore plus fort : un *pipeline* de préparation de données ou un modèle n'est **reproductible** que si ses hypothèses (unités, valeurs manquantes, normalisation, graine aléatoire…) sont écrites quelque part.

### Commentaire ou documentation ?

| | Commentaire (`#`) | Documentation (*docstring*, README, site) |
|---|---|---|
| Public visé | développeurs, mainteneurs | utilisateurs (et développeurs) |
| Répond à | *pourquoi* ce code est écrit ainsi | *quoi* et *comment* l'utiliser |
| Accessible à l'exécution | non (ignoré par l'interpréteur) | oui (`__doc__`, `help()`) |
| Exploité par des outils | non | oui (IDE, Sphinx, `doctest`, `pydoc`) |

> « Le code vous dit comment ; les commentaires vous disent pourquoi. » — Jeff Atwood

---

## 2. Bien commenter son code

Un commentaire commence par `#`. La PEP 8 recommande des commentaires d'au plus **72 caractères** par ligne, sur plusieurs lignes si nécessaire.

```python
def moyenne_glissante(valeurs: list[float], fenetre: int) -> list[float]:
    # On utilise une somme cumulée plutôt qu'une boucle imbriquée :
    # la complexité passe de O(n*k) à O(n).
    cumul = [0.0]
    for v in valeurs:
        cumul.append(cumul[-1] + v)
    return [(cumul[i + fenetre] - cumul[i]) / fenetre
            for i in range(len(valeurs) - fenetre + 1)]
```

Usages légitimes d'un commentaire :

1. **Planifier** : esquisser un algorithme avant de l'écrire (puis supprimer ces commentaires).
2. **Expliquer une intention** ou un choix non évident (« pourquoi pas la solution évidente ? »).
3. **Décrire un algorithme** complexe ou citer sa source (article, référence).
4. **Marquer** un point à reprendre : `# TODO:`, `# FIXME:`, `# BUG:`, `# HACK:` (les IDE savent les lister).

Les quatre règles de Jeff Atwood :

- placer le commentaire **au plus près** du code qu'il décrit ;
- **pas de mise en forme complexe** (tableaux ou dessins ASCII) : difficile à maintenir ;
- **pas de redondance** : ne paraphrasez pas le code ;
- **écrire du code qui se commente lui-même** : de bons noms valent mieux qu'un commentaire.

```python
# À ÉVITER : le commentaire paraphrase le code
x = x + 1  # on ajoute 1 à x

# PRÉFÉRER : un nom explicite rend le commentaire inutile
nb_essais += 1
```

> ⚠️ Un commentaire faux est pire qu'une absence de commentaire. Quand vous modifiez le code, modifiez le commentaire.

### Les annotations de type, une documentation vérifiable

Les annotations de type (PEP 484 et suivantes) documentent l'interface **sans commentaire**, et des outils comme `mypy` ou `pyright` les vérifient. En Python 3.12, la syntaxe moderne est la suivante :

```python
from collections.abc import Sequence

type Vecteur = list[float]          # alias de type (nouveauté 3.12, PEP 695)

def normaliser(x: Sequence[float], eps: float = 1e-12) -> Vecteur:
    ...

def charger(chemin: str, sep: str | None = None) -> dict[str, list[str]]:
    ...
```

Le typage est un sujet à part entière ; retenez ici qu'une annotation **dispense de répéter le type** dans la *docstring* lorsque l'outil de documentation sait le lire (voir `sphinx-autodoc-typehints`, § 6).

---

## 3. Les *docstrings*

### 3.1 Ce qu'est une *docstring*

Une *docstring* est une **chaîne littérale placée en première instruction** d'un module, d'une classe, d'une fonction ou d'une méthode. Python la stocke dans l'attribut `__doc__` de l'objet, et la fonction `help()` l'affiche.

```python
def dire_bonjour(nom: str) -> str:
    """
    Renvoie une formule de salutation pour `nom`.
    """
    return f"Bonjour {nom} !"

>>> dire_bonjour.__doc__
'Renvoie une formule de salutation pour `nom`.'
>>> help(dire_bonjour)
Help on function dire_bonjour in module __main__:

dire_bonjour(nom: str) -> str
    Renvoie une formule de salutation pour `nom`.
```

Tout objet Python possède un `__doc__` (éventuellement `None`). On peut l'affecter à la main sur ses propres fonctions, mais pas sur les types natifs :

```python
>>> dire_bonjour.__doc__ = "Autre texte"      # possible
>>> str.__doc__ = "Autre texte"
TypeError: cannot set '__doc__' attribute of immutable type 'str'
```

Pour lire une *docstring* proprement (indentation retirée, héritage pris en compte), utilisez le module `inspect` :

```python
import inspect
print(inspect.getdoc(dire_bonjour))
print(inspect.signature(dire_bonjour))   # (nom: str) -> str
```

> 💡 Dans Jupyter ou IPython, `objet?` affiche la *docstring* et `objet??` le code source.

### 3.2 Les conventions de la PEP 257

- Toujours des **triples guillemets doubles** `"""…"""`, même sur une ligne.
- **Docstring d'une ligne** : une phrase qui résume, à l'impératif ou à l'indicatif, terminée par un point, sur la même ligne que les guillemets.
- **Docstring multiligne** :
  1. une ligne de résumé ;
  2. une **ligne vide** ;
  3. la description détaillée (paramètres, valeur de retour, exceptions, exemples…) ;
  4. les guillemets fermants seuls sur leur ligne.
- Ne pas répéter la signature (`"""f(a, b) -> int"""`) : `help()` l'affiche déjà.

```python
def taux_manquants(colonne: list[float | None]) -> float:
    """Calcule la proportion de valeurs manquantes d'une colonne.

    Une valeur est considérée comme manquante si elle vaut ``None``.
    Une colonne vide lève une exception plutôt que de renvoyer 0,
    car le taux n'est alors pas défini.
    """
```

### 3.3 Que documenter, et où ?

| Objet | Emplacement | Contenu attendu |
|---|---|---|
| **Paquet** | en tête de `__init__.py` | rôle du paquet, sous-modules et sous-paquets exportés |
| **Module** | en tête du fichier, **avant les `import`** | objectif du module, liste des classes, fonctions et exceptions exportées |
| **Script** | en tête du fichier | mode d'emploi en ligne de commande (peut servir de message d'aide), dépendances tierces |
| **Classe** | juste sous `class …:` | rôle, comportement, attributs publics, contrat pour les sous-classes |
| **Méthode / fonction** | juste sous `def …:` | rôle, paramètres (et valeurs par défaut), valeur de retour, effets de bord, exceptions levées, restrictions d'appel |

Exemple de script dont la *docstring* sert d'aide pour `argparse` :

```python
"""Affiche les en-têtes de colonnes d'un fichier CSV ou Excel.

Usage : python colonnes.py FICHIER

Dépendance tierce : pandas (et openpyxl pour les fichiers .xlsx).
"""

import argparse

import pandas as pd


def colonnes(chemin: str) -> list[str]:
    """Renvoie la liste des en-têtes de colonnes du fichier `chemin`."""
    lecteur = pd.read_csv if chemin.endswith(".csv") else pd.read_excel
    return list(lecteur(chemin, nrows=0).columns)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fichier", help="chemin du fichier à analyser")
    args = parser.parse_args()
    print("\n".join(colonnes(args.fichier)))


if __name__ == "__main__":
    main()
```

### 3.4 Les formats de *docstrings*

Pour que les outils (et vos lecteurs) retrouvent facilement les paramètres et la valeur de retour, on adopte un **format structuré**. Les trois plus répandus sont tous reconnus par Sphinx :

| Format | Caractéristiques | Usage typique |
|---|---|---|
| **reStructuredText** (*Sphinx*) | balises `:param:`, `:type:`, `:returns:`, `:raises:` ; le plus riche, mais le moins lisible en texte brut | projets historiques, documentation de Python |
| **Google** | sections `Args:`, `Returns:`, `Raises:` ; compact et lisible | projets applicatifs, Google |
| **NumPy** | sections soulignées `Parameters`, `Returns`… ; plus aéré, adapté aux longues descriptions | écosystème scientifique : NumPy, SciPy, pandas, scikit-learn |

Epytext (`@param`, `@type`) existe encore dans d'anciens projets mais n'est plus maintenu : à éviter.

> **Règle d'or** : choisissez **un** format et tenez-vous-y dans tout le projet. En Data/IA, le format NumPy est le plus courant.

#### Format NumPy

```python
def normaliser(x: list[float], methode: str = "minmax") -> list[float]:
    """Normalise une liste de valeurs numériques.

    Parameters
    ----------
    x : list of float
        Valeurs à normaliser. Doit contenir au moins deux valeurs
        distinctes.
    methode : {"minmax", "zscore"}, optional
        Méthode de normalisation (par défaut ``"minmax"``).

    Returns
    -------
    list of float
        Valeurs normalisées, dans le même ordre que `x`.

    Raises
    ------
    ValueError
        Si `methode` est inconnue ou si toutes les valeurs sont égales.

    See Also
    --------
    statistics.fmean : moyenne arithmétique.

    Examples
    --------
    >>> normaliser([0, 5, 10])
    [0.0, 0.5, 1.0]
    """
```

#### Format Google

```python
def normaliser(x: list[float], methode: str = "minmax") -> list[float]:
    """Normalise une liste de valeurs numériques.

    Args:
        x: Valeurs à normaliser. Doit contenir au moins deux valeurs
            distinctes.
        methode: Méthode de normalisation, ``"minmax"`` (par défaut)
            ou ``"zscore"``.

    Returns:
        Valeurs normalisées, dans le même ordre que `x`.

    Raises:
        ValueError: Si `methode` est inconnue ou si toutes les valeurs
            sont égales.

    Examples:
        >>> normaliser([0, 5, 10])
        [0.0, 0.5, 1.0]

        >>> normaliser([0, 5, 10, 20], "minmax")
        [0.0, 0.25, 0.5, 1]
    """
```

> Lorsque la signature porte des annotations, on peut omettre les types dans la *docstring* (`x: Valeurs…` plutôt que `x (list[float]): Valeurs…`) : `sphinx-autodoc-typehints` les ajoutera à la documentation générée. Évitez de les écrire aux deux endroits : ils finiraient par diverger.

#### Format reStructuredText

```python
def normaliser(x: list[float], methode: str = "minmax") -> list[float]:
    """Normalise une liste de valeurs numériques.

    :param x: Valeurs à normaliser.
    :param methode: ``"minmax"`` (par défaut) ou ``"zscore"``.
    :returns: Valeurs normalisées, dans le même ordre que `x`.
    :raises ValueError: Si `methode` est inconnue.
    """
```

#### Documenter une classe (format NumPy)

La *docstring* de classe décrit l'objet et ses attributs publics ; les paramètres du constructeur peuvent y figurer (convention NumPy) ou dans `__init__` (configurable dans Sphinx). Chaque méthode publique a sa propre *docstring*.

```python
class Capteur:
    """Capteur de mesures horodatées.

    Parameters
    ----------
    nom : str
        Identifiant du capteur.
    unite : str, optional
        Unité des mesures (par défaut ``"°C"``).

    Attributes
    ----------
    mesures : list of float
        Mesures enregistrées, dans l'ordre d'arrivée.
    """

    def __init__(self, nom: str, unite: str = "°C") -> None:
        self.nom = nom
        self.unite = unite
        self.mesures: list[float] = []

    def ajouter(self, valeur: float) -> None:
        """Enregistre une nouvelle mesure.

        Parameters
        ----------
        valeur : float
            Valeur mesurée, exprimée dans l'unité du capteur.

        Raises
        ------
        TypeError
            Si `valeur` n'est pas un nombre.
        """
        if not isinstance(valeur, (int, float)):
            raise TypeError("la mesure doit être numérique")
        self.mesures.append(float(valeur))
```

> Les méthodes privées (`_interne`) et les méthodes spéciales évidentes peuvent se contenter d'un commentaire ou d'une *docstring* d'une ligne.

---

## 4. Des exemples exécutables : `doctest`

Une section `Examples` qui ne fonctionne plus est une source de confusion. Le module standard `doctest` **exécute** les lignes qui commencent par `>>>` dans les *docstrings* et compare le résultat obtenu à celui qui est écrit en dessous.

```python
def moyenne(valeurs: list[float]) -> float:
    """Renvoie la moyenne arithmétique de `valeurs`.

    >>> moyenne([1, 2, 3])
    2.0
    >>> moyenne([])
    Traceback (most recent call last):
        ...
    ValueError: liste vide
    """
    if not valeurs:
        raise ValueError("liste vide")
    return sum(valeurs) / len(valeurs)


if __name__ == "__main__":
    import doctest
    doctest.testmod()          # silencieux si tout passe
```

Plusieurs façons de lancer les tests :

```bash
python mon_module.py -v              # avec le bloc __main__ ci-dessus
python -m doctest -v mon_module.py   # sans rien ajouter au module
pytest --doctest-modules             # intégré à une suite pytest
```

Dans un notebook : `doctest.run_docstring_examples(moyenne, globals(), verbose=True)` ou `doctest.testmod(verbose=True)`.

Points d'attention :

- la sortie attendue est comparée **textuellement** à la représentation (`repr`) du résultat : attention aux flottants (`0.30000000000000004`), à l'ordre des ensembles, aux adresses mémoire ;
- pour les exceptions, seules la première ligne `Traceback…` et la dernière ligne comptent ; `...` remplace la pile d'appels ;
- les directives `# doctest: +ELLIPSIS` ou `+NORMALIZE_WHITESPACE` assouplissent la comparaison ;
- `doctest` ne remplace pas une vraie suite de tests : il garantit surtout que **la documentation dit vrai**.

---

## 5. Documenter un projet

### 5.1 Arborescence type

```
mon_projet/
├── src/mon_paquet/        # code source (docstrings !)
├── tests/
├── docs/                  # documentation longue (Sphinx, MkDocs…)
├── examples/              # scripts ou notebooks d'exemple
├── README.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── LICENSE
└── pyproject.toml
```

### 5.2 Le niveau d'exigence dépend du public

| Élément | Projet privé | Projet partagé (équipe) | Projet public / open source |
|---|:---:|:---:|:---:|
| *Docstrings* | ✔ | ✔ | ✔ |
| `README` : but, installation, exemple minimal | ✔ | ✔ | ✔ |
| Exemples (`examples/`) | conseillé | ✔ | ✔ |
| `CHANGELOG` (modifications par version) | | ✔ | ✔ |
| `CONTRIBUTING` (comment contribuer) | | ✔ | ✔ |
| `LICENSE` | | selon le cas | ✔ |
| `CODE_OF_CONDUCT` | | | ✔ |
| Dossier `docs/` et site publié | | conseillé | ✔ |

Même pour un projet privé, **vous êtes un utilisateur** : notez tout ce qui risque de vous dérouter dans six mois.

Un README minimal répond à cinq questions : *Qu'est-ce que c'est ? Pourquoi l'utiliser ? Comment l'installer ? Comment s'en servir (exemple court) ? Où trouver de l'aide ou signaler un problème ?*

### 5.3 Organiser le dossier `docs/` : le cadre Diátaxis

Daniele Procida propose de séparer la documentation en **quatre types**, qui répondent à quatre besoins différents :

| Type | Orientation | Question du lecteur | Exemple |
|---|---|---|---|
| **Tutoriels** | apprentissage | « Je débute, guidez-moi. » | « Entraîner votre premier modèle en 10 minutes » |
| **Guides pratiques** (*how-to*) | résolution d'un problème | « Comment faire X ? » | « Charger des données depuis S3 » |
| **Référence** | information | « Quelle est la signature exacte de… ? » | documentation d'API générée depuis les *docstrings* |
| **Explications** | compréhension | « Pourquoi est-ce conçu ainsi ? » | « Choix de l'architecture du pipeline » |

Les *docstrings* alimentent la partie **Référence** ; les trois autres s'écrivent à la main (en reStructuredText ou en Markdown).

---

## 6. Générer la documentation avec Sphinx

[Sphinx](https://www.sphinx-doc.org) est le générateur de documentation de référence de l'écosystème Python (documentation de Python elle-même, NumPy, pandas, scikit-learn…). Il produit du HTML, de l'ePub, du LaTeX (puis du PDF), des pages de manuel, à partir de fichiers reStructuredText ou Markdown et des *docstrings* de votre code.

### 6.1 Installation

```bash
pip install sphinx sphinx-rtd-theme sphinx-autodoc-typehints sphinx-autoapi
```

| Paquet | Rôle |
|---|---|
| `sphinx` | le générateur lui-même, avec ses extensions intégrées (`autodoc`, `napoleon`, `viewcode`, `doctest`…) |
| `sphinx-autodoc-typehints` | reporte les annotations de type de la signature dans la documentation |
| `sphinx-rtd-theme` | thème visuel du site [Read the Docs](https://readthedocs.org) |
| `sphinx-autoapi` | génère toutes les pages d'API en analysant le code source, sans écrire un fichier `.rst` par module (et sans importer le code) |

> Sous Linux ou macOS, Sphinx est aussi disponible via `apt` ou `brew`, mais l'installation dans l'environnement virtuel du projet garantit l'accès à votre code et à ses dépendances.

### 6.2 Initialisation

```bash
sphinx-quickstart docs
```

L'assistant pose quelques questions (nom du projet, auteur, langue — répondez `fr` —, séparation `source/` et `build/`). Il crée notamment :

- `docs/conf.py` : la configuration (c'est un fichier Python) ;
- `docs/index.rst` : la page d'accueil et le sommaire ;
- `docs/Makefile` et `docs/make.bat` : des raccourcis pour la compilation.

### 6.3 Configuration (`conf.py`)

```python
import sys
from pathlib import Path

# Rendre le code importable par autodoc : on ajoute le dossier
# qui CONTIENT le paquet (ici src/), pas le paquet lui-même.
sys.path.insert(0, str(Path("..", "src").resolve()))

project = "Mon projet"
author = "Équipe Data"
language = "fr"

extensions = [
    "sphinx.ext.autodoc",          # documentation depuis les docstrings
    "sphinx.ext.autosummary",      # tableaux récapitulatifs
    "sphinx.ext.napoleon",         # formats Google et NumPy
    "sphinx.ext.viewcode",         # liens vers le code source
    "sphinx_autodoc_typehints",    # après napoleon
]

autosummary_generate = True
napoleon_numpy_docstring = True    # ou napoleon_google_docstring
html_theme = "sphinx_rtd_theme"
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]
nitpicky = True                    # signale les références introuvables
```

### 6.4 Écrire les pages

reStructuredText est la syntaxe native de Sphinx. Le sommaire se déclare avec la directive `toctree` dans `index.rst` :

```rst
Mon projet
==========

Une courte présentation du projet.

.. toctree::
   :maxdepth: 2
   :caption: Sommaire

   tutoriel
   api
```

Pour la page de référence `api.rst`, deux approches avec `autodoc` :

```rst
Référence de l'API
==================

.. automodule:: mon_paquet.pretraitement
   :members:

.. autosummary::
   :toctree: generated

   mon_paquet.pretraitement
   mon_paquet.modeles
```

`automodule` (ou `autoclass`, `autofunction`) insère la documentation d'un objet ; `autosummary` produit un tableau récapitulatif et, avec `:toctree:`, une page par élément.

### 6.5 Tout automatiser avec `sphinx-autoapi`

Pour un gros projet, écrire ces directives à la main est fastidieux. `sphinx-autoapi` parcourt le code et produit toute l'API :

```python
extensions = [..., "autoapi.extension"]
autoapi_dirs = ["../src/mon_paquet"]   # chemin relatif à conf.py
```

puis, dans `index.rst` :

```rst
.. toctree::
   :maxdepth: 3

   autoapi/index
```

> `autoapi` analyse statiquement le code : il n'a pas besoin de l'importer (pas de `sys.path` à régler, pas de dépendances lourdes à installer pour compiler la doc). Utilisez soit `autoapi`, soit les directives `autodoc` écrites à la main, mais pas les deux pour les mêmes modules, sous peine de doublons.

### 6.6 Compiler

```bash
sphinx-build -M html docs docs/_build    # ou : cd docs && make html
```

- `-M html` choisit le format (`html`, `epub`, `latexpdf`, `man`…) ;
- le premier chemin est le dossier **source** de la documentation (celui de `conf.py`) ;
- le second est le dossier de **sortie** ; ouvrez ensuite `docs/_build/html/index.html`.

Ajoutez `-W` **après** les chemins (`sphinx-build -M html docs docs/_build -W`) pour transformer les avertissements en erreurs, ce qui est utile en intégration continue. Avec l'extension `sphinx.ext.doctest`, `sphinx-build -b doctest docs docs/_build/doctest` exécute les exemples `>>>` de la documentation.

> ⚠️ Avec `-M`, cette option doit être le **premier** argument de `sphinx-build`.

Sphinx ne produit pas directement de PDF : `make latexpdf` génère du LaTeX puis le compile (une distribution LaTeX est nécessaire). Pour d'autres conversions de formats, `pandoc` est le « couteau suisse » de référence.

### 6.7 Écrire en Markdown plutôt qu'en reStructuredText

L'extension [MyST-Parser](https://myst-parser.readthedocs.io) (`pip install myst-parser`, puis `"myst_parser"` dans `extensions`) permet d'écrire les pages en Markdown, y compris les directives Sphinx. Les *docstrings*, elles, restent en reStructuredText ou au format NumPy/Google.

### 6.8 Publier

[Read the Docs](https://readthedocs.org) compile et héberge gratuitement la documentation des projets open source à chaque `git push`, avec gestion des versions. GitHub Pages ou GitLab Pages sont des alternatives simples.

---

## 7. Panorama des outils

| Outil | Rôle |
|---|---|
| `help()`, `pydoc`, `inspect` | lire les *docstrings* depuis Python (`python -m pydoc -b` ouvre un navigateur) |
| `doctest` | exécuter les exemples des *docstrings* |
| **Sphinx** | site de documentation complet, standard de l'écosystème scientifique |
| **MkDocs** + `mkdocstrings` (thème *Material*) | alternative en Markdown, très populaire pour les projets récents |
| `pdoc` | documentation d'API en une commande, sans configuration |
| **Read the Docs** | compilation et hébergement automatiques |
| **Ruff** (règles `D`) | vérifie la présence et la forme des *docstrings* (successeur de `pydocstyle`) |
| `interrogate` | mesure le taux de couverture des *docstrings* |
| `mypy`, `pyright` | vérifient la cohérence des annotations de type |

Exemple de configuration Ruff dans `pyproject.toml` :

```toml
[tool.ruff.lint]
extend-select = ["D"]            # règles pydocstyle

[tool.ruff.lint.pydocstyle]
convention = "numpy"             # ou "google", "pep257"
```

---

## 8. À retenir

- Les **commentaires** expliquent le *pourquoi* aux développeurs ; la **documentation** explique le *quoi* et le *comment* aux utilisateurs.
- Une **docstring** est la première instruction d'un module, d'une classe ou d'une fonction ; elle est accessible via `__doc__`, `help()` et `inspect.getdoc()`.
- PEP 257 : `"""`, une ligne de résumé, une ligne vide, puis les détails.
- Un **format unique** par projet ; NumPy est la norme en Data/IA.
- Les annotations de type documentent les types ; ne les recopiez pas dans la *docstring*.
- `doctest` garantit que vos exemples restent vrais.
- Un projet se documente aussi hors du code : README, CHANGELOG, LICENSE, et un dossier `docs/` organisé en tutoriels, guides, référence et explications.
- **Sphinx** (+ `napoleon`, `autodoc` ou `autoapi`) transforme le tout en site web.

---

## Ressources

- [PEP 257 – Docstring Conventions](https://peps.python.org/pep-0257/) et [PEP 8 – Comments](https://peps.python.org/pep-0008/#comments)
- [Guide de style des docstrings NumPy](https://numpydoc.readthedocs.io/en/latest/format.html) · [Guide de style Google](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings)
- [Documentation du module `doctest`](https://docs.python.org/fr/3.12/library/doctest.html)
- [Tutoriel officiel de Sphinx (fr)](https://www.sphinx-doc.org/fr/master/tutorial/) · [Extension `napoleon`](https://www.sphinx-doc.org/en/master/usage/extensions/napoleon.html) · [`autodoc`](https://www.sphinx-doc.org/en/master/usage/extensions/autodoc.html)
- [sphinx-autoapi](https://sphinx-autoapi.readthedocs.io) · [sphinx-autodoc-typehints](https://pypi.org/project/sphinx-autodoc-typehints/) · [MyST-Parser](https://myst-parser.readthedocs.io)
- [Diátaxis, un cadre pour la documentation technique](https://diataxis.fr)
- [Introduction à Sphinx (blog de FLOZz, fr)](https://blog.flozz.fr/2020/09/07/introduction-a-sphinx-un-outil-de-documentation-puissant/)
- Vidéos : Carol Willing, [*Practical Sphinx*, PyCon 2018](https://www.youtube.com/watch?v=0ROZRNZkPS8) ; Daniele Procida, [*Documentation-driven development*, PyCon 2016](https://www.youtube.com/watch?v=bQSR1UpUdFQ)
- Projets bien documentés à observer : [pandas](https://pandas.pydata.org/docs/), [scikit-learn](https://scikit-learn.org/stable/), [requests](https://requests.readthedocs.io), [Django](https://docs.djangoproject.com)
