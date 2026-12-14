# Classes avancées en Python

> **Public** : M2 Data/IA · **Version de Python** : 3.12 · **Durée** : environ 1 h
>
> **Prérequis** : savoir écrire une classe simple (`class`, `__init__`, `self`), connaître les fonctions, les listes et les dictionnaires.

## Objectifs

À la fin de cette séance, vous saurez :

1. distinguer attributs d'instance et de classe, méthodes d'instance, de classe et statiques ;
2. utiliser `property` pour séparer l'interface publique d'un objet de son modèle interne ;
3. choisir entre héritage simple, héritage multiple (et comprendre la MRO) et composition ;
4. définir des contrats avec les classes abstraites (`abc`) et les protocoles (`typing.Protocol`), et écrire une classe générique avec la syntaxe de Python 3.12 ;
5. interroger un objet ou une classe par introspection ;
6. créer des classes dynamiquement, avec `type`, `__init_subclass__` ou une méta-classe.

## Déroulé indicatif

| Partie | Thème | Durée |
|---|---|---|
| 1 | Rappels et spécificités de Python | 10 min |
| 2 | Attributs, méthodes et `property` | 10 min |
| 3 | Héritage et composition | 15 min |
| 4 | Classes abstraites, protocoles, généricité | 10 min |
| 5 | Introspection | 5 min |
| 6 | Programmation dynamique et méta-classes | 10 min |

---

## 1. Rappels et spécificités de Python

### 1.1 Les principes de la programmation orientée objet

D'une manière générale, une classe, dans les langages à base de classes, est un paquetage de variables et de fonctions répondant à trois principes :

1. l'**encapsulation**, c'est-à-dire le fait que la classe trace une frontière entre ce qui lui est propre et ce qui lui est étranger. La première vertu de l'encapsulation est d'éviter les conflits de nommage : deux fonctions peuvent porter le même nom sans ambiguïté puisqu'elles sont déclarées dans des espaces différents. Une autre propriété essentielle est la distinction **public/privé**, qui permet à l'objet de n'exposer qu'une partie de sa constitution, et donc de ne laisser personne d'autre modifier des valeurs dont il a la responsabilité. C'est cette deuxième partie qui manque à Python.
2. l'**instanciation** : une classe est une abstraction qui sert de modèle aux objets concrets de l'application, les **instances**. Dans une version étendue de la POO, les classes sont elles-mêmes des instances d'autres classes, les **méta-classes** (c'est le cas en Python, nous y reviendrons en partie 6).
3. l'**envoi de message**, qui est le modèle d'exécution de ces langages : un objet _envoie un message_ à un autre objet qui, en retour, lui envoie une réponse. Ce modèle est devenu moins visible dans les langages contemporains, mais reste très présent dans **Smalltalk**, par exemple.

Bien qu'il soit souvent considéré comme la pierre angulaire de la POO, l'**héritage** ne fait pas partie des caractéristiques fondamentales de ce paradigme. Il est d'ailleurs très critiqué et doit être manipulé avec parcimonie. Comme nous le verrons, il existe un conflit historique entre les notions d'héritage (simple ou multiple) et de composition.

### 1.2 Ce que Python fait (et ne fait pas)

Python n'est pas un langage orienté objet « pur » au sens de Smalltalk ou d'Eiffel. On le considère plutôt comme un langage impératif muni de fonctionnalités orientées objet très souples. Par rapport à Java ou C# :

- les attributs ne sont pas déclarés explicitement : ils sont créés « à la volée », en général dans le constructeur, mais aussi dans n'importe quelle méthode, voire depuis l'extérieur de l'objet ;
- il n'y a pas de distinction public/privé imposée par le langage, seulement des **conventions** ;
- les types sont dynamiques. Les **annotations de type** (`x: int`) existent, mais elles sont consultatives : elles servent aux outils d'analyse statique (`mypy`, `pyright`) et aux IDE, pas à l'interpréteur ;
- la généricité existe, mais au niveau des annotations seulement (voir partie 4.4).

