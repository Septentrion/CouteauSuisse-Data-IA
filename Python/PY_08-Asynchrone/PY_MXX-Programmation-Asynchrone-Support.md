# Programmation asynchrone et multi-tâches en Python

> **Public** : M2 Data/IA — **Version de Python** : 3.12 — **Durée** : environ 1 h
>
> **Prérequis** : fonctions, générateurs simples, gestionnaires de contexte (`with`), exceptions.

## Objectifs

À la fin de cette séance, vous saurez :

1. distinguer **concurrence**, **parallélisme** et **asynchronisme**, et reconnaître un traitement *I/O-bound* d'un traitement *CPU-bound* ;
2. expliquer la différence entre multi-tâches **préemptif** et **coopératif** ;
3. utiliser `threading` et `concurrent.futures` en protégeant les données partagées ;
4. comprendre comment les **générateurs** ont donné naissance aux **coroutines** ;
5. écrire des programmes `asyncio` modernes (`async`/`await`, `TaskGroup`, `Queue`, `Semaphore`, `timeout`) ;
6. choisir le bon outil selon la nature du problème.

## Plan

1. Fondements des programmes parallèles et concurrents (10 min)
2. Multi-tâches préemptif et coopératif, le GIL (10 min)
3. `threading` et `concurrent.futures` (10 min)
4. Générateurs et coroutines (10 min)
5. `asyncio` (20 min)
6. Synthèse : quel outil choisir ? (5 min)

---

## 1. Fondements des programmes parallèles et concurrents

### 1.1 Introduction

La plupart des programmes que nous écrivons sont fondamentalement **synchrones** :
ils s'exécutent de manière linéaire, hormis les structures de contrôle qui permettent d'agir sur la séquence d'instructions.
Chaque instruction est exécutée dans un **ordre total** : pour deux instructions quelconques, on sait toujours laquelle s'exécute avant l'autre.

Pourtant, les systèmes d'exploitation sont depuis très longtemps **multi-tâches**.
Ils sont capables d'exécuter plusieurs programmes simultanément, ou du moins de donner l'illusion de cette simultanéité.
L'apparition des micro-processeurs multi-cœurs a encore accentué cette capacité des ordinateurs à faire plusieurs choses à la fois.

On regroupe généralement les approches en trois catégories :

| Approche | Idée | Exemple quotidien |
|---|---|---|
| **Asynchrone** | On lance une opération longue et on fait autre chose en attendant son résultat. | On met le linge à laver et on prépare le repas pendant le cycle. |
| **Concurrente** | Plusieurs tâches *progressent* sur la même période, éventuellement en s'entrelaçant sur un seul cœur. | Un serveur de café qui prend une commande pendant que la machine coule. |
| **Parallèle** | Plusieurs tâches s'exécutent *au même instant* sur des unités de calcul différentes. | Deux serveurs qui préparent deux cafés en même temps. |

> **À retenir** : la concurrence concerne la **structure** du programme (gérer plusieurs choses à la fois),
> le parallélisme concerne l'**exécution** (faire plusieurs choses à la fois). Un programme concurrent
> peut très bien tourner sur un seul cœur.

### 1.2 Architecture des ordinateurs : la taxonomie de Flynn

Il existe quatre grands modèles d'exécution, que l'on représente dans un carré croisant le nombre de flux d'**instructions** et de flux de **données**.

|  | Une donnée | Plusieurs données |
|---|---|---|
| **Une instruction** | SISD | SIMD |
| **Plusieurs instructions** | MISD | MIMD |

- **SISD** (*Single Instruction, Single Data*) : le modèle séquentiel traditionnel. Pour multiplier par 2 tous les éléments d'un tableau, on écrit une boucle qui traite chaque élément successivement.
- **SIMD** (*Single Instruction, Multiple Data*) : les architectures vectorielles. Une même instruction s'applique à un vecteur de données. Les GPU et les instructions AVX des CPU en sont des exemples. C'est exactement ce que fait NumPy lorsque vous écrivez `tableau * 2` : la boucle disparaît du code Python et le calcul est vectorisé.
- **MISD** (*Multiple Instruction, Single Data*) : plusieurs calculs simultanés sur la même donnée. Architecture rare, utilisée dans les systèmes nécessitant de la redondance (aéronautique, par exemple).
- **MIMD** (*Multiple Instruction, Multiple Data*) : différents processeurs exécutent indépendamment des instructions sur leurs propres données. C'est le cas des processeurs multi-cœurs et des grappes de calcul (*grid computing*). La difficulté principale est de garantir la **cohérence des données** manipulées par plusieurs processeurs.

