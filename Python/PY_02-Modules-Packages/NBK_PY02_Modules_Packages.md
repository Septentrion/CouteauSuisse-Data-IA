# Modules et paquetages en Python

## Introduction

Cet article explore les **modules** et les **paquetages** (packages) Python, deux mécanismes qui facilitent la programmation modulaire.

La modularisation du code dans une grande application présente plusieurs avantages :

1. **Simplicité** : plutôt que de se concentrer sur l'ensemble du problème, un module se concentre généralement sur une partie relativement petite du problème. Si vous travaillez sur un seul module, vous aurez un domaine plus petit à comprendre. Cela rend le développement plus facile et moins sujet aux erreurs.

2. **Maintenabilité** : les modules sont généralement conçus de manière à imposer des limites logiques entre différents domaines de problèmes. Si les modules sont écrits de manière à minimiser l'interdépendance, la probabilité que les modifications apportées à un seul module aient un impact sur d'autres parties du programme est réduite. (Vous pouvez même être en mesure d'apporter des modifications à un module sans avoir aucune connaissance de l'application en dehors de ce module.) Cela permet à une équipe de nombreux programmeurs de travailler en collaboration sur une grande application de manière plus viable.

3. **Réutilisabilité** : les fonctionnalités définies dans un seul module peuvent être facilement réutilisées (via une interface correctement définie) par d'autres parties de l'application. Cela élimine le besoin de dupliquer le code.

4. **Portée** : les modules définissent généralement un espace de noms distinct, ce qui permet d'éviter les collisions entre les identifiants dans différentes zones d'un programme. (L'un des principes du Zen de Python est que les espaces de noms sont une excellente idée - faisons-en plus !)

Les fonctions, les modules et les packages sont tous des constructions en Python qui favorisent la modularisation du code.

## Modules

### Qu'est-ce qu'un module ?

Fondamentalement, un module Python peut être décrit comme un fichier contenant du code Python. D'une manière générale, une bonne pratique est d'utiliser un module pour <u>déclarer des objets</u> (des variables , des fonctions de classes, etc.). Un module ne devrait pas exécuter de code, ce privilège étant réservé à l'application.

Il existe en fait trois façons différentes de définir un module en Python :

- Un module peut être écrit en **Python** lui-même.

- Un module peut être écrit en **C** et chargé dynamiquement au moment de l'exécution, comme le module re (expression régulière).

- Un module intégré est intrinsèquement contenu dans l'interpréteur, comme le module **itertools**.

Le contenu d'un module est accessible de la même manière dans les trois cas : avec l'instruction **import**.

Ici, l'accent sera principalement mis sur les modules écrits en Python. L'avantage des modules écrits en Python est qu'ils sont extrêmement simples à créer. Il vous suffit de créer un fichier contenant du code Python légitime, puis de lui donner un nom avec une extension `.py`. C'est tout ! Aucune syntaxe spéciale n'est nécessaire.

Par exemple, supposons que vous ayez créé un fichier appelé `mod.py` contenant les éléments suivants :   

```python
s = "If Comrade Napoleon says it, it must be right."
a = [100, 200, 300]

def foo(arg):
    print(f'arg = {arg}')

class Foo:
    pass
```

Le fichier peut être importé comme module dans Python :

```python
import mod

print (mod.s)

x = mod.Foo()
```

C'est (presque) aussi simple que cela.

### Le système de chemins des modules Python

Lorsque l'interpréteur exécute l'instruction `import` ci-dessus, il recherche `mod.py` dans une liste de répertoires assemblés à partir des sources suivantes :

- Le répertoire à partir duquel le script d'entrée a été exécuté ou le répertoire actuel si l'interpréteur est exécuté de manière interactive

- La liste des répertoires contenus dans la variable d'environnement **PYTHONPATH**, si elle est définie. (Le format de **PYTHONPATH** dépend du système d'exploitation mais doit imiter la variable d'environnement **PATH**.)

- Une liste de répertoires dépendant de l'installation configurée au moment de l'installation de Python

Le chemin de recherche résultant est accessible dans la variable Python sys.path, qui est obtenue à partir d'un module nommé sys :

```python
import sys

sys.path
```

### Importer un module

#### L'instruction `import`

Le contenu du module est mis à disposition de d'un programme appelant avec l'instruction `import`Celle-ci prend de nombreuses formes différentes, présentées ci-dessous.

> **N.B.** Pour des raisons d'efficacité, les modules ne sont chargés qu'une seul fois par session d'interprétation (exécution du programme principal), même s'ils sont importés plusieurs fois.

##### import <module_name>

Cest la forme la plus simple. Notez que cela ne rend pas le contenu du module directement accessible à l'appelant. Chaque module possède sa propre table de symboles privée, qui sert de table de symboles globale pour tous les objets définis dans le module. Ainsi, un module crée un espace de noms distinct, comme déjà indiqué.

Cette instruction place uniquement le module dans la table de symboles de l'appelant. Les objets définis dans le module restent dans la table de symboles privée du module.

Depuis l'appelant, les objets du module ne sont accessibles que lorsqu'ils sont préfixés par le nom du module :.

```python
import mod

mod.s
```

Il est aussi possible de renommer le module avec un alias vai le mot-clef `as`

```python
import mod as mymodule
```

C'est une manière  supplémentaire déviter les conflits de nommage.

##### from <module_name> import <name(s)>

Une forme alternative de l'instruction d'importation permet d'importer des objets individuels du module directement dans la table des symboles de l'appelant.

Après l'exécution de l'instruction ci-dessus, <name(s)> peut être référencé dans l'environnement de l'appelant sans le préfixe <module_name> :

```python
from mod import s, foo
s
'Si le camarade Napoléon le dit, c'est que c'est vrai.'
foo('quux')
arg = quux

from mod import Foo
x = Foo()
x
<mod.Foo object at 0x02E3AD50>
```

Étant donné que cette forme d'importation place les noms d'objets directement dans la table des symboles de l'appelant, tous les objets qui existent déjà avec le même nom seront écrasés :

```python
a = ['foo', 'bar', 'baz']
a


from mod import a
a
```

Il est même possible d'importer sans distinction tout ce qui se trouve dans un module d'un seul coup :

```python
from <module_name> import *
```

Cela placera les noms de tous les objets de <module_name> dans la table des symboles locale, à l'exception de ceux qui commencent par le trait de soulignement (_) character. Par exemple :

```python
s
'Si le camarade Napoléon le dit, cela doit être vrai.'
a
[100, 200, 300]
foo
<function foo at 0x03B449C0>
Foo
<class 'mod.Foo'>
```

Ce n'est pas forcément recommandé dans le code de production à grande échelle. C'est un peu dangereux car vous saisissez des noms en masse dans la table des symboles locaux. À moins que vous ne les connaissiez tous bien et que vous soyez sûr qu'il n'y aura pas de conflit, vous avez de bonnes chances d'écraser un nom existant par inadvertance. Cependant, cette syntaxe est très pratique lorsque vous vous amusez simplement avec l'interpréteur interactif, à des fins de test ou de découverte, car elle vous donne rapidement accès à tout ce qu'un module a à offrir sans beaucoup de saisie.

### Exécuter un module

Un module étant un programme Python, il peut être exécuté indépendamment. Néanmoins, ceci n'est pas une bonne pratique en général. Si vous avez besoin cela —} ce qui peut arriver — il est conseillé d'ajouter un test vérifiant le statut du module. En effet, tout fichier exécuté en tant que programme principal a pour nom `__main__`. Voici un petit exemple avec une factorielle.

```python
def fact(n):
    return 1 if n == 1 else n * fact(n-1)

if (__name__ == '__main__'):
    import sys
    if len(sys.argv) > 1:
        print(fact(int(sys.argv[1])))
```

## Paquetages

Supposons que vous ayez développé une application très volumineuse qui comprend de nombreux modules. À mesure que le nombre de modules augmente, il devient difficile de les suivre tous s'ils sont regroupés au même endroit. C'est particulièrement le cas s'ils ont des noms ou des fonctionnalités similaires. Vous souhaiterez peut-être disposer d'un moyen de les regrouper et de les organiser.

Les paquetages permettent une structuration hiérarchique de l'espace de noms des modules à l'aide de la notation pointée. De la même manière que les modules permettent d'éviter les collisions entre les noms de variables globales, les paquetages permettent d'éviter les collisions entre les noms de modules.

La création d'un package est assez simple, car elle utilise la structure de fichiers hiérarchique inhérente au système d'exploitation.

### Importation d'un paquetage

#### Import fragmenté

Si l'on consière qu'un paquetage est  « juste » l'organisation hérarchique de modules dans des dossiers (et des sous-dossiers), alors il  n'existe qu'une suel forme d'import :

```python
from pkg import mymodule
# voire
from pkg.subpkg1 import mymodule
# mais pas ...
from pkg import °
```

Cela correspond généralement à la forme désirée. On importe les seuls outils dont on a besoin.

Néanmoins, cela n'autorise pas l'import complet du paquetage.

#### Import complet

Pour import complètement tout le paquetage, il faut ajouter un fichier d'inirialisation nommé`__init__.py`.

Il peut être vide, par défaut. L'important est qu'il existe.

Un fois cela ajouté, vous pouvez écrire :

```python
import pkg
```

### Le fichier d'initialisation

Le fichier d'initialisation est appelé (c'est u programme Python) chaque fois qu'un paquetage ou un module de ce paquetage est importé.