En revanche, **tout est objet** en Python : les entiers, les fonctions, les modules et les classes elles-mêmes. C'est ce qui rend possible l'introspection et la métaprogrammation que nous verrons en fin de séance.

### 1.3 La syntaxe de base

1. Une classe se déclare avec le mot-clef `class` :

```python
class Car:
    pass
```

2. Une instance est créée en appelant la classe comme une fonction :

```python
c1 = Car()
```

3. Un message est envoyé à un objet avec la notation « pointée » : `c1.get_color()`.

4. Pour hériter d'une autre classe, on la déclare entre parenthèses :

```python
class Vehicle:
    pass

class Car(Vehicle):
    pass
```

### 1.4 Public, « protégé », « privé » : des conventions

```python
class Car:
    def __init__(self, initial_fuel: float) -> None:
        self.color = "white"         # public
        self._speed = 0              # « protégé » : usage interne, par convention
        self.__tank = initial_fuel   # « privé » : le nom est modifié (name mangling)

    def fill_tank(self) -> float:
        # `volume` est une variable locale, `self.__tank` un attribut d'instance
        volume = 100 - self.__tank
        self.__tank = 100
        return volume


my_car = Car(30)
print(my_car.fill_tank())   # 70
print(my_car._speed)        # 0 : rien ne l'interdit
# print(my_car.__tank)      # AttributeError
print(my_car._Car__tank)    # 100 : l'attribut reste accessible
```

> **Attention** : le double soulignement ne rend **pas** un attribut privé. Python se contente de le renommer en `_NomDeClasse__attribut` (_name mangling_). Le but est d'éviter les collisions de noms entre une classe et ses sous-classes, pas de protéger la donnée.

La règle à retenir est celle de la communauté Python : _« We are all consenting adults here »_. Un `_` en préfixe signifie « ne touchez pas à ceci de l'extérieur, cela peut changer sans prévenir ».

---

## 2. Attributs, méthodes et `property`

### 2.1 Attributs d'instance et attributs de classe

Un attribut déclaré dans le corps de la classe est **partagé** par toutes les instances. Un attribut créé via `self` est propre à chaque instance.

```python
class Player:
    count = 0                    # attribut de classe

    def __init__(self, name: str) -> None:
        self.name = name         # attribut d'instance
        Player.count += 1


a, b = Player("Ada"), Player("Bob")
print(Player.count, a.count)     # 2 2
```

> **Piège classique** : un attribut de classe mutable (liste, dictionnaire) est partagé entre toutes les instances. `class Bag: items = []` puis `b1.items.append(...)` modifie aussi `b2.items`. Initialisez les conteneurs dans `__init__`.

### 2.2 Méthodes d'instance, de classe et statiques

| Type | Décorateur | Premier paramètre | Usage typique |
|---|---|---|---|
| Méthode d'instance | aucun | `self` (l'instance) | comportement d'un objet |
| Méthode de classe | `@classmethod` | `cls` (la classe) | constructeurs alternatifs, fabriques |
| Méthode statique | `@staticmethod` | aucun | fonction utilitaire rangée dans la classe |

```python
from datetime import date


class Person:
    def __init__(self, name: str, age: int) -> None:
        self.name = name
        self.age = age

    @classmethod
    def from_birth_year(cls, name: str, year: int) -> "Person":
        # `cls` vaut la sous-classe si on appelle Student.from_birth_year(...)
        return cls(name, date.today().year - year)

    @staticmethod
    def is_adult(age: int) -> bool:
        return age >= 18


p = Person.from_birth_year("Alan", 1990)
print(Person.is_adult(p.age))   # True
```

L'intérêt de `@classmethod` par rapport à une fonction libre est qu'elle respecte l'héritage : appelée sur une sous-classe, elle construit une instance de la sous-classe.

### 2.3 Quelques méthodes spéciales utiles

Les méthodes « magiques » (ou _dunder methods_, pour _double underscore_) permettent à vos objets de s'intégrer au langage :

