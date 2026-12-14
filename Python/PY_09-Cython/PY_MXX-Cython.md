# Accélérer Python avec Cython

> **Public** : M2 Data/IA — **Version de Python** : 3.12 — **Version de Cython** : 3.x — **Durée** : environ 1 h
>
> **Prérequis** : fonctions, classes, NumPy (tableaux, `dtype`, *broadcasting*), notions de base sur le GIL et les threads.

## Objectifs

À la fin de cette séance, vous saurez :

1. expliquer **pourquoi** une boucle Python pure est lente et ce que Cython change ;
2. compiler du code Cython dans Jupyter (`%%cython`) et dans un projet (`cythonize`, `setup.py`) ;
3. ajouter des **types statiques** et lire le rapport d'annotation (`-a`) pour repérer les interactions coûteuses avec l'interpréteur ;
4. distinguer `def`, `cdef` et `cpdef`, et connaître les pièges du typage C (débordement, division, exceptions) ;
5. manipuler des tableaux NumPy à vitesse C grâce aux **memoryviews typées** et aux directives de compilation ;
6. appeler des fonctions de la bibliothèque C et écrire des **classes d'extension** (`cdef class`) ;
7. **relâcher le GIL** (`nogil`) pour paralléliser un calcul avec des threads ou `prange` ;
8. situer Cython parmi les alternatives (NumPy vectorisé, Numba, mypyc, Rust/PyO3).

## Plan

1. Pourquoi Python est lent, et ce que fait Cython (5 min)
2. Mise en route : compiler du Cython (10 min)
3. Le typage statique (15 min)
4. Le mode « Python pur » (5 min)
5. Tableaux NumPy et memoryviews (10 min)
6. Appeler du C et écrire des classes d'extension (5 min)
7. Relâcher le GIL : `nogil` et `prange` (5 min)
8. Méthode et alternatives (5 min)

---

## 1. Pourquoi Python est lent, et ce que fait Cython

### 1.1 Le coût du dynamisme

Considérons une fonction très simple :

```python
def somme_carres(n):
    total = 0
    for i in range(n):
        total += i * i
    return total
```

En C, cette boucle se traduit par quelques instructions machine par itération.
En CPython, chaque itération demande beaucoup plus de travail :

- `i` et `total` sont des **objets** `int` alloués sur le tas, avec un compteur de références ;
- `i * i` doit d'abord **trouver le type** de `i`, puis chercher la méthode de multiplication correspondante, puis **allouer** un nouvel objet pour le résultat ;
- les entiers Python sont de précision arbitraire : l'addition doit vérifier s'il faut agrandir la représentation ;
- l'interpréteur exécute des *bytecodes* un par un, dans une grande boucle de dispatch.

Aucune de ces étapes n'est coûteuse isolément, mais leur accumulation rend une boucle numérique pure **50 à 100 fois plus lente** que son équivalent C.

> **À retenir** : la lenteur ne vient pas de la « compilation » ou de « l'interprétation » au sens strict,
> mais du **typage dynamique** et des **objets boîtes** (*boxed*) que l'interpréteur manipule à chaque opération.

### 1.2 Ce que fait Cython