### 1.3 Systèmes d'exploitation : processus et threads

Au-delà du matériel, les logiciels doivent mettre en œuvre leurs propres méthodes pour exploiter le parallélisme.
Les systèmes d'exploitation le font nativement, en gérant des **processus** et des **threads**.

#### Processus

Un processus est un espace de la machine regroupant des ressources, en particulier un espace mémoire comprenant :

- une zone pour le **code** exécutable ;
- une zone en accès aléatoire, appelée **tas** (*heap*), pour les données allouées dynamiquement ;
- une zone consacrée aux contextes d'exécution des fonctions, appelée **pile** (*stack*).

Les processus sont **isolés** les uns des autres : ils ne peuvent pas (en théorie) accéder directement à la mémoire d'un autre processus.
Pour communiquer, ils utilisent des mécanismes dédiés : tubes (*pipes*), **sockets**, mémoire partagée explicite, bus de messages.

Le système maintient un **ordonnanceur** (*scheduler*) chargé d'attribuer du temps de calcul à chaque processus.
Il le fait de manière **préemptive** : il interrompt un processus en un point arbitraire de son exécution pour donner la main à un autre.
Un processus peut ainsi être interrompu au milieu d'une opération apparemment unique comme `x = x + 1`.
Ce mécanisme repose sur les interruptions matérielles, notamment celles de l'horloge interne.

Les processus sont des objets **lourds** : passer de l'un à l'autre (*changement de contexte*) coûte du temps,
et la mémoire virtuelle (*swap*) peut encore ralentir ces bascules.

#### Threads

Un **thread** (ou *fil d'exécution*) est une unité d'exécution **à l'intérieur** d'un processus.
Tous les threads d'un même processus partagent le code et le tas, mais chacun possède **sa propre pile** et ses propres registres.

| | Processus | Thread |
|---|---|---|
| Mémoire | isolée | partagée (sauf la pile) |
| Coût de création | élevé | faible |
| Communication | IPC (pipes, sockets…) | variables partagées |
| Risque principal | surcoût de communication | **conditions de course** |

Le partage de mémoire rend la communication entre threads très simple, mais aussi dangereuse :
si deux threads modifient la même donnée sans précaution, le résultat dépend de l'ordre (imprévisible) dans lequel l'ordonnanceur les fait progresser.
C'est ce que l'on appelle une **condition de course** (*race condition*).

### 1.4 I/O-bound ou CPU-bound ?

Avant de choisir une technique, il faut se demander **ce qui limite** le programme :

- **I/O-bound** : le programme passe l'essentiel de son temps à **attendre** (réseau, disque, base de données, API d'un modèle de langage…). Le processeur est inoccupé pendant ces attentes. La concurrence (threads ou `asyncio`) permet de recouvrir les attentes.
- **CPU-bound** : le programme passe son temps à **calculer** (entraînement d'un modèle, traitement d'image, simulation). Seul le vrai parallélisme (plusieurs cœurs) peut l'accélérer.

---

## 2. Multi-tâches préemptif et coopératif

### 2.1 Préemptif

Dans le multi-tâches **préemptif**, c'est l'ordonnanceur qui décide quand une tâche s'arrête.
La tâche n'a pas son mot à dire et ne sait pas à quel moment elle sera interrompue.

- **Avantage** : une tâche qui boucle indéfiniment ne bloque pas les autres.
- **Inconvénient** : toute donnée partagée doit être protégée, car une interruption peut survenir n'importe où.

C'est le modèle des processus et des threads du système d'exploitation.

### 2.2 Coopératif

Dans le multi-tâches **coopératif**, chaque tâche **rend explicitement la main** à un ordonnanceur, à des points qu'elle choisit.
Entre deux de ces points, la tâche ne peut pas être interrompue.

- **Avantage** : les points de bascule sont visibles dans le code ; les conditions de course sont beaucoup plus rares. Les tâches sont très légères (on peut en avoir des dizaines de milliers).
- **Inconvénient** : une tâche qui ne rend jamais la main (calcul long, appel bloquant) **gèle tout le programme**.