| Méthode | Déclenchée par |
|---|---|
| `__repr__` | `repr(obj)`, affichage dans la console (destinée aux développeurs) |
| `__str__` | `str(obj)`, `print(obj)` (destinée aux utilisateurs) |
| `__eq__`, `__lt__`… | `==`, `<`… |
| `__len__`, `__iter__`, `__contains__` | `len(obj)`, `for x in obj`, `x in obj` |
| `__call__` | `obj(...)` |

```python
class Inventory:
    def __init__(self) -> None:
        self._items: list[str] = []

    def add(self, item: str) -> None:
        self._items.append(item)

    def __len__(self) -> int:
        return len(self._items)

    def __contains__(self, item: str) -> bool:
        return item in self._items

    def __repr__(self) -> str:
        return f"Inventory({self._items!r})"


inv = Inventory()
inv.add("épée")
print(len(inv), "épée" in inv, inv)   # 1 True Inventory(['épée'])
```

> Pour des classes qui contiennent essentiellement des données, le décorateur `@dataclass` écrit `__init__`, `__repr__` et `__eq__` à votre place (voir le support sur les structures de données).

### 2.4 `property` : séparer l'interface du modèle interne

En Java, on écrit systématiquement des _getters_ et des _setters_ pour pouvoir changer plus tard la représentation interne. En Python, c'est inutile : on commence avec un attribut public, et si un contrôle devient nécessaire, on le transforme en **propriété** sans changer le code des utilisateurs.

```python
class Character:
    MAX_HP = 100

    def __init__(self, name: str) -> None:
        self.name = name
        self.hp = self.MAX_HP          # passe déjà par le setter

    @property
    def hp(self) -> int:
        """Points de vie, toujours compris entre 0 et MAX_HP."""
        return self._hp

    @hp.setter
    def hp(self, value: int) -> None:
        self._hp = max(0, min(value, self.MAX_HP))

    @property
    def is_alive(self) -> bool:        # propriété calculée, en lecture seule
        return self.hp > 0


c = Character("Ada")
c.hp -= 150
print(c.hp, c.is_alive)   # 0 False
# c.is_alive = True       # AttributeError : pas de setter
```

Trois usages typiques de `property` :

1. **valider** une valeur à l'affectation (bornes, type) ;
2. **calculer** une valeur à partir d'autres attributs (`is_alive`, `level` calculé depuis l'expérience) ;
3. **exposer en lecture seule** un attribut interne.

Une bonne conception va plus loin : plutôt que d'exposer `hp` en écriture, on expose des **cas d'utilisation** (`take_damage(n)`, `heal(n)`, `rest()`), et les attributs restent internes. L'objet garde ainsi la responsabilité de sa cohérence.

---

## 3. Héritage et composition

La modularisation du code peut se faire de deux manières dans un langage objet : par **héritage** (on mutualise ce qui est commun dans un arbre de classes) ou par **composition** (on assemble un objet à partir de pièces indépendantes).

### 3.1 Héritage simple : une pyramide taxonomique

On organise les classes en arbre, souvent appelé **arbre de Porphyre** en référence aux premières tentatives grecques de classification du vivant. La racine est la classe la plus générique, les feuilles sont les classes les plus spécialisées.

```python
class Character:
    def __init__(self, name: str) -> None:
        self.name = name

    def attack(self) -> int:
        return 1

    def describe(self) -> str:
        return f"{self.name} inflige {self.attack()} dégât(s)"


class Warrior(Character):
    def __init__(self, name: str, strength: int) -> None:
        super().__init__(name)        # on délègue au parent
        self.strength = strength

    def attack(self) -> int:          # redéfinition (override)
        return super().attack() + self.strength


print(Warrior("Conan", 5).describe())   # Conan inflige 6 dégât(s)
```

Points clés :