[Cython](https://cython.org) est à la fois :

- un **langage**, sur-ensemble de Python, qui permet de déclarer des types C (`int`, `double`, pointeurs, structures…) ;
- un **compilateur** qui traduit un fichier `.pyx` (ou `.py`) en un fichier C, lui-même compilé en **module d'extension** (`.so` sous Linux/macOS, `.pyd` sous Windows) que l'on importe comme n'importe quel module Python.

```text
module.pyx ──cython──▶ module.c ──compilateur C──▶ module.cpython-312-darwin.so ──import──▶ Python
```

Sans aucune annotation de type, Cython produit du C qui appelle l'API C de CPython à chaque opération : on supprime la boucle de dispatch du *bytecode*, mais le gain est faible, voire nul face à l'interpréteur de Python 3.12, lui-même très optimisé.
Le vrai gain apparaît quand on **déclare les types** : Cython peut alors générer du C « pur », sans aucun appel à l'interpréteur dans la boucle critique.

Cython est mûr et très utilisé : une grande partie de **scikit-learn**, **pandas**, **SciPy**, **lxml**, **spaCy** ou **uvloop** est écrite en Cython.
La version 3.0 (2023) a modernisé le langage (`language_level=3` par défaut, meilleure prise en charge des annotations Python) ; la version 3.1 (2025) prend en charge le CPython **sans GIL** (*free-threaded*, PEP 703).

---

## 2. Mise en route : compiler du Cython

### 2.1 Installation

```bash
pip install cython setuptools
```

`setuptools` est nécessaire pour compiler depuis Python 3.12, qui a supprimé le module `distutils` de la bibliothèque standard.

Il faut aussi un **compilateur C** :

| Système | Compilateur |
|---|---|
| macOS | Outils en ligne de commande Xcode : `xcode-select --install` (fournit `clang`) |
| Linux | `gcc` (paquet `build-essential` sous Debian/Ubuntu) |
| Windows | *Microsoft C++ Build Tools* (Visual Studio) |

### 2.2 Dans Jupyter : la commande magique `%%cython`

C'est la façon la plus rapide d'expérimenter :

```python
%load_ext Cython
```

```cython
%%cython
def somme_carres_cy(int n):
    cdef long long total = 0
    cdef int i
    for i in range(n):
        total += i * i
    return total
```

La cellule est compilée à la volée, et `somme_carres_cy` devient disponible dans le noyau.
Options utiles de `%%cython` :

| Option | Effet |
|---|---|
| `-a` / `--annotate` | Affiche le code annoté (voir § 3.5). |
| `--compile-args=-O3` | Passe des options au compilateur C. |
| `--link-args=...` | Passe des options à l'éditeur de liens. |
| `-f` / `--force` | Force la recompilation. |
| `--cplus` | Compile en C++ au lieu de C. |

> **Attention** : chaque cellule `%%cython` est un **module séparé**. Une fonction `cdef` définie dans une cellule
> n'est pas visible depuis une autre cellule `%%cython` ; regroupez dans une même cellule les fonctions qui s'appellent entre elles.

### 2.3 Dans un projet : `cythonize` et `setup.py`

Pour un vrai projet, on place le code dans un fichier `.pyx` :

```text
mon_projet/
├── pyproject.toml
├── setup.py
└── src/
    └── calcul/
        ├── __init__.py
        └── noyau.pyx
```

```python
# setup.py
from setuptools import Extension, setup
from Cython.Build import cythonize
import numpy as np

extensions = [
    Extension(
        "calcul.noyau",
        ["src/calcul/noyau.pyx"],
        include_dirs=[np.get_include()],          # si l'on utilise l'API C de NumPy
    )
]

setup(
    ext_modules=cythonize(extensions, compiler_directives={"language_level": 3}, annotate=True),
)
```

```toml
# pyproject.toml
[build-system]
requires = ["setuptools>=68", "cython>=3.0", "numpy"]
build-backend = "setuptools.build_meta"

[project]
name = "calcul"
version = "0.1.0"
dependencies = ["numpy"]
```

On compile alors avec `pip install -e .` (ou `python setup.py build_ext --inplace` pour un test rapide).
Les gros projets (SciPy, scikit-learn, pandas) utilisent désormais **Meson** (`meson-python`), qui gère nativement Cython.

Pour un essai ponctuel en ligne de commande :

```bash
cythonize -i -a noyau.pyx      # compile sur place (-i) et produit noyau.html (-a)
```

Enfin, le module `pyximport` permet d'importer directement un `.pyx` qui sera compilé au premier `import` ; pratique pour un script, à éviter pour du code distribué.

```python
import pyximport
pyximport.install()
import noyau          # compile noyau.pyx si nécessaire
```

---

## 3. Le typage statique

### 3.1 Déclarer des variables : `cdef`

Le mot-clé `cdef` déclare une variable C locale :

```cython
cdef int i, n = 10
cdef double x = 0.5
cdef long long grand
cdef bint drapeau = True     # booléen C
cdef list l = []             # un objet Python de type list (vérifié)
cdef object o                # un objet Python quelconque
```

Correspondance entre types Python et types C les plus courants :

| Type Cython | Type C | Remarque |
|---|---|---|
| `int`, `long`, `long long` | entiers signés 32/64 bits | **débordement silencieux** (§ 3.3) |
| `Py_ssize_t` | entier signé de la taille d'un pointeur | à utiliser pour les **indices** |
| `float`, `double` | flottants 32/64 bits | `double` ≡ `float` Python |
| `bint` | `int` C interprété comme booléen | converti en `True`/`False` |
| `char*` | chaîne C | conversion depuis/vers `bytes` |
| `list`, `dict`, `tuple`, `str`… | objets Python typés | accès plus rapides à certaines méthodes |

Les arguments d'une fonction se typent directement dans la signature : `def f(int n, double x):`.
À l'appel depuis Python, Cython **convertit** les arguments (et lève `TypeError` / `OverflowError` si c'est impossible).