C'est le modèle des **coroutines** et d'`asyncio` : chaque `await` est un point où la tâche peut céder la main.

### 2.3 Le GIL de CPython

L'interpréteur CPython possède un **verrou global** (*Global Interpreter Lock*, GIL) : à un instant donné, un seul thread exécute du bytecode Python.

Conséquences pratiques :

- les threads Python **n'accélèrent pas** le code Python pur *CPU-bound* ;
- les threads restent **très utiles pour l'I/O** : le GIL est relâché pendant les attentes (lecture réseau, `time.sleep`, accès disque) ;
- beaucoup de bibliothèques natives (NumPy, Pandas, PyTorch…) relâchent le GIL pendant leurs calculs internes, ce qui permet un réel parallélisme avec des threads ;
- pour du parallélisme en Python pur, on utilise des **processus** (`multiprocessing`, `ProcessPoolExecutor`).

> **Pour aller plus loin** : depuis Python 3.13, une version expérimentale de CPython *sans GIL*
> (*free-threaded*, PEP 703) est disponible. Elle n'est pas encore la version par défaut ; dans ce cours,
> nous travaillons avec Python 3.12, qui a un GIL.

---

## 3. `threading` et `concurrent.futures`

### 3.1 Créer et attendre des threads

```python
import threading
import time

def telecharger(nom: str, duree: float) -> None:
    print(f"début {nom}")
    time.sleep(duree)          # simule une attente réseau (relâche le GIL)
    print(f"fin {nom}")

threads = [threading.Thread(target=telecharger, args=(f"fichier{i}", 1.0)) for i in range(3)]

debut = time.perf_counter()
for t in threads:
    t.start()                  # lance l'exécution
for t in threads:
    t.join()                   # attend la fin du thread
print(f"durée totale : {time.perf_counter() - debut:.2f} s")   # ≈ 1 s, et non 3 s
```

### 3.2 Conditions de course et verrous

```python
import threading
import time

compteur = 0

def incrementer(n: int) -> None:
    global compteur
    for _ in range(n):
        valeur = compteur      # lecture
        time.sleep(0)          # bascule possible ici : on la provoque volontairement
        compteur = valeur + 1  # écriture

threads = [threading.Thread(target=incrementer, args=(1_000,)) for _ in range(4)]
for t in threads: t.start()
for t in threads: t.join()
print(compteur)                # bien moins que 4000 !
```

Entre la lecture et l'écriture, un autre thread a pu modifier `compteur` : des incréments sont perdus.
On protège la **section critique** avec un **verrou** (`Lock`), utilisé comme gestionnaire de contexte :

```python
verrou = threading.Lock()

def incrementer(n: int) -> None:
    global compteur
    for _ in range(n):
        with verrou:           # un seul thread à la fois dans ce bloc
            valeur = compteur
            time.sleep(0)
            compteur = valeur + 1
```

Autres primitives de synchronisation utiles : `RLock` (verrou réentrant), `Semaphore` (au plus *n* threads),
`Event` (signal), `Condition`, et surtout `queue.Queue`, une file **déjà protégée** qui est la manière
la plus sûre de faire communiquer des threads (modèle producteur/consommateur).

> **Attention aux interblocages** (*deadlocks*) : si un thread A détient le verrou 1 et attend le verrou 2,
> pendant que B détient le verrou 2 et attend le verrou 1, les deux attendent indéfiniment.
> Règle simple : toujours acquérir plusieurs verrous **dans le même ordre**.

### 3.3 `concurrent.futures` : la bonne interface par défaut

Gérer des threads à la main est rarement nécessaire. Le module `concurrent.futures` offre des **pools** d'exécuteurs :

```python
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed

def traiter(x: int) -> int:
    time.sleep(0.5)
    return x * x

with ThreadPoolExecutor(max_workers=4) as pool:
    resultats = list(pool.map(traiter, range(8)))      # ordre conservé
print(resultats)

with ThreadPoolExecutor(max_workers=4) as pool:
    futures = {pool.submit(traiter, x): x for x in range(8)}
    for f in as_completed(futures):                     # dans l'ordre de fin
        print(futures[f], "→", f.result())
```