- `super()` renvoie un intermédiaire vers la classe **suivante dans la MRO** (voir 3.2), pas forcément vers le parent direct ;
- `describe` appelle `self.attack()` : c'est la version de la sous-classe qui est exécutée (**polymorphisme**) ;
- toute classe hérite implicitement d'`object`.

C'est la vision traditionnelle de la POO à base de classes. Simple à comprendre, elle devient fragile quand l'arbre s'approfondit : une modification de la racine se propage partout, et le monde réel rentre rarement dans une seule taxonomie (un magicien-guerrier est-il un magicien ou un guerrier ?).

### 3.2 L'héritage multiple et la MRO

L'héritage multiple transforme la pyramide en **treillis**, ce qui gagne en souplesse de description. Peu de langages le permettent (C++, Python, Eiffel, Common Lisp, OCaml, Perl…), car il pose de vrais problèmes :

1. **Ambiguïté** : si deux classes parentes définissent la même méthode, laquelle appeler ? L'exemple classique est le [diamant de Nixon](https://fr.wikipedia.org/wiki/Diamant_de_Nixon) : Nixon est quaker (donc pacifiste) et républicain (donc non pacifiste).
2. **Complexité** : plusieurs hiérarchies entremêlées sont difficiles à comprendre et à maintenir.
3. **Couplage** : les classes deviennent fortement interdépendantes, donc rigides.

Python résout l'ambiguïté avec un ordre de résolution déterministe, la **MRO** (_Method Resolution Order_), calculée par l'algorithme de **linéarisation C3**. On la consulte avec `Classe.__mro__` ou `Classe.mro()`.

```python
class Agent:
    def act(self) -> str:
        return "Agent"

class Quaker(Agent):
    def act(self) -> str:
        return "pacifiste -> " + super().act()

class Republican(Agent):
    def act(self) -> str:
        return "belliciste -> " + super().act()

class Nixon(Quaker, Republican):
    pass


print([c.__name__ for c in Nixon.__mro__])
# ['Nixon', 'Quaker', 'Republican', 'Agent', 'object']
print(Nixon().act())
# pacifiste -> belliciste -> Agent
```

Deux règles de la linéarisation C3 :

- une classe apparaît toujours **avant** ses parents ;
- l'ordre des parents dans la déclaration (`Quaker, Republican`) est **conservé**.

Remarquez que `super()` dans `Quaker` appelle `Republican`, et non `Agent` : c'est le principe de l'**héritage coopératif**. Chaque classe appelle `super()` et la chaîne parcourt toute la MRO, chaque méthode n'étant appelée qu'une fois. Si l'ordre demandé est impossible à respecter, Python lève une `TypeError` dès la définition de la classe.

> L'héritage multiple n'est donc pas indécidable en Python, mais le résultat dépend de l'ordre de déclaration, ce qui reste une source de surprises. On le réserve en pratique aux **mixins** (ci-dessous).

### 3.3 La composition

À l'inverse de l'héritage, la composition n'est pas hiérarchique. Il s'agit de construire un objet à partir d'éléments distincts, comme on assemble un objet à partir de pièces détachées. Le principe de conception associé est célèbre : _« Favor composition over inheritance »_ (Gamma _et al._, _Design Patterns_, 1994).

On distingue les deux relations ainsi :

- **héritage** : relation « **est un** » (un guerrier _est un_ personnage) ;
- **composition** : relation « **a un** » (un personnage _a un_ inventaire, _a une_ arme).

#### Par les attributs

On crée un attribut pour chaque composant, et l'objet **délègue** le travail à ses composants.

```python
class Weapon:
    def __init__(self, name: str, damage: int) -> None:
        self.name, self.damage = name, damage


class Fighter:
    def __init__(self, name: str, weapon: Weapon) -> None:
        self.name = name
        self.weapon = weapon            # composant injecté

    def attack(self) -> int:
        return self.weapon.damage       # délégation


hero = Fighter("Ada", Weapon("épée", 7))
hero.weapon = Weapon("arc", 4)          # on change de comportement à l'exécution
print(hero.attack())                    # 4
```