### 3.2 Trois sortes de fonctions : `def`, `cdef`, `cpdef`

| Déclaration | Appelable depuis Python | Appelable depuis Cython | Coût d'appel |
|---|---|---|---|
| `def f(...)` | oui | oui (via l'API Python) | élevé (objets Python) |
| `cdef double f(...)` | **non** | oui | quasi nul (appel C) |
| `cpdef double f(...)` | oui | oui (appel C) | faible côté Cython |

```cython
cdef inline double carre(double x) noexcept:
    return x * x

cpdef double norme(double x, double y):
    return (carre(x) + carre(y)) ** 0.5

def norme_py(x, y):          # version Python, pour comparaison
    return (x * x + y * y) ** 0.5
```

- On réserve `cdef` aux **petites fonctions internes** appelées dans des boucles critiques ; `inline` suggère au compilateur C de les insérer directement.
- `cpdef` est un bon compromis pour une fonction utile des deux côtés, mais elle ne peut pas contenir de fermeture (*closure*).
- Depuis Python, appeler une fonction `cdef` lève une `AttributeError` : elle n'existe tout simplement pas dans le module.

### 3.3 Les pièges du typage C

**Le débordement d'entiers.** Les entiers C ont une taille fixe et **débordent sans prévenir** :

```cython
%%cython
def factorielle_c(int n):
    cdef long long r = 1
    cdef int i
    for i in range(2, n + 1):
        r *= i
    return r
```

```python
>>> factorielle_c(20)
2432902008176640000
>>> factorielle_c(21)          # 21! > 2⁶³ − 1
-4249290049419214848
```

Python, lui, aurait renvoyé `51090942171709440000`. Choisissez des types assez grands, ou restez en objets Python pour les très grands nombres.

**La division.** Par défaut, Cython conserve la sémantique Python : `//` et `%` arrondissent vers −∞ et une division par zéro lève `ZeroDivisionError`.
Cela impose des tests supplémentaires dans la boucle. La directive `cdivision=True` adopte la sémantique C (troncature vers 0, pas de vérification) : plus rapide, mais `-7 // 2` vaut alors `-3` au lieu de `-4`.

**Les exceptions dans les fonctions `cdef`.** Une fonction `cdef` qui renvoie un type C ne peut pas renvoyer un objet exception.
Depuis Cython 3, elles **propagent les exceptions par défaut** : Cython réserve une valeur de retour « suspecte » et vérifie après chaque appel si une exception est en cours.
Pour une petite fonction mathématique qui ne peut pas échouer, on supprime cette vérification avec `noexcept` :

```cython
cdef double f(double x) noexcept:       # aucune vérification après l'appel
    return x * x + 1.0

cdef int verifie(int x) except -1:      # -1 signale une erreur
    if x < 0:
        raise ValueError("x doit être positif")
    return x
```

### 3.4 Inférence de types

Cython infère le type des variables locales lorsqu'il le peut sans risque : dans `cdef double x = 1.0` suivi de `y = x * 2`, `y` sera un `double`.
En revanche, il n'infère **pas** un entier C pour un `int` Python (risque de débordement) : une variable de boucle ou un accumulateur entier non déclarés restent des objets Python.
La règle pratique : **déclarez explicitement** les compteurs, indices et accumulateurs de vos boucles.

### 3.5 Le rapport d'annotation : où l'interpréteur intervient-il ?

`%%cython -a` (ou `cythonize -a`) produit une page HTML où chaque ligne est colorée :

- **blanc** : C pur, aucune interaction avec l'interpréteur ;
- **jaune** : appels à l'API C de Python ; plus c'est foncé, plus il y en a.

Un clic sur une ligne affiche le C généré. La méthode de travail est simple :

1. compiler le code Python tel quel, mesurer ;
2. regarder les lignes jaunes **dans les boucles** ;
3. ajouter des types sur ces lignes uniquement ;
4. recommencer jusqu'à ce que le cœur des boucles soit blanc.

Une ligne jaune **en dehors** des boucles (conversion des arguments, `return`) est normale et sans importance.

### 3.6 Un premier gain mesurable

```python
def integrale_py(a, b, n):
    h = (b - a) / n
    s = 0.0
    for i in range(n):
        x = a + (i + 0.5) * h
        s += x * x
    return s * h
```

```cython
%%cython
def integrale_cy(double a, double b, int n):
    cdef double h = (b - a) / n
    cdef double s = 0.0, x
    cdef int i
    for i in range(n):
        x = a + (i + 0.5) * h
        s += x * x
    return s * h
```

| Version (n = 10⁷) | Durée indicative | Facteur |
|---|---|---|
| Python pur | ≈ 600 ms | 1 |
| Cython sans types | ≈ 400 à 700 ms | ≈ 1 à 1,5 |
| Cython typé | ≈ 8 ms | ≈ 75 |

Les mesures exactes dépendent de la machine, mais l'ordre de grandeur est toujours celui-ci : **c'est le typage qui fait le gain**, pas la compilation seule.

---

## 4. Le mode « Python pur »

Depuis Cython 3, on peut écrire du code Cython **qui reste du Python valide**, dans un fichier `.py`, en utilisant le module `cython` et les annotations :

```python
# noyau.py
import cython

@cython.cfunc
@cython.inline
@cython.exceptval(check=False)          # équivalent de noexcept
def carre(x: cython.double) -> cython.double:
    return x * x

@cython.ccall                            # équivalent de cpdef
def integrale(a: cython.double, b: cython.double, n: cython.int) -> cython.double:
    h: cython.double = (b - a) / n
    s: cython.double = 0.0
    i: cython.int
    for i in range(n):
        s += carre(a + (i + 0.5) * h)
    return s * h
```

| Syntaxe `.pyx` | Mode Python pur |
|---|---|
| `cdef int i` | `i: cython.int` |
| `cdef double f(double x)` | `@cython.cfunc` + annotations |
| `cpdef` | `@cython.ccall` |
| `noexcept` | `@cython.exceptval(check=False)` |
| `nogil` | `@cython.nogil` / `with cython.nogil:` |
| `double[:, ::1]` | `cython.double[:, ::1]` |
| `cdef class` | `@cython.cclass` |

Avantages : le fichier s'exécute **sans compilation** (le module `cython` fournit des substituts sans effet), les outils habituels (linters, mypy, débogueur) fonctionnent, et on peut le compiler avec `cythonize -i noyau.py` pour gagner en vitesse.
Inconvénient : la syntaxe est plus verbeuse, et certaines fonctionnalités avancées (pointeurs, `cdef extern`) restent plus naturelles en `.pyx`.

> **Attention** : en mode Python pur, l'annotation `x: int` désigne un **objet** `int` Python, pas un entier C.
> Pour un entier C, il faut écrire `x: cython.int` (ou `cython.long`, `cython.Py_ssize_t`).

---

## 5. Tableaux NumPy et memoryviews

### 5.1 Le problème

Passer un tableau NumPy à une fonction Cython typée « à moitié » ne sert à rien :

```cython
def somme_lente(a):
    cdef double s = 0.0
    cdef Py_ssize_t i
    for i in range(a.shape[0]):
        s += a[i]                # a[i] passe par l'API Python : création d'un objet float à chaque accès
    return s
```

L'indexation `a[i]` crée un scalaire NumPy à chaque itération : c'est même **plus lent** qu'en Python pur avec `sum`.

### 5.2 Les memoryviews typées

Une **memoryview typée** donne un accès direct au tampon mémoire du tableau (protocole *buffer*, PEP 3118) :

```cython
def somme_rapide(double[:] a):
    cdef double s = 0.0
    cdef Py_ssize_t i
    for i in range(a.shape[0]):
        s += a[i]                # accès mémoire direct
    return s
```

Syntaxe des déclarations :

| Déclaration | Signification |
|---|---|
| `double[:] a` | vecteur de `double`, *strides* quelconques |
| `double[:, :] m` | matrice de `double`, *strides* quelconques |
| `double[:, ::1] m` | matrice **C-contiguë** (ligne par ligne) : accès plus rapides |
| `double[::1, :] m` | matrice Fortran-contiguë |
| `const double[:] a` | lecture seule : accepte aussi les tableaux non modifiables |
| `int[:] v`, `float[:] v` | correspondent aux `dtype` `int32` et `float32` |

Points importants :

- le **`dtype` doit correspondre exactement** : un tableau `int64` passé à `double[:]` lève `ValueError: Buffer dtype mismatch` ;
- une memoryview accepte tout objet qui implémente le protocole *buffer* : tableaux NumPy, `array.array`, `bytearray`… ;
- on revient à un tableau NumPy avec `np.asarray(mv)` (sans copie) ;
- le *slicing* d'une memoryview (`m[i, :]`) est rapide et ne crée pas d'objet Python.

Pour **créer** le tableau résultat, on alloue avec NumPy puis on prend une memoryview :

```cython
import numpy as np

def double_tout(const double[:] a):
    out = np.empty(a.shape[0], dtype=np.float64)
    cdef double[::1] o = out
    cdef Py_ssize_t i
    for i in range(a.shape[0]):
        o[i] = 2.0 * a[i]
    return out
```

### 5.3 Les directives de compilation

Par défaut, chaque accès `a[i]` vérifie que l'indice est **dans les bornes** et gère les **indices négatifs** (`a[-1]`).
Une fois le code mis au point, on peut désactiver ces vérifications dans les boucles critiques :

```cython
cimport cython

@cython.boundscheck(False)   # pas de vérification des bornes
@cython.wraparound(False)    # pas d'indices négatifs
def somme_rapide(const double[:] a):
    ...
```

Ou pour tout le module, en première ligne du fichier ou de la cellule :

```cython
# cython: boundscheck=False, wraparound=False, cdivision=True
```

Directives courantes :

| Directive | Défaut | Effet si désactivée / activée |
|---|---|---|
| `boundscheck` | `True` | `False` : un indice hors bornes provoque un comportement **indéfini** (lecture de mémoire arbitraire, plantage) |
| `wraparound` | `True` | `False` : `a[-1]` n'est plus le dernier élément |
| `cdivision` | `False` | `True` : division à la C (§ 3.3) |
| `initializedcheck` | `True` | `False` : plus de vérification qu'une memoryview est initialisée |
| `language_level` | `3` | version du langage Python ciblée |

> **À retenir** : ces directives retirent des **filets de sécurité**. Mettez-les au point avec les vérifications actives,
> écrivez des tests, **puis** désactivez-les localement.

### 5.4 Faut-il écrire des boucles quand NumPy existe ?

Non, si le calcul s'exprime simplement en opérations vectorisées : `a.sum()` est déjà du C optimisé.
Cython devient intéressant quand :

- l'algorithme est intrinsèquement **séquentiel** (récurrence, état qui dépend de l'itération précédente) ;
- la version vectorisée crée de **gros tableaux temporaires** (par exemple une matrice n × n × d pour des distances) ;
- il y a des **branchements** dépendant des données (`if` dans la boucle) ;
- on veut **fusionner** plusieurs passes sur les données en une seule.