Un `Future` représente un **résultat à venir** : on peut l'interroger (`done()`), attendre sa valeur (`result()`),
récupérer son exception (`exception()`).

Pour du calcul *CPU-bound*, il suffit de remplacer `ThreadPoolExecutor` par `ProcessPoolExecutor` :
l'interface est identique, mais chaque tâche s'exécute dans un processus séparé, donc sans GIL partagé.
Les arguments et résultats doivent alors être **sérialisables** (*picklables*), et le code de lancement
doit être placé sous `if __name__ == "__main__":` dans un script.

---

## 4. Générateurs et coroutines

### 4.1 Rappel : le générateur, une fonction qui se met en pause

Un générateur est une fonction contenant `yield`. À chaque `yield`, son exécution est **suspendue**,
son état local est conservé, et elle reprendra au même endroit au prochain `next()`.

```python
def compte_a_rebours(n: int):
    while n > 0:
        yield n
        n -= 1

g = compte_a_rebours(3)
print(next(g), next(g), next(g))   # 3 2 1
```

Cette capacité à se suspendre puis reprendre est exactement ce dont on a besoin pour du **multi-tâches coopératif** :
`yield` est un point où la fonction rend volontairement la main.

### 4.2 Un ordonnanceur coopératif en dix lignes

```python
from collections import deque

def tache(nom: str, n: int):
    for i in range(n):
        print(f"{nom} : étape {i}")
        yield                      # « je rends la main »

def ordonnanceur(taches):
    file = deque(taches)
    while file:
        t = file.popleft()
        try:
            next(t)                # faire avancer la tâche jusqu'au prochain yield
            file.append(t)         # puis la remettre en fin de file
        except StopIteration:
            pass                   # tâche terminée

ordonnanceur([tache("A", 3), tache("B", 2)])
# A : étape 0 / B : étape 0 / A : étape 1 / B : étape 1 / A : étape 2
```

C'est, dans son principe, ce que fait la **boucle d'événements** d'`asyncio`. La boucle réelle est plus sophistiquée :
elle ne remet une tâche dans la file que lorsque ce qu'elle attend (une réponse réseau, un délai) est prêt.

### 4.3 Des générateurs aux coroutines

Historiquement, Python a enrichi les générateurs pour en faire des coroutines :

- **`send(valeur)`** (PEP 342, Python 2.5) : on peut *envoyer* une valeur au générateur, qui la reçoit comme résultat de l'expression `yield` ;
- **`yield from`** (PEP 380, Python 3.3) : un générateur peut déléguer à un sous-générateur ;
- **`async def` / `await`** (PEP 492, Python 3.5) : une syntaxe dédiée, distincte des générateurs, pour les **coroutines natives**.

```python
def moyenne_glissante():
    total, n, moyenne = 0.0, 0, None
    while True:
        x = yield moyenne          # reçoit la valeur envoyée par send()
        total += x
        n += 1
        moyenne = total / n

m = moyenne_glissante()
next(m)                            # « amorcer » la coroutine jusqu'au premier yield
print(m.send(10), m.send(20), m.send(30))   # 10.0 15.0 20.0
```

Aujourd'hui, on n'écrit plus de coroutines à base de générateurs pour l'asynchronisme : on utilise `async def`.
Mais le modèle mental reste le même : **`await` est un `yield` vers la boucle d'événements**.

---

## 5. `asyncio`

### 5.1 Vocabulaire

| Terme | Définition |
|---|---|
| **Coroutine** | Objet renvoyé par l'appel d'une fonction `async def`. L'appeler **ne l'exécute pas**. |
| **`await`** | Suspend la coroutine courante jusqu'à ce que l'objet attendu soit terminé, en rendant la main à la boucle. |
| **Boucle d'événements** | L'ordonnanceur : elle fait avancer les tâches prêtes et surveille les entrées/sorties. |
| **Tâche** (`Task`) | Coroutine enveloppée et planifiée sur la boucle ; elle s'exécute « en arrière-plan ». |
| **Awaitable** | Tout ce qui peut suivre `await` : coroutine, `Task`, `Future`. |

### 5.2 Première coroutine

