# Structures de données : constantes, tuples nommés et _dataclasses_

> **Public** : M2 Data/IA · **Version** : Python 3.12 · **Durée** : environ 1 h
> **Prérequis** : syntaxe de base, listes/dictionnaires, notions de classes.

## Objectifs

À l'issue de cette séance, vous saurez :

1. distinguer les structures **mutables** et **immutables**, et éviter les pièges qui en découlent ;
2. déclarer des **constantes** en Python, en connaissant les limites de chaque technique ;
3. utiliser les **tuples nommés** (`namedtuple`, `typing.NamedTuple`) et les **énumérations** (`Enum`) ;
4. concevoir des **_dataclasses_** complètes : valeurs par défaut, validation, ordre, immutabilité, `slots` ;
5. **choisir** la structure adaptée à un besoin donné.

| Partie | Thème | Durée indicative |
|---|---|---|
| 1 | Rappels : mutabilité des structures natives | 10 min |
| 2 | Les constantes | 15 min |
| 3 | Tuples nommés et énumérations | 10 min |
| 4 | Les _dataclasses_ | 20 min |
| 5 | Choisir sa structure | 5 min |

---

## 1. Rappels : mutabilité des structures natives

Python fournit quatre structures de données natives, qui se distinguent par leur **mutabilité** (peut-on modifier l'objet après sa création ?) et par leur **ordre**.

| Structure | Littéral | Mutable | Ordonnée | Éléments hachables requis |
|---|---|---|---|---|
| `list` | `[1, 2, 3]` | oui | oui | non |
| `tuple` | `(1, 2, 3)` | **non** | oui | non |
| `dict` | `{"a": 1}` | oui | oui (ordre d'insertion, depuis 3.7) | clés seulement |
| `set` | `{1, 2, 3}` | oui | non | oui |
| `frozenset` | `frozenset({1, 2})` | **non** | non | oui |

Les types scalaires (`int`, `float`, `str`, `bytes`, `bool`, `None`) sont tous immutables.

### Variables et références

En Python, une variable est une **étiquette** posée sur un objet, pas une boîte qui contient une valeur. Deux variables peuvent désigner le même objet :

```python
a = [1, 2, 3]
b = a          # b et a désignent LE MÊME objet
b.append(4)
print(a)       # [1, 2, 3, 4]
print(a is b)  # True
```

Avec un objet immutable, le problème ne se pose pas : toute « modification » crée en réalité un nouvel objet.

```python
t = (1, 2, 3)
u = t
u += (4,)      # crée un nouveau tuple
print(t)       # (1, 2, 3)
print(t is u)  # False
```

### Le piège des valeurs par défaut mutables

Les valeurs par défaut d'une fonction sont évaluées **une seule fois**, à la définition de la fonction. Une liste par défaut est donc partagée entre tous les appels :

```python
def ajouter(element, panier=[]):      # ⚠️ à ne pas faire
    panier.append(element)
    return panier

print(ajouter("pomme"))   # ['pomme']
print(ajouter("poire"))   # ['pomme', 'poire']  ← surprise !
```

La forme idiomatique utilise `None` comme sentinelle :

```python
def ajouter(element, panier=None):
    if panier is None:
        panier = []
    panier.append(element)
    return panier
```

Nous retrouverons ce problème avec les _dataclasses_, qui le règlent avec `field(default_factory=...)`.

### Un tuple n'est immutable qu'en surface

Un tuple ne peut pas changer de composition, mais ses éléments, eux, peuvent être mutables :

```python
t = ([1, 2], "a")
t[0].append(3)   # autorisé : on modifie la liste, pas le tuple
print(t)         # ([1, 2, 3], 'a')
t[0] = [9]       # TypeError: 'tuple' object does not support item assignment
```

On parle d'**immutabilité superficielle** (_shallow_). Un tuple contenant une liste n'est d'ailleurs pas hachable, et ne peut donc pas servir de clé de dictionnaire.

---

## 2. Les constantes

### 2.1 Une affaire de convention

Python ne définit pas directement la notion de constante : d'une manière générale, tous les symboles sont des variables.

> Rappelons qu'en programmation fonctionnelle, il ne devrait exister _que des variables immutables_, ou des mécanismes permettant de protéger les variables lorsque les valeurs changent (comme en Rust, avec `let` et `let mut`).

Les soi-disant constantes des programmes Python sont donc purement **conventionnelles**, comme les propriétés « privées » des classes préfixées par `_`. On les écrit en majuscules (PEP 8) pour _prévenir_ le lecteur qu'il ne doit pas modifier la valeur, mais rien ne l'en empêche.

```python
MAX_SPEED = 300
DEFAULT_COLOR = "\033[1;34m"
API_TOKEN = "593086396372"
ALLOWED_BUILTINS = ("sum", "max", "min", "abs")   # tuple plutôt que liste !

MAX_SPEED = 400   # aucune erreur à l'exécution
```

Bonne pratique : regrouper les constantes d'un projet dans un module dédié (`config.py`, `constants.py`) et les importer explicitement (`from constants import MAX_SPEED`).

### 2.2 `typing.Final` : une constante vérifiée statiquement

Depuis Python 3.8, l'annotation `Final` indique qu'un nom ne doit pas être réaffecté. Comme toutes les annotations, elle n'a **aucun effet à l'exécution**, mais un vérificateur de types comme `mypy` ou `pyright` signalera l'erreur.

```python
from typing import Final

MAX_SPEED: Final = 300
RATE: Final[float] = 0.2

MAX_SPEED = 400   # Python l'accepte, mais mypy signale :
                  # error: Cannot assign to final name "MAX_SPEED"
```

C'est aujourd'hui la solution recommandée pour les constantes de module, à condition d'intégrer un vérificateur de types dans la chaîne de développement (éditeur, CI).

### 2.3 Créer des constantes « strictes »

Pour obtenir une protection réelle à l'exécution, il faut recourir à des structures de données plus élaborées. Toutes les techniques ci-dessous regroupent les constantes dans un **espace de noms** (_namespace_).

#### Les tuples nommés

Les tuples sont par nature immutables. En utilisant leur variante nommée, on peut créer un ensemble de constantes accessibles par leur nom :

```python
from collections import namedtuple

ConstantsNamespace = namedtuple("ConstantsNamespace", ["PI", "EULER_NUMBER"])
constants = ConstantsNamespace(3.141592653589793, 2.718281828459045)

print(constants.PI)            # 3.141592653589793
constants.PI = 3.14            # AttributeError: can't set attribute
```

#### Les _dataclasses_ gelées

Les _dataclasses_ (voir partie 4) admettent une option `frozen` qui rend leurs attributs non réaffectables :

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class ConstantsNamespace:
    PI: float = 3.141592653589793
    EULER_NUMBER: float = 2.718281828459045

constants = ConstantsNamespace()
print(constants.PI)            # 3.141592653589793
constants.PI = 3.14            # dataclasses.FrozenInstanceError: cannot assign to field 'PI'
```

> ⚠️ Sans annotation de type (`PI = 3.14…` au lieu de `PI: float = 3.14…`), l'attribut n'est pas un _champ_ de la dataclass mais un simple attribut de classe. L'instance reste protégée, mais `ConstantsNamespace.PI = 3` modifie la classe sans erreur.

#### La méthode magique `__setattr__`

Les classes disposent de méthodes « magiques » (_dunder methods_), qui ouvrent sur une forme de méta-programmation. `__setattr__` est appelée à chaque tentative d'affectation d'un attribut sur une instance ; il suffit donc de lever une exception :

```python
class ConstantsNamespace:
    PI = 3.141592653589793
    EULER_NUMBER = 2.718281828459045

    def __setattr__(self, name, value):
        raise AttributeError(f"can't reassign constant '{name}'")

constants = ConstantsNamespace()
constants.PI = 3.14   # AttributeError: can't reassign constant 'PI'
```

#### Le décorateur `@property`

`@property` transforme une méthode en attribut, vu de l'extérieur. Pour pouvoir affecter une valeur, il faut définir explicitement un mutateur (`@PI.setter`). En son absence, l'attribut est en lecture seule :

```python
class ConstantsNamespace:
    @property
    def PI(self):
        return 3.141592653589793

    @property
    def EULER_NUMBER(self):
        return 2.718281828459045

constants = ConstantsNamespace()
constants.PI = 3.14   # AttributeError: property 'PI' of 'ConstantsNamespace' object has no setter
```

#### L'attribut spécial `__slots__`

Par défaut, chaque instance stocke ses attributs dans un dictionnaire, `__dict__`. Déclarer `__slots__` remplace ce dictionnaire par un ensemble fixe d'emplacements : il devient impossible d'ajouter dynamiquement des attributs. Avec un `__slots__` vide, l'instance ne peut plus rien stocker, et les attributs de classe deviennent en lecture seule depuis l'instance :

```python
class ConstantsNamespace:
    __slots__ = ()
    PI = 3.141592653589793
    EULER_NUMBER = 2.718281828459045

constants = ConstantsNamespace()
constants.PI = 3.14   # AttributeError: 'ConstantsNamespace' object attribute 'PI' is read-only
```

#### Un dictionnaire en lecture seule : `MappingProxyType`

Pour une table de constantes indexée par des clés, le module `types` fournit une vue en lecture seule d'un dictionnaire :

```python
from types import MappingProxyType

HTTP_CODES = MappingProxyType({200: "OK", 404: "Not Found", 500: "Server Error"})
print(HTTP_CODES[404])        # Not Found
HTTP_CODES[418] = "Teapot"    # TypeError: 'mappingproxy' object does not support item assignment
```

### 2.4 Limites communes

Aucune de ces techniques n'est inviolable. Toutes protègent l'**instance**, mais :

- le nom lui-même peut être réaffecté (`constants = autre_chose`) ;
- la **classe** reste généralement modifiable (`ConstantsNamespace.PI = 3`) ;
- `object.__setattr__(constants, "PI", 3)` contourne `frozen` et `__setattr__`.

Python repose sur le principe « _we are all consenting adults here_ » : ces mécanismes servent à **éviter les erreurs**, pas à empêcher un développeur déterminé.

| Technique | Protection à l'exécution | Vérification statique | Usage typique |
|---|---|---|---|
| Majuscules (convention) | non | non | constantes de module simples |
| `typing.Final` | non | **oui** | constantes de module (recommandé) |
| `namedtuple` / `NamedTuple` | oui | oui | petit groupe de valeurs liées |
| `@dataclass(frozen=True)` | oui | oui | configuration structurée |
| `__setattr__` / `@property` / `__slots__` | oui | partielle | cas particuliers, pédagogie |
| `MappingProxyType` | oui | partielle | table de correspondance |
| `Enum` (ci-dessous) | **oui** | oui | ensemble fini de valeurs symboliques |

---

## 3. Tuples nommés et énumérations

### 3.1 `collections.namedtuple`

Un tuple nommé est un tuple dont les éléments sont aussi accessibles par un nom. Il conserve toutes les propriétés du tuple : immutabilité, déballage (_unpacking_), indexation, faible empreinte mémoire.

```python
from collections import namedtuple

Point = namedtuple("Point", ["x", "y"])
p = Point(3, 4)

print(p.x, p[1])     # 3 4
x, y = p             # déballage
print(p)             # Point(x=3, y=4)
print(p._asdict())   # {'x': 3, 'y': 4}
q = p._replace(x=0)  # nouvelle instance : Point(x=0, y=4)
```

### 3.2 `typing.NamedTuple` : la version typée

`typing.NamedTuple` offre la même chose avec une syntaxe de classe, des annotations de type, des valeurs par défaut et la possibilité d'ajouter des méthodes. C'est la forme à privilégier dans du code moderne.

```python
from typing import NamedTuple
from math import hypot

class Point(NamedTuple):
    x: float
    y: float = 0.0

    def norme(self) -> float:
        return hypot(self.x, self.y)

p = Point(3, 4)
print(p.norme())     # 5.0
print(Point(1))      # Point(x=1, y=0.0)
```

Un tuple nommé **reste un tuple** : `Point(1, 2) == (1, 2)` vaut `True`, ce qui peut surprendre. Si vous voulez un vrai type distinct, préférez une _dataclass_.

### 3.3 Les énumérations : `enum.Enum`

Quand une variable ne peut prendre qu'un **ensemble fini de valeurs** (jours, statuts, catégories, couleurs…), une énumération est la structure idéale. Ses membres sont de véritables constantes : ils ne peuvent être ni réaffectés, ni ajoutés après coup.

```python
from enum import Enum, auto

class Statut(Enum):
    BROUILLON = auto()
    PUBLIE = auto()
    ARCHIVE = auto()

s = Statut.PUBLIE
print(s)              # Statut.PUBLIE
print(s.name, s.value)  # PUBLIE 2
print(Statut["ARCHIVE"], Statut(1))   # accès par nom ou par valeur
print(list(Statut))   # itération sur tous les membres

Statut.PUBLIE = 5     # AttributeError: cannot reassign member 'PUBLIE'
```

Variantes utiles :

- `IntEnum`, `StrEnum` (3.11+) : les membres se comportent aussi comme des `int` ou des `str`, pratique pour la sérialisation (JSON, bases de données) ;
- `Flag` : membres combinables avec `|` (permissions, options).

```python
from enum import StrEnum

class Split(StrEnum):
    TRAIN = "train"
    VALID = "valid"
    TEST = "test"

print(Split.TRAIN == "train")   # True
```

Depuis Python 3.10, les énumérations se marient très bien avec le filtrage par motif :

```python
def label(s: Statut) -> str:
    match s:
        case Statut.BROUILLON:
            return "en cours de rédaction"
        case Statut.PUBLIE:
            return "en ligne"
        case Statut.ARCHIVE:
            return "hors ligne"
```

---

## 4. Les _dataclasses_

### 4.1 Introduction

Python 3.7 a introduit la notion de _dataclass_ (« classe de données »), dont le rôle est, comme son nom l'indique, de contenir des données. Il n'y a cependant pas de restriction sur ce que peuvent faire ces classes.

C'est l'une des (nombreuses) manières de structurer des données en Python, aux côtés de `typing.NamedTuple`, `typing.TypedDict` ou de bibliothèques tierces comme `attrs` et `pydantic`. Son grand intérêt est d'être dans la bibliothèque standard et d'éliminer le code répétitif (_boilerplate_).

### 4.2 Création d'une classe

Une _dataclass_ se caractérise :

1. par le décorateur `@dataclass` ;
2. par la déclaration de ses champs avec des **annotations de type**.

```python
from dataclasses import dataclass

@dataclass
class Position:
    name: str
    lon: float
    lat: float
```

La notation `nom: type` s'appelle « _annotation de variable_ » (Python 3.6, PEP 526). Comme partout en Python, elle est **consultative** : elle sert aux analyseurs statiques comme `mypy`, mais n'est pas vérifiée à l'exécution. `Position("Oslo", "dix", None)` ne lève aucune erreur.

Pour le reste, une _dataclass_ est une classe comme les autres, si ce n'est que plusieurs méthodes magiques sont générées automatiquement :

| Méthode générée | Rôle | Option du décorateur |
|---|---|---|
| `__init__` | constructeur avec un paramètre par champ | `init=True` (défaut) |
| `__repr__` | représentation lisible : `Position(name='Oslo', lon=10.8, lat=59.9)` | `repr=True` (défaut) |
| `__eq__` | égalité champ par champ | `eq=True` (défaut) |
| `__lt__`, `__le__`, `__gt__`, `__ge__` | comparaisons | `order=False` (défaut) |
| `__hash__` | hachage (si `frozen=True` et `eq=True`) | `frozen`, `unsafe_hash` |
| `__setattr__`, `__delattr__` | interdiction de modification | `frozen=False` (défaut) |

À titre de comparaison, voici ce qu'il faudrait écrire à la main pour une classe équivalente sans le décorateur :

```python
class Position:
    def __init__(self, name: str, lon: float, lat: float):
        self.name = name
        self.lon = lon
        self.lat = lat

    def __repr__(self):
        return f"Position(name={self.name!r}, lon={self.lon!r}, lat={self.lat!r})"

    def __eq__(self, other):
        if other.__class__ is not self.__class__:
            return NotImplemented
        return (self.name, self.lon, self.lat) == (other.name, other.lon, other.lat)
```

Toutes ces méthodes peuvent néanmoins être redéfinies si besoin.

### 4.3 Méthodes

Rien n'empêche d'ajouter des méthodes, exactement comme dans une classe ordinaire. Ajoutons une méthode qui calcule la distance entre deux points du globe (formule de haversine) :

```python
from dataclasses import dataclass
from math import asin, cos, radians, sin, sqrt

@dataclass
class Position:
    name: str
    lon: float
    lat: float

    def distance_to(self, other: "Position") -> float:
        r = 6371  # rayon de la Terre en kilomètres
        lam_1, lam_2 = radians(self.lon), radians(other.lon)
        phi_1, phi_2 = radians(self.lat), radians(other.lat)
        h = (sin((phi_2 - phi_1) / 2) ** 2
             + cos(phi_1) * cos(phi_2) * sin((lam_2 - lam_1) / 2) ** 2)
        return 2 * r * asin(sqrt(h))

oslo = Position("Oslo", 10.8, 59.9)
vancouver = Position("Vancouver", -123.1, 49.3)
print(f"{oslo.distance_to(vancouver):.0f} km")   # 7182 km
```

On peut aussi ajouter des **constructeurs alternatifs** avec `@classmethod`, très utiles pour construire des objets à partir de données brutes (ligne CSV, dictionnaire JSON…) :

```python
    @classmethod
    def from_dict(cls, data: dict) -> "Position":
        return cls(data["name"], float(data["lon"]), float(data["lat"]))
```

### 4.4 Valeurs par défaut et spécifieur `field`

Les champs admettent des valeurs par défaut, avec la même contrainte que les paramètres de fonction : **les champs sans valeur par défaut doivent précéder ceux qui en ont une**.

```python
@dataclass
class Position:
    name: str
    lon: float = 0.0
    lat: float = 0.0
```

Pour aller plus loin, on utilise la fonction `field`, qui accepte les options suivantes :

- `default` : une valeur par défaut (immutable) ;
- `default_factory` : une **fonction sans argument** appelée pour produire la valeur par défaut, indispensable pour les valeurs **mutables** ;
- `init` : le champ est-il un paramètre du constructeur ? ;
- `repr` : le champ apparaît-il dans `__repr__` ? ;
- `compare` : le champ est-il utilisé pour `__eq__` et les comparaisons ? ;
- `hash` : le champ est-il utilisé pour calculer le _hash_ ? ;
- `kw_only` : le champ doit-il être passé par mot-clé ? (3.10+) ;
- `metadata` : un dictionnaire d'informations libres sur le champ (unité, description…), ignoré par Python mais exploitable par vos outils.

```python
from dataclasses import dataclass, field, fields

@dataclass
class Position:
    name: str
    lon: float = field(default=0.0, metadata={"unit": "degrees"})
    lat: float = field(default=0.0, metadata={"unit": "degrees"})

for f in fields(Position):
    print(f.name, f.metadata.get("unit"))
```

#### Le cas des valeurs mutables

Comme pour les fonctions (partie 1), une liste par défaut serait partagée entre toutes les instances. Les _dataclasses_ l'interdisent purement et simplement :

```python
@dataclass
class Trajet:
    etapes: list[Position] = []   # ValueError: mutable default <class 'list'> for field etapes is not allowed: use default_factory
```

La solution est `default_factory` :

```python
@dataclass
class Trajet:
    nom: str
    etapes: list[Position] = field(default_factory=list)

    def longueur(self) -> float:
        return sum(a.distance_to(b) for a, b in zip(self.etapes, self.etapes[1:]))
```

### 4.5 Initialisation complémentaire : `__post_init__`

Le `__init__` généré se contente d'affecter les champs. Pour **valider** les données ou **calculer** des champs dérivés, on définit `__post_init__`, appelée automatiquement à la fin de `__init__` :

```python
@dataclass
class Position:
    name: str
    lon: float
    lat: float

    def __post_init__(self):
        if not -180 <= self.lon <= 180:
            raise ValueError(f"longitude invalide : {self.lon}")
        if not -90 <= self.lat <= 90:
            raise ValueError(f"latitude invalide : {self.lat}")
```

C'est là que l'on compense l'absence de vérification des types à l'exécution, pour les contraintes qui comptent vraiment.

### 4.6 Comparaison et ordre

Par défaut, une _dataclass_ sait tester l'égalité (`==`), mais pas comparer (`<`). L'option `order=True` génère les méthodes de comparaison : les objets sont alors comparés **comme des tuples de leurs champs, dans l'ordre de déclaration**.

```python
@dataclass(order=True)
class Version:
    major: int
    minor: int
    patch: int

print(Version(1, 10, 0) > Version(1, 9, 3))   # True
print(sorted([Version(2, 0, 0), Version(1, 4, 2)]))
```

Si l'ordre naturel ne correspond pas à l'ordre des champs, on ajoute un champ technique, en tête, qui sert de clé de tri. On le calcule dans `__post_init__` et on l'exclut du constructeur et de l'affichage. Exemple avec les cartes d'un jeu traditionnel :

```python
from dataclasses import dataclass, field

RANKS = "2 3 4 5 6 7 8 9 10 J Q K A".split()
SUITS = "♣ ♢ ♡ ♠".split()

@dataclass(order=True)
class PlayingCard:
    sort_index: int = field(init=False, repr=False)
    rank: str
    suit: str

    def __post_init__(self):
        self.sort_index = RANKS.index(self.rank) * len(SUITS) + SUITS.index(self.suit)

    def __str__(self):
        return f"{self.suit}{self.rank}"

cartes = [PlayingCard("Q", "♡"), PlayingCard("2", "♠"), PlayingCard("Q", "♣")]
print([str(c) for c in sorted(cartes)])   # ['♠2', '♣Q', '♡Q']
```

> Alternative souvent plus simple : garder `order=False` et trier avec une clé explicite, par exemple `sorted(cartes, key=lambda c: RANKS.index(c.rank))`.

### 4.7 Immutabilité : `frozen=True`

L'option `frozen=True` rend les instances non modifiables : toute affectation lève `FrozenInstanceError`. Les valeurs se comportent donc comme des constantes.

```python
from dataclasses import dataclass, field, replace

@dataclass(frozen=True)
class Position:
    name: str
    lon: float = field(default=0.0, metadata={"unit": "degrees"})
    lat: float = field(default=0.0, metadata={"unit": "degrees"})

oslo = Position("Oslo", 10.8, 59.9)
oslo.lon = 10.85                 # FrozenInstanceError: cannot assign to field 'lon'

oslo_2 = replace(oslo, lon=10.85)   # on crée une copie modifiée
```

Avantages d'un objet gelé :

- il est **hachable** : on peut le mettre dans un `set` ou l'utiliser comme clé de `dict` ;
- il peut être partagé sans risque (entre fonctions, threads…) ;
- il rend le code plus prévisible, dans l'esprit de la programmation fonctionnelle.

Deux points d'attention :

- l'immutabilité est **superficielle** : un champ `list` reste modifiable de l'intérieur. Préférez `tuple` ou `frozenset` pour les champs d'une classe gelée ;
- dans `__post_init__`, l'affectation directe est interdite ; il faut passer par `object.__setattr__(self, "champ", valeur)`.

### 4.8 Options modernes (Python 3.10+)

```python
@dataclass(slots=True, kw_only=True)
class Mesure:
    capteur: str
    valeur: float
    unite: str = "°C"

m = Mesure(capteur="T1", valeur=21.5)   # arguments par mot-clé obligatoires
m.valuer = 3                            # AttributeError (faute de frappe détectée !)
```

- `slots=True` génère un `__slots__` : instances **plus légères** en mémoire, accès aux attributs un peu plus rapide, et impossibilité de créer un attribut par erreur. Très utile quand on manipule des millions d'objets ;
- `kw_only=True` impose le passage des arguments par mot-clé, ce qui rend les appels plus lisibles et lève la contrainte d'ordre entre champs avec et sans valeur par défaut. Le pseudo-champ `_: KW_ONLY` permet de ne l'appliquer qu'aux champs qui suivent.

### 4.9 Fonctions utilitaires du module `dataclasses`

| Fonction | Rôle |
|---|---|
| `asdict(obj)` | convertit récursivement en `dict` (pratique pour JSON) |
| `astuple(obj)` | convertit récursivement en `tuple` |
| `replace(obj, **changes)` | copie avec certains champs modifiés |
| `fields(cls_or_obj)` | liste des champs (nom, type, métadonnées…) |
| `is_dataclass(obj)` | teste si l'objet ou la classe est une _dataclass_ |

```python
import json
from dataclasses import asdict

print(json.dumps(asdict(oslo)))
# {"name": "Oslo", "lon": 10.8, "lat": 59.9}
```

L'opération inverse (désérialisation) se fait simplement par déballage : `Position(**data)`.

### 4.10 Héritage

Une _dataclass_ peut hériter d'une autre : les champs du parent sont placés avant ceux de l'enfant.

```python
@dataclass
class Ville(Position):
    population: int = 0
```

Attention : si le parent a des champs avec valeur par défaut, l'enfant ne peut pas ajouter de champ sans valeur par défaut (sauf avec `kw_only=True`). Comme souvent, la **composition** (un champ de type `Position`) est une alternative plus souple à l'héritage.

---

## 5. Choisir sa structure

| Besoin | Structure conseillée |
|---|---|
| Données hétérogènes, schéma variable (JSON brut) | `dict` |
| Typer un `dict` existant sans le convertir | `typing.TypedDict` |
| Petit enregistrement immutable, léger, déballable | `typing.NamedTuple` |
| Ensemble fini de valeurs symboliques | `enum.Enum` / `StrEnum` |
| Objet métier avec comportement, valeurs par défaut, validation | `@dataclass` |
| Valeur immutable, hachable, partageable | `@dataclass(frozen=True)` |
| Très grand nombre d'instances | `@dataclass(slots=True)` |
| Validation stricte des types à l'exécution (API, configuration) | `pydantic` (bibliothèque tierce) |
| Données tabulaires volumineuses | `pandas` / `polars` / `numpy` |

En science des données, un réflexe sain consiste à **typer les frontières** du programme : on convertit les données brutes (CSV, JSON, réponses d'API) en _dataclasses_ validées dès leur lecture, puis on manipule des objets fiables dans le reste du code. Pour l'analyse de masse, on repasse ensuite à un `DataFrame`.

---

## À retenir

- En Python, une variable est une étiquette sur un objet ; la **mutabilité** de cet objet conditionne les effets de bord.
- Les constantes sont **conventionnelles** (majuscules) ; `typing.Final` ajoute une vérification statique ; `Enum`, `NamedTuple` et les _dataclasses_ gelées offrent une protection à l'exécution.
- Une _dataclass_ génère `__init__`, `__repr__` et `__eq__` à partir des annotations ; `field(default_factory=...)` gère les valeurs mutables ; `__post_init__` valide et calcule.
- `order=True`, `frozen=True`, `slots=True` et `kw_only=True` adaptent la classe au besoin.

## Ressources

- [Documentation officielle : `dataclasses`](https://docs.python.org/fr/3.12/library/dataclasses.html)
- [Documentation officielle : `enum`](https://docs.python.org/fr/3.12/library/enum.html) et le [guide pratique des énumérations](https://docs.python.org/fr/3.12/howto/enum.html)
- [Documentation officielle : `typing.NamedTuple` et `typing.Final`](https://docs.python.org/fr/3.12/library/typing.html)
- [Real Python : Python Constants](https://realpython.com/python-constants/)
- [Real Python : Data Classes in Python](https://realpython.com/python-data-classes/)
- PEP 557 (_Data Classes_), PEP 591 (_Final_), PEP 435 (_Enum_)