---

## 6. Appeler du C et écrire des classes d'extension

### 6.1 La bibliothèque standard C

Cython fournit des déclarations prêtes à l'emploi pour la bibliothèque C (`libc`), la bibliothèque C++ (`libcpp`) et l'API C de CPython (`cpython`), que l'on importe avec **`cimport`** :

```cython
from libc.math cimport sqrt, exp, sin, M_PI
from libc.stdlib cimport rand, RAND_MAX, malloc, free

cdef double gaussienne(double x) noexcept:
    return exp(-0.5 * x * x) / sqrt(2.0 * M_PI)
```

Appeler `math.exp` (module Python) dans une boucle passerait par l'interpréteur ; `libc.math.exp` est un appel C direct.

`cimport` importe des **déclarations** au moment de la compilation (fichiers `.pxd`), alors que `import` importe des **objets** Python à l'exécution. Les deux peuvent coexister : `import numpy as np` et `cimport numpy as cnp`.

### 6.2 Envelopper une bibliothèque C externe

Pour une bibliothèque C quelconque, on recopie les déclarations utiles de son en-tête :

```cython
cdef extern from "math.h":
    double hypot(double x, double y)

def distance(double x, double y):
    return hypot(x, y)
```

C'est ainsi que sont construites de nombreuses interfaces Python vers des bibliothèques C/C++ (lxml vers libxml2, par exemple).

