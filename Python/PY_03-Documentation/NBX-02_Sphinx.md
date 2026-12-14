# Utilisation de Sphinx pour la documentation

## Introduction



## Installation de Sphinx et initialisation du projet

### Installation

Pour commencer à engendrer la documentation technique de votre code, à partir du moment où vous avez associé des _docstrings_ aux fonctions et aux classes, il faut d'abord installer les bibliothèques :
``` bash
pip install sphinx sphinx-autodoc-typehints sphinx-rtd-theme sphinx-autoapi
```

> Pour les systèmes d'exploitation de type UNIX, vous pouvez également installer sphinx avec les gestionnaires de paquetages système comme `apt` (Linux) ou `hombrew` (macOS, Linux)

- **sphinx** : c'est le générateur principal de documentation open-source pour le langage Python, utilisé largement dans la communauté scientifique et logicielle. Il permet de structurer, construire et exporter la documentation de projets Python en utilisant des formats comme reStructuredText ou Markdown, puis de la générer en plusieurs formats tels que HTML, PDF (via LaTeX), ePub, pages de manuel, etc. Sphinx inclut une architecture extensible où tu peux ajouter des plugins (extensions) pour enrichir les fonctionnalités.

- **sphinx-autodoc-typehints** : cette extension permet d'intégrer automatiquement dans la documentation les annotations de types Python 3 présentes dans le code source (type hints). Elle complète `sphinx.ext.autodoc` en affichant clairement les types des arguments et des valeurs de retour dans la documentation générée, à partir des annotations de fonction : cela simplifie et uniformise la documentation des interfaces de programmation, sans avoir à doubler l'information dans les docstrings. Pratique pour les projets modernes qui utilisent massivement les type hints.

- **sphinx-rtd-theme** : il s'agit d'un thème pour Sphinx qui copie le style graphique du site [Read The Docs]() — l'une des plateformes les plus populaires pour héberger de la documentation technique. Ce thème est très apprécié pour sa clarté, sa responsivité, et son ergonomie, rendant la documentation générée accessible et esthétique, notamment pour consulter sur le web.

- **sphinx-autoapi** : cette extension permet d'automatiser la génération de documentation API à partir du code source directement (non limité à Python, elle inclut aussi C++, Go, Java, etc). Elle analyse et construit automatiquement la structure des modules, classes, fonctions, attributs, ce qui évite d'écrire à la main des fichiers reStructuredText (index, modules, etc.), et facilite la documentation des grands projets. Cela accélère énormément la production de documentation exhaustive à partir du code existant.[9]