- **Avantages** : aucun conflit de noms puisque les composants sont isolés ; on peut remplacer un composant à l'exécution ; chaque composant se teste séparément.
- **Inconvénients** : l'objet n'est pas uniforme, on manipule des éléments séparés (`hero.weapon.damage`), et il faut écrire les méthodes de délégation. Passer les composants au constructeur, comme ici, s'appelle l'**injection de dépendance** ; à grande échelle, cela peut devenir lourd.

#### Par l'héritage : les mixins

Une seconde manière est de profiter de l'héritage multiple, mais avec discipline. Un **mixin** est une petite classe qui apporte **un seul** comportement, n'a pas d'état propre (ou très peu), n'est pas destinée à être instanciée seule et ne dépend pas des autres mixins. C'est l'équivalent méthodologique des _traits_ de PHP, Rust ou Scala.

```python
import json


class JsonMixin:
    def to_json(self) -> str:
        return json.dumps(self.__dict__, ensure_ascii=False)


class ReprMixin:
    def __repr__(self) -> str:
        attrs = ", ".join(f"{k}={v!r}" for k, v in self.__dict__.items())
        return f"{type(self).__name__}({attrs})"


class Item(ReprMixin, JsonMixin):
    def __init__(self, name: str, price: int) -> None:
        self.name, self.price = name, price


i = Item("potion", 10)
print(i)            # Item(name='potion', price=10)
print(i.to_json())  # {"name": "potion", "price": 10}
```

- **Avantage** : l'objet garde son uniformité, les méthodes des classes « sœurs » sont fusionnées.
- **Inconvénient** : l'indépendance des mixins est une bonne pratique, pas une garantie du langage ; rien n'empêche un développeur de la violer.

### 3.4 En résumé

| Situation | Choix conseillé |
|---|---|
| Relation « est un » stable, peu profonde | héritage simple |
| Comportement transverse réutilisable (sérialisation, logs, affichage) | mixin |
| Relation « a un », comportement interchangeable | composition |
| Hiérarchie qui dépasse 3 niveaux, ou qui « hésite » entre plusieurs parents | revoir le modèle, souvent vers la composition |

---

## 4. Classes abstraites, protocoles et généricité

Python ne possède nativement que des classes concrètes. Or il est souvent souhaitable de disposer de **contrats** : des spécifications que les classes doivent respecter. Python propose deux outils complémentaires.

### 4.1 Les classes abstraites avec `abc`

Le module `abc` (_Abstract Base Classes_) permet de déclarer des méthodes abstraites. Une classe qui en possède ne peut pas être instanciée, et ses sous-classes doivent toutes les implémenter.

```python
from abc import ABC, abstractmethod


class GameObject(ABC):
    def __init__(self, name: str, price: int) -> None:
        self.name, self.price = name, price

    @abstractmethod
    def use(self, target: str) -> str:
        """Ce que fait l'objet quand on l'utilise."""

    def sell(self) -> int:             # méthode concrète, partagée
        return self.price // 2


class Food(GameObject):
    def use(self, target: str) -> str:
        return f"{target} mange {self.name}"


# GameObject("x", 1)  # TypeError: Can't instantiate abstract class GameObject...
print(Food("pomme", 4).use("Ada"))     # Ada mange pomme
```

Une classe abstraite peut contenir du code concret (`sell`) : c'est à la fois un contrat et une base de factorisation. On peut aussi combiner `@property` et `@abstractmethod` pour imposer un attribut calculé.

> **N.B.** Le module `collections.abc` fournit des classes abstraites prêtes à l'emploi (`Iterable`, `Sequence`, `Mapping`…). En héritant de `collections.abc.Sequence` et en écrivant seulement `__getitem__` et `__len__`, vous obtenez gratuitement `__contains__`, `__iter__`, `index`, `count`…

`abc` repose sur une méta-classe, `ABCMeta` (voir partie 6).

### 4.2 Les protocoles : le _duck typing_ vérifié