### 6.3 Les classes d'extension : `cdef class`

Une `cdef class` est un **type d'extension**, comme `list` ou `dict` : ses attributs sont stockés dans une structure C, et non dans un dictionnaire `__dict__`.

```cython
cdef class Compteur:
    cdef long n                 # attribut C, invisible depuis Python
    cdef readonly double total  # lisible depuis Python, non modifiable
    cdef public str nom         # lisible et modifiable depuis Python

    def __init__(self, str nom):
        self.nom = nom
        self.n = 0
        self.total = 0.0

    cpdef void ajouter(self, double x):
        self.n += 1
        self.total += x

    @property
    def moyenne(self):
        return self.total / self.n if self.n else float("nan")
```

Différences avec une classe Python :

- les attributs doivent être **déclarés** dans le corps de la classe ;
- on ne peut pas ajouter d'attribut dynamiquement (`c.autre = 1` lève `AttributeError`) ;
- par défaut, les attributs `cdef` sont **privés** ; `readonly` et `public` les exposent à Python ;
- l'héritage simple entre `cdef class` est possible, et une classe Python peut hériter d'une `cdef class` ;
- `__cinit__` (appelée une seule fois, avant `__init__`) sert à allouer des ressources C ; `__dealloc__` à les libérer.

Les méthodes `cdef` et `cpdef` d'une classe d'extension sont appelées **sans passer par l'interpréteur** depuis du code Cython, ce qui en fait un outil idéal pour des structures de données efficaces (files de priorité, arbres, automates…).