Chaque composant répond à un besoin distinct dans la chaîne de production de documentation technique Python moderne : Sphinx (base), sphinx-autodoc-typehints (annotation des types), sphinx-rtd-theme (thème visuel web populaire), sphinx-autoapi (génération automatique d'API depuis le code source).[3][4][1][2][9]

[1](https://pypi.org/project/sphinx-autodoc-typehints/)
[2](https://deusyss.developpez.com/tutoriels/Python/SphinxDoc/)
[3](https://github.com/wheerd/sphinx-autodoc-typehints)
[4](https://sites.cnam.fr/GeF/Sphinx.html)
[5](https://pypi.org/project/sphinx-autodoc-napoleon-typehints/)
[6](https://www.sphinx-doc.org/fr/master/tutorial/)
[7](https://www.sphinx-doc.org/en/master/usage/extensions/autodoc.html)
[8](https://blog.flozz.fr/2020/09/07/introduction-a-sphinx-un-outil-de-documentation-puissant/)
[9](https://ianhopkinson.org.uk/2021/09/python-documentation-with-sphinx/)
[10](https://www.sphinx-doc.org/fr/master/usage/quickstart.html)

Une fois les bibliothèques installées, il reste à initialiser la documentation avec la commande suivante :
```bash
sphinx-quickstart docs
```

Celle-ci crée un dossier `docs/` qui contiendra :
- un fichier de configuration `conf.py`
- un fichier `index.rst`

### Configuration de base (`conf.py`)

Dans un premier temps, activez les extensions indispensables :
```python
extensions = [
    'sphinx.ext.autodoc',           # Génère la doc depuis les docstrings
    'sphinx.ext.autosummary',       # Résumés automatiques des objets
    'sphinx.ext.napoleon',          # Supporte les formats Google et NumPy docstrings
    'sphinx.ext.viewcode',          # Ajoute des liens vers le code source
    'sphinx_autodoc_typehints',     # Documente les types Python
    'autoapi.extension',            # Génération automatique de l'API (optionnelle, voir plus bas)
]
```

Configurez le chemin vers vos modules Python :
  ```python
  import os, sys
  sys.path.insert(0, os.path.abspath('../votre_package'))
  ```

Choisissez un thème, par exemple celui recommandé :
```python
html_theme = "sphinx_rtd_theme"
```

Activez l’automatisation des résumés :
```python
autosummary_generate = True
```

### Structuration de la documentation

Le fichier `index.rst` doit contenir la racine de votre documentation et une arborescence des modules avec la directive `toctree` :
```
.. toctree::
    :maxdepth: 2
    :caption: Sommaire

    modules
    api
```

Pour une API complète, créez un fichier `api.rst` et incluez-y :
```
.. autosummary::
    :toctree: generated

    votre_package.module1
    votre_package.module2
```

Après compilation (`make html`), Sphinx génère automatiquement la documentation pour chaque module spécifié.[6][4]

## Bonnes pratiques de docstring

Sphinx supporte plusieurs formats de syntaxe des textes de documentation. Hormis reStructuredText, vous pouvez également rédiger vos _docstrings_ au format Google ou NumPy grâce à l'intégration de l’extension `napoleon` :
  ```python
  def foo(bar: int) -> str:
      """
      Description de la fonction.

      Args:
          bar (int): Un entier.

      Returns:
          str: Description du résultat.
      """
  ```
- Documentez classes, méthodes, modules, exceptions et variables globales.


### Extensions et automatisation

**Sphinx** accepte de nombreuses extensions pour des besoins particuliers. Certaines de ces extensions sont empaquetées avec Sphinx, tandis que d'autres extensions tierces sont accessibles via [sphinx-contrib](https://github.com/sphinx-contrib/) (qui n'est pas un dépôt officiel).

> [Extensions couplées avec Sphinx](https://www.sphinx-doc.org/en/master/usage/extensions/index.html)

### autoapi.extension

`autoapi.extension` permet de documenter automatiquement tout le code d’un paquetage Python, sans fichiers `.rst` pour chaque module :
  ```python
  autoapi_type = 'python'
  autoapi_dirs = ['../votre_package']
  ```

Ajoutez la doc générée au `toctree` principal :
  ```
  .. toctree::
     :maxdepth: 3

     autoapi/index
  ```

Sphinx supporte également le parsing Markdown via l’extension MyST si vous préférez ce format pour vos pages.[7]

## Conseils avancés

- Adoptez `sphinx-autodoc-typehints` pour documenter automatiquement les annotations de type Python.
- Utilisez `exclude_patterns` pour éviter d’inclure des fichiers/dossiers inutiles :
  ```python
  exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store']
  ```
- Pour sécuriser la génération, activez le mode "warnings" pour détecter les références invalides :
  ```python
  nitpicky = True
  ```

## Utilisation de Sphinx

### Lancement de la compilation

Une fois la configuration effectuée, et le code correctement commenté, vous pouvez compiler la documentation avec la commande :
```bash
sphinx-build -M html <source> <cible>
```
où
- **-M** est une option permettant de spécifier le format de sortie de la documentation
- **<source>** indique la localisation du dossier à documenter
- **<cible>** indique la localisation du dossier où stocker la documentation engendrée

Sphinx sait engendrer divers formats de fichiers, dont HTML, en premier lieu, mais aussi, par exemple, epub, xml, latex, etc.
En revanche, Sphinx n'engendre pas directement des fichiers PDF.
Pour cela Sphinx crée d'abord des fichiers au format LaTeX, le standard des publications scientifiques, puis compile LaTeX en PDF.

> **N.B.** Il existe des outils système de conversion de formats de documents. Le plus connu est `pandoc`, qui est le « _coutenu suisse_ » de la conversion



## Ressources


[1](https://blog.flozz.fr/2020/10/04/documenter-un-projet-python-avec-sphinx/)
[2](https://www.sphinx-doc.org/en/master/usage/configuration.html)
[3](https://deusyss.developpez.com/tutoriels/Python/SphinxDoc/)
[4](https://www.sphinx-doc.org/en/master/tutorial/automatic-doc-generation.html)
[5](https://www.sphinx-doc.org/en/master/usage/extensions/autodoc.html)
[6](https://stackoverflow.com/questions/2701998/automatically-document-all-modules-recursively-with-sphinx-autodoc/21665947)
[7](https://stackoverflow.com/questions/2471804/using-sphinx-with-markdown-instead-of-rest)
[8](https://documatt.com/blog/21/sphinx-conf-py-tips/)
[9](https://www.sphinx-doc.org/fr/master/tutorial/getting-started.html)
[10](https://encause.fr/comment-configurer-sphinx-pour-documenter-votre-code-python/)
[11](https://www.sphinx-doc.org/fr/master/usage/quickstart.html)
[12](https://blog.flozz.fr/2020/09/07/introduction-a-sphinx-un-outil-de-documentation-puissant/)
[13](https://inspe-sciedu.gricad-pages.univ-grenoble-alpes.fr/reflexpro/syntaxe_sphinx.html)
[14](https://perso.liris.cnrs.fr/francoise.conil/documenter-son-projet-avec-sphinx/)
[15](https://bylr.info/articles/2022/05/10/api-doc-with-sphinx-autoapi/)
[16](https://he-arc.github.io/livre-python/sphinx/index.html)
[17](https://towardsdatascience.com/apply-sphinxs-functionality-to-create-documentation-for-your-next-data-science-project/)
[18](https://sites.cnam.fr/GeF/Sphinx.html)
[19](https://github.com/npiesco/sphinx-autodoc-guide)
[20](https://www.reddit.com/r/learnpython/comments/17y5mc3/sphinx_documentation_with_srcmy_package_structure/)