Globalement, le fichier `__init___.py` remplit deux fonctions :

- déclarer des ressources partagées entre tous les modules du paquetage

- importer directement des sous-paquetages

#### Déclarer des ressources

Admettons qeu nous ayons le fichier suivant :

```python
# __init__.py

PI = 3.141592653589793
```

Importer le paquetage met immédiatement à disposition cette variable :

```python
import pkg

function perimeter (radius: int) -> float :
    return 2 * pkg.PI * radius
```

Vous pourriez imaginer d'iniraliser des variables à l'initialisation, en fonctin de la date du jour, par exemple, ou d'autres critères.

> **N.B.** Faites attention que Python ne connaît pas la notion de constante. Donc les variables définies ici sont susceptilbles d'être modifiées par al suite.
> La convention (**PEP 8**) indique que doit être considéré comme une constante un symbole dont le nom est composé de majuscules et de tiret bas. 

Tous les modules du paquetage peuvent également acc&der aux ressources du fichier d'initialisation.

```python
# pkg/mod.oy
function surface (radius: int) -> float :
    from pkg import PI
    return pkg.PI * radius ** PI
```

#### Importer des sous-paquetages

## Ressources

- [Python Modules and Packages – An Introduction – Real Python](https://realpython.com/python-modules-packages/)
- [5. The import system ; Python 3.13.0 documentation](https://docs.python.org/3/reference/import.html)
- [6. Modules ; Python 3.13.0 documentation](https://docs.python.org/3/tutorial/modules.html)