Les classes abstraites imposent un **héritage** (typage _nominal_). Or Python est historiquement un langage de **_duck typing_** : _« si ça marche comme un canard et que ça cancane comme un canard, c'est un canard »_. Peu importe la classe, seul compte le fait d'avoir les bonnes méthodes.

`typing.Protocol` formalise cette idée (typage _structurel_) : c'est ce qui se rapproche le plus des **interfaces** de Java ou de Go.

```python
from typing import Protocol, runtime_checkable


@runtime_checkable
class Fighter(Protocol):
    def attack(self) -> int: ...


class Goblin:                 # n'hérite de rien
    def attack(self) -> int:
        return 3


class Tree:
    pass


def fight(f: Fighter) -> int:
    return f.attack()


print(fight(Goblin()))                   # 3
print(isinstance(Goblin(), Fighter))     # True  (grâce à @runtime_checkable)
print(isinstance(Tree(), Fighter))       # False
```

`Goblin` n'hérite pas de `Fighter`, mais un vérificateur comme `mypy` accepte `fight(Goblin())` et refuserait `fight(Tree())`. Sans `@runtime_checkable`, le protocole n'existe que pour l'analyse statique.

### 4.3 ABC ou Protocol ?

| | `ABC` | `Protocol` |
|---|---|---|
| Typage | nominal (il faut hériter) | structurel (il suffit d'avoir les méthodes) |
| Vérification | à l'instanciation | statique (`mypy`), et à l'exécution si `@runtime_checkable` |
| Code partagé | oui (méthodes concrètes) | non, en pratique |
| Cas d'usage | hiérarchie que vous maîtrisez, base commune | contrat pour du code tiers, découplage |

### 4.4 Classes génériques (Python 3.12)

Une classe générique est paramétrée par un type. Depuis Python 3.12 (PEP 695), la syntaxe est directe :

```python
class Box[T]:
    def __init__(self, content: T) -> None:
        self.content = content

    def get(self) -> T:
        return self.content


b = Box[int](42)
s = Box("épée")          # T est inféré : Box[str]
print(b.get() + 1, s.get().upper())
```

On peut contraindre le paramètre : `class Inventory[T: GameObject]` n'accepte que des sous-types de `GameObject`. Avant 3.12, on écrivait `T = TypeVar("T")` puis `class Box(Generic[T])`, syntaxe que vous croiserez encore souvent.

> Comme toutes les annotations, la généricité n'est pas vérifiée à l'exécution : `Box[int]("texte")` fonctionne. C'est `mypy` qui signalera l'erreur.

---

## 5. Introspection

L'**introspection** est la capacité d'un programme à examiner sa propre structure pendant l'exécution. Comme tout est objet en Python, ces capacités sont étendues, même s'il n'existe pas d'API unique comme la `ReflectionClass` de PHP ou le paquet `java.lang.reflect`.

### 5.1 Les attributs

```python
class A:
    kind = "demo"

    def __init__(self) -> None:
        self.x = 10

    def double(self) -> int:
        return self.x * 2


a = A()
print(vars(a))                 # {'x': 10}  (équivalent à a.__dict__)
print("kind" in dir(a))        # True : dir() inclut aussi la classe et les parents
print(getattr(a, "x"))         # 10
print(getattr(a, "y", None))   # None : valeur par défaut si absent
setattr(a, "y", 5)             # équivalent à a.y = 5
print(hasattr(a, "y"))         # True
```

`getattr`, `setattr`, `hasattr` et `delattr` prennent le **nom** de l'attribut sous forme de chaîne : ce sont les briques de base de la programmation dynamique.

### 5.2 Les méthodes

#### Avec `dir`

`dir` renvoie **tous** les noms, y compris les méthodes spéciales. Il faut donc filtrer :

```python
methods = [m for m in dir(A) if not m.startswith("__") and callable(getattr(A, m))]
print(methods)   # ['double']
```

#### Avec `inspect`

Le module `inspect` est plus riche : il renvoie des couples (nom, objet) et sait filtrer par nature.

```python
import inspect

print(inspect.getmembers(A, predicate=inspect.isfunction))
# [('__init__', <function A.__init__ ...>), ('double', <function A.double ...>)]
print(inspect.signature(A.double))   # (self) -> int
```

`inspect` permet aussi de lire le code source (`getsource`), la documentation (`getdoc`) ou la hiérarchie (`getmro`).

### 5.3 Types et hiérarchie

- `type(obj)` : la classe exacte de l'objet ;
- `isinstance(obj, Classe)` : l'objet est-il une instance de la classe **ou d'une sous-classe** ? (à préférer à `type(obj) == Classe`) ;
- `issubclass(B, A)` : `B` est-elle une sous-classe de `A` ?
- `Classe.__mro__`, `Classe.__bases__`, `Classe.__subclasses__()` : la hiérarchie ;
- `obj.__class__.__name__`, `Classe.__qualname__`, `Classe.__module__` : les noms.

---

## 6. Programmation dynamique et métaprogrammation

### 6.1 Appeler dynamiquement une fonction ou une classe

Les fonctions et les classes sont des objets : on peut les passer en argument.

```python
def f() -> int:
    return 5

def g(u) -> None:
    print(u())

g(f)   # 5
```

Si l'on ne dispose que du **nom** (une chaîne `"f"` lue dans un fichier de configuration, par exemple), on peut le résoudre dans l'espace de noms global :

```python
u = globals()["f"]
g(u)   # 5

class A:
    pass

cls = globals()["A"]
a = cls()   # <__main__.A object at 0x...>
```

Pour un nom situé dans un module, on utilise `getattr(module, "nom")`, éventuellement après `importlib.import_module("paquet.module")`. En pratique, un **dictionnaire explicite** `{"nom": Classe}` (un _registre_) est plus sûr que `globals()` : on contrôle exactement ce qui peut être instancié.

> **Sécurité** : n'utilisez jamais `eval` ou `exec` sur une chaîne venant d'un utilisateur ou d'un fichier.

### 6.2 Créer une classe avec `type`

Appelée avec un argument, `type` renvoie le type d'un objet :

```python
print(type("bonjour"))   # <class 'str'>
print(type(42))          # <class 'int'>
```

Appelée avec **trois** arguments, elle **crée** une classe :

> `type(nom, bases, espace_de_noms)`
>
> 1. le nom de la classe (chaîne) ;
> 2. le tuple des classes parentes ;
> 3. le dictionnaire des attributs et méthodes.

```python
def constructor(self, arg):
    self.constructor_arg = arg

def display(self, arg):
    print(arg)

@classmethod
def class_func(cls, arg):
    print(f"{cls.__name__} : {arg}")


G = type("G", (object,), {
    "string_attribute": "Un attribut de classe",   # attributs
    "int_attribute": 1706256,
    "__init__": constructor,                        # constructeur
    "display": display,                             # méthodes
    "class_func": class_func,
})

obj = G("argument du constructeur")
print(obj.constructor_arg, obj.int_attribute)
obj.display("Bonjour")
G.class_func("classe créée dynamiquement")
```

L'instruction `class G: ...` n'est en fait que du sucre syntaxique pour cet appel à `type`. Autrement dit, **`type` est la méta-classe par défaut** : toute classe est une instance de `type`.

```python
print(type(G), type(int), type(type))   # <class 'type'> <class 'type'> <class 'type'>
```

### 6.3 `__init_subclass__` : réagir à la création d'une sous-classe

Avant de sortir l'artillerie lourde des méta-classes, sachez que la plupart des besoins courants sont couverts par `__init_subclass__` (Python 3.6+). Cette méthode de classe est appelée **chaque fois qu'une sous-classe est définie**. Exemple : un registre automatique, très utilisé pour les _plugins_.

```python
class Monster:
    registry: dict[str, type["Monster"]] = {}

    def __init_subclass__(cls, /, key: str | None = None, **kwargs) -> None:
        super().__init_subclass__(**kwargs)
        Monster.registry[key or cls.__name__.lower()] = cls


class Goblin(Monster):
    pass

class Dragon(Monster, key="dragon_rouge"):
    pass


print(Monster.registry)
# {'goblin': <class '__main__.Goblin'>, 'dragon_rouge': <class '__main__.Dragon'>}
m = Monster.registry["dragon_rouge"]()   # instanciation par nom
```

### 6.4 Écrire sa propre méta-classe

Une **méta-classe** est la classe d'une classe. Elle hérite de `type`, et sa méthode `__new__` est appelée au moment où le corps d'une instruction `class` vient d'être exécuté. Elle peut donc inspecter, modifier ou refuser la classe en cours de création.

```python
class Meta(type):
    def __new__(mcs, name, bases, namespace):
        cls = super().__new__(mcs, name, bases, namespace)
        cls.attr = 100
        return cls


class Foo(metaclass=Meta):
    pass


print(Foo.attr)   # 100
```

Un exemple plus utile : imposer une convention de nommage à toutes les méthodes d'une hiérarchie.

```python
class SnakeCaseMeta(type):
    def __new__(mcs, name, bases, namespace):
        for attr in namespace:
            if not attr.startswith("__") and attr != attr.lower():
                raise TypeError(f"{name}.{attr} : utilisez le snake_case")
        return super().__new__(mcs, name, bases, namespace)


class Base(metaclass=SnakeCaseMeta):
    pass


class Good(Base):
    def get_color(self): ...

try:
    class Bad(Base):
        def getColor(self): ...
except TypeError as e:
    print(e)   # Bad.getColor : utilisez le snake_case
```

La méta-classe est héritée : toutes les sous-classes de `Base` sont contrôlées. C'est exactement ainsi que fonctionne `ABCMeta`, qui refuse l'instanciation tant que des méthodes abstraites subsistent, ou que les ORM comme SQLAlchemy et Django transforment des déclarations d'attributs en colonnes de base de données.

> _« Metaclasses are deeper magic than 99% of users should ever worry about. If you wonder whether you need them, you don't. »_ (Tim Peters)
>
> Par ordre de préférence : un **décorateur de classe** ou `__init_subclass__` d'abord, une méta-classe seulement si vous devez intervenir **avant** la création de la classe ou modifier son comportement en tant qu'objet.

---

## Synthèse

- Python n'impose pas l'encapsulation : `_` et `__` sont des conventions, `property` permet d'ajouter du contrôle sans casser l'interface.
- L'héritage multiple est résolu par la MRO (linéarisation C3) et `super()` coopératif ; on le réserve aux mixins.
- On préfère la **composition** (« a un ») à l'héritage (« est un ») dès que la hiérarchie se complique.
- Les contrats s'expriment avec `abc.ABC` (nominal) ou `typing.Protocol` (structurel). La généricité s'écrit `class Box[T]` en 3.12.
- Tout est objet, y compris les classes : `vars`, `getattr`, `inspect` permettent l'introspection, `type`, `__init_subclass__` et les méta-classes la métaprogrammation.

## Pour aller plus loin

- Documentation officielle : [Classes](https://docs.python.org/fr/3.12/tutorial/classes.html), [Modèle de données](https://docs.python.org/fr/3.12/reference/datamodel.html), [`abc`](https://docs.python.org/fr/3.12/library/abc.html), [`inspect`](https://docs.python.org/fr/3.12/library/inspect.html)
- [The Python 2.3 Method Resolution Order](https://docs.python.org/3/howto/mro.html), par Michele Simionato
- [PEP 544 – Protocols](https://peps.python.org/pep-0544/) et [PEP 695 – Type Parameter Syntax](https://peps.python.org/pep-0695/)
- [Python Metaclasses](https://realpython.com/python-metaclasses/), Real Python
- Luciano Ramalho, _Fluent Python_, 2ᵉ éd., O'Reilly, 2022 (parties III et V)