---

## 7. Relâcher le GIL : `nogil` et `prange`

### 7.1 Rappel

Dans CPython 3.12, le **GIL** (*Global Interpreter Lock*) empêche deux threads d'exécuter du *bytecode* Python en même temps.
Un calcul Python pur ne tire donc aucun bénéfice des threads.
Mais une section de code Cython qui **ne touche à aucun objet Python** peut relâcher le GIL : d'autres threads peuvent alors s'exécuter **en parallèle**.

### 7.2 `with nogil` et les fonctions `nogil`

```cython
cdef double travail(const double[:] a) noexcept nogil:   # utilisable sans GIL
    cdef double s = 0.0
    cdef Py_ssize_t i
    for i in range(a.shape[0]):
        s += a[i] * a[i]
    return s

def calcule(const double[:] a):
    cdef double r
    with nogil:                       # relâche le GIL pendant le calcul
        r = travail(a)
    return r
```

Dans un bloc `nogil`, on n'a droit qu'aux **types C**, aux memoryviews et aux fonctions déclarées `nogil`. Le compilateur refuse toute manipulation d'objet Python (création de liste, `print`, levée d'exception sans reprendre le GIL…).
Si l'on doit quand même manipuler un objet Python, on reprend le GIL localement avec `with gil:`.

Une fonction qui relâche le GIL peut alors être exécutée en parallèle par un `ThreadPoolExecutor` classique, avec un vrai gain sur plusieurs cœurs.

### 7.3 `prange` et OpenMP

Pour paralléliser une boucle directement, Cython propose `prange`, qui s'appuie sur **OpenMP** :

```cython
# distutils: extra_compile_args = -fopenmp
# distutils: extra_link_args = -fopenmp
from cython.parallel cimport prange

def somme_carres_par(const double[:] a):
    cdef double s = 0.0
    cdef Py_ssize_t i
    for i in prange(a.shape[0], nogil=True, schedule="static"):
        s += a[i] * a[i]          # « réduction » : Cython la détecte automatiquement
    return s
```

- Les variables affectées dans la boucle sont **privées** à chaque thread ; les variables accumulées avec `+=` sont des **réductions**.
- `schedule="static"` découpe en blocs égaux ; `"dynamic"` ou `"guided"` conviennent mieux quand le coût des itérations varie.
- Sans l'option `-fopenmp`, le code reste **correct** mais s'exécute séquentiellement.

> **macOS** : le `clang` d'Apple ne fournit pas OpenMP. Il faut installer `libomp` (`brew install libomp`) et passer les options
> `-Xpreprocessor -fopenmp` à la compilation et `-lomp` à l'édition de liens (avec les chemins `-I`/`-L` de Homebrew).
> L'approche `nogil` + `ThreadPoolExecutor` (§ 7.2) fonctionne partout sans configuration.

---

## 8. Méthode et alternatives

### 8.1 Une méthode en cinq étapes