```python
import asyncio
import time

async def preparer(plat: str, duree: float) -> str:
    print(f"début {plat}")
    await asyncio.sleep(duree)     # attente NON bloquante
    print(f"fin {plat}")
    return plat

async def main() -> None:
    debut = time.perf_counter()
    await preparer("pâtes", 1)     # séquentiel : on attend la fin…
    await preparer("sauce", 1)     # …avant de commencer la suite
    print(f"{time.perf_counter() - debut:.1f} s")   # ≈ 2 s

asyncio.run(main())                # crée la boucle, exécute main(), ferme la boucle
```

`await` sur une coroutine **ne crée pas de concurrence** : il l'exécute jusqu'au bout avant de continuer.
Pour exécuter plusieurs coroutines de manière concurrente, il faut les transformer en **tâches**.

> **Dans Jupyter**, une boucle d'événements tourne déjà : `asyncio.run()` lève une erreur.
> On écrit directement `await main()` dans une cellule.

### 5.3 Exécuter de manière concurrente : `gather` et `TaskGroup`

```python
async def main() -> None:
    debut = time.perf_counter()
    resultats = await asyncio.gather(preparer("pâtes", 1), preparer("sauce", 1))
    print(resultats, f"{time.perf_counter() - debut:.1f} s")   # ['pâtes', 'sauce'] ≈ 1 s
```

Depuis Python 3.11, la manière recommandée est le **`TaskGroup`**, qui applique le principe de
**concurrence structurée** : toutes les tâches créées dans le bloc sont terminées à sa sortie, et si l'une échoue,
les autres sont **annulées** proprement.

```python
async def main() -> None:
    async with asyncio.TaskGroup() as tg:
        t1 = tg.create_task(preparer("pâtes", 1))
        t2 = tg.create_task(preparer("sauce", 1))
    # ici, les deux tâches sont terminées
    print(t1.result(), t2.result())
```

Les erreurs d'un `TaskGroup` sont regroupées dans une `ExceptionGroup`, que l'on traite avec `except*` :

```python
try:
    async with asyncio.TaskGroup() as tg:
        tg.create_task(tache_qui_echoue())
        tg.create_task(autre_tache())
except* ValueError as eg:
    for e in eg.exceptions:
        print("erreur :", e)
```

| | `asyncio.gather` | `asyncio.TaskGroup` |
|---|---|---|
| Disponible depuis | 3.4 | 3.11 |
| En cas d'erreur | propage la 1re ; les autres continuent | annule les autres, lève une `ExceptionGroup` |
| Option | `return_exceptions=True` pour récupérer les erreurs comme valeurs | — |
| Usage conseillé | collecter des résultats en tolérant des erreurs | cas général |

### 5.4 Délais d'expiration et annulation

```python
async def main() -> None:
    try:
        async with asyncio.timeout(0.5):          # Python ≥ 3.11
            await asyncio.sleep(2)
    except TimeoutError:
        print("trop long !")

    # équivalent pour une seule opération :
    try:
        await asyncio.wait_for(asyncio.sleep(2), timeout=0.5)
    except TimeoutError:
        print("trop long !")
```

Une tâche peut être annulée avec `tache.cancel()` : une `asyncio.CancelledError` est alors levée **au point d'`await`**
où la tâche est suspendue. On peut l'intercepter pour faire du nettoyage, mais il faut **la relancer** (`raise`).

### 5.5 Limiter la concurrence : `Semaphore`

Lancer 10 000 requêtes simultanées vers une API est le meilleur moyen de se faire bloquer.
Un `asyncio.Semaphore` limite le nombre de tâches dans une section :

```python
limite = asyncio.Semaphore(3)

async def appeler_api(i: int) -> int:
    async with limite:                 # au plus 3 tâches ici simultanément
        await asyncio.sleep(0.5)       # simule la requête
        return i

async def main() -> None:
    resultats = await asyncio.gather(*(appeler_api(i) for i in range(10)))
```

### 5.6 Producteurs et consommateurs : `asyncio.Queue`

```python
async def producteur(file: asyncio.Queue, n: int) -> None:
    for i in range(n):
        await file.put(i)

async def consommateur(nom: str, file: asyncio.Queue) -> None:
    while True:
        element = await file.get()
        await asyncio.sleep(0.1)       # traitement
        print(f"{nom} a traité {element}")
        file.task_done()

async def main() -> None:
    file: asyncio.Queue[int] = asyncio.Queue(maxsize=5)
    workers = [asyncio.create_task(consommateur(f"w{i}", file)) for i in range(3)]
    await producteur(file, 10)
    await file.join()                  # attend que chaque élément ait été traité
    for w in workers:
        w.cancel()                     # arrête les consommateurs
```