1. **Mesurer** d'abord (`%timeit`, `cProfile`, `line_profiler`) : n'optimisez que le goulot d'étranglement.
2. **Vectoriser** avec NumPy si c'est naturel.
3. Sinon, **compiler** la fonction critique telle quelle avec Cython et vérifier qu'elle donne les mêmes résultats.
4. **Typer** progressivement en suivant le rapport d'annotation, jusqu'à ce que les boucles soient blanches.
5. **Tester**, puis seulement désactiver `boundscheck`/`wraparound` et relâcher le GIL si utile.

### 8.2 Erreurs fréquentes

| Symptôme | Cause probable |
|---|---|
| Aucun gain après compilation | Variables de boucle et accumulateurs non typés : vérifier le rapport `-a`. |
| `ValueError: Buffer dtype mismatch, expected 'const double' but got 'long'` | Le tableau NumPy n'a pas le bon `dtype` : `np.asarray(x, dtype=np.float64)`. |
| `ValueError: ndarray is not C-contiguous` | Memoryview déclarée `[:, ::1]` mais tableau transposé ou découpé : `np.ascontiguousarray(x)`. |
| Résultat négatif ou absurde | Débordement d'un entier C (§ 3.3). |
| `AttributeError: module has no attribute 'f'` | `f` est déclarée `cdef` : utiliser `cpdef` ou `def` pour l'appeler depuis Python. |
| Plantage du noyau (*segmentation fault*) | Indice hors bornes avec `boundscheck=False`. Réactiver la directive pour trouver l'erreur. |
| `Cannot use 'object' in nogil context` | Manipulation d'un objet Python dans un bloc `nogil`. |
| `error: command 'clang' failed` | Compilateur absent : `xcode-select --install` sous macOS. |

### 8.3 Cython et ses alternatives

| Outil | Principe | Points forts | Limites |
|---|---|---|---|
| **NumPy vectorisé** | Opérations sur tableaux en C | Aucune compilation, concis | Tableaux temporaires, algorithmes séquentiels difficiles |
| **Cython** | Sur-ensemble de Python compilé en C | Contrôle fin, interfaçage C/C++, classes d'extension, mature | Étape de compilation, compilateur C nécessaire, syntaxe spécifique |
| **Numba** | Compilation JIT (LLVM) de fonctions Python décorées | Simple (`@njit`), GPU, très efficace sur des boucles NumPy | Sous-ensemble de Python, temps de compilation au premier appel, peu adapté aux objets |
| **mypyc** | Compile du Python annoté (types `mypy`) | Code Python standard | Gains plus modestes sur le numérique |
| **Rust + PyO3 / C++ + pybind11** | Extension écrite dans un autre langage | Performances et sûreté (Rust), écosystème | Second langage à maîtriser |

En pratique, dans un contexte Data/IA :

- pour **explorer** et accélérer rapidement une boucle numérique, **Numba** est souvent le plus simple ;
- pour une **bibliothèque distribuée**, des structures de données sur mesure ou l'interfaçage avec du C/C++, **Cython** reste une référence (c'est le choix de scikit-learn, pandas, SciPy) ;
- dans tous les cas, **mesurez** avant et après.

---

## Sources et lectures

- Documentation officielle de Cython : [cython.readthedocs.io](https://cython.readthedocs.io/en/latest/)
  - [Basic Tutorial](https://cython.readthedocs.io/en/latest/src/tutorial/cython_tutorial.html)
  - [Pure Python Mode](https://cython.readthedocs.io/en/latest/src/tutorial/pure.html)
  - [Typed Memoryviews](https://cython.readthedocs.io/en/latest/src/userguide/memoryviews.html)
  - [Using Parallelism](https://cython.readthedocs.io/en/latest/src/userguide/parallelism.html)
  - [Migrating to Cython 3.0](https://cython.readthedocs.io/en/latest/src/userguide/migrating_to_cy30.html)
- [PEP 3118 — Revising the buffer protocol](https://peps.python.org/pep-3118/)
- [PEP 703 — Making the Global Interpreter Lock Optional](https://peps.python.org/pep-0703/)
- Kurt W. Smith, *Cython: A Guide for Python Programmers*, O'Reilly, 2015.
- Micha Gorelick et Ian Ozsvald, *High Performance Python*, 2e éd., O'Reilly, 2020, chapitre 7.