`maxsize` crée une **contre-pression** (*backpressure*) : le producteur est suspendu tant que la file est pleine.

### 5.7 Le piège majeur : les appels bloquants

Une coroutine qui appelle une fonction **bloquante** (`time.sleep`, `requests.get`, un long calcul NumPy…)
bloque **toute** la boucle : aucune autre tâche ne progresse.

```python
async def mauvais() -> None:
    time.sleep(1)                      # ✗ bloque la boucle
async def bon() -> None:
    await asyncio.sleep(1)             # ✓ rend la main
```

Solutions :

- utiliser des bibliothèques asynchrones (`aiohttp` ou `httpx` pour le HTTP, `aiofiles`, `asyncpg`…) ;
- déléguer l'appel bloquant à un thread avec **`asyncio.to_thread`** (Python ≥ 3.9) :

```python
import requests

async def recuperer(url: str) -> int:
    reponse = await asyncio.to_thread(requests.get, url)   # exécuté dans un thread
    return reponse.status_code
```

- pour du calcul *CPU-bound*, utiliser `loop.run_in_executor(ProcessPoolExecutor(), fonction, arg)`.

> **Astuce de débogage** : `asyncio.run(main(), debug=True)` signale les coroutines jamais attendues
> et les appels qui bloquent la boucle plus de 100 ms.

### 5.8 Erreurs fréquentes

| Symptôme | Cause probable |
|---|---|
| `RuntimeWarning: coroutine '…' was never awaited` | Appel `f()` au lieu de `await f()`. |
| Le programme n'est pas plus rapide | Les coroutines sont attendues une par une (`await` en boucle) au lieu de `gather`/`TaskGroup`, ou un appel bloquant se cache dans le code. |
| `RuntimeError: asyncio.run() cannot be called from a running event loop` | Exécution dans Jupyter : utiliser `await main()`. |
| Une tâche « disparaît » sans erreur | Tâche créée avec `create_task` sans conserver de référence ni l'attendre. Préférer `TaskGroup`. |

---

## 6. Synthèse : quel outil choisir ?

| Situation | Outil recommandé |
|---|---|
| Beaucoup d'attentes réseau, bibliothèques async disponibles (API, scraping, LLM) | `asyncio` |
| Quelques attentes I/O avec des bibliothèques synchrones (`requests`, pilotes de base de données) | `ThreadPoolExecutor` |
| Calcul Python pur, lourd, découpable | `ProcessPoolExecutor` / `multiprocessing` |
| Calcul numérique sur tableaux | Vectorisation (NumPy, SIMD) avant tout ; puis threads si la bibliothèque relâche le GIL |
| Calcul distribué sur plusieurs machines | Dask, Ray, Spark |

En résumé :

- **asynchrone/coroutines** : une seule tâche à la fois, bascules **explicites** (`await`), idéal pour des milliers d'attentes simultanées ;
- **threads** : bascules **préemptives**, mémoire partagée, attention aux conditions de course, limités par le GIL pour le calcul ;
- **processus** : vrai parallélisme, mémoire isolée, coût de création et de communication plus élevé.

---

## Sources et lectures

- Documentation officielle : [`asyncio`](https://docs.python.org/3.12/library/asyncio.html), [`threading`](https://docs.python.org/3.12/library/threading.html), [`concurrent.futures`](https://docs.python.org/3.12/library/concurrent.futures.html)
- [PEP 342 — Coroutines via Enhanced Generators](https://peps.python.org/pep-0342/)
- [PEP 380 — Syntax for Delegating to a Subgenerator](https://peps.python.org/pep-0380/)
- [PEP 492 — Coroutines with async and await syntax](https://peps.python.org/pep-0492/)
- [PEP 654 — Exception Groups and except*](https://peps.python.org/pep-0654/)
- [PEP 703 — Making the Global Interpreter Lock Optional](https://peps.python.org/pep-0703/)
- Luciano Ramalho, *Fluent Python*, 2e éd., O'Reilly, 2022, chapitres 19 à 21.
