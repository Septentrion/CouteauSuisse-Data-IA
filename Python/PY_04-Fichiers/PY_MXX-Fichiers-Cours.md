# Travailler avec le système de fichiers en Python

> **Public** : M2 Data/IA · **Version** : Python 3.12 · **Durée** : ~1 h
>
> **Objectifs** — À la fin de ce module, vous saurez :
>
> 1. manipuler des chemins de façon portable avec `pathlib` ;
> 2. lire et écrire des fichiers texte et binaires proprement (`with`, encodage, modes) ;
> 3. gérer les erreurs d'entrée/sortie et écrire un fichier de manière sûre ;
> 4. lire et produire des fichiers CSV et JSON avec la bibliothèque standard ;
> 5. écrire un petit outil en ligne de commande qui travaille sur des fichiers.

---

## Plan

1. [Fichiers, chemins et encodages : quelques rappels](#1-fichiers-chemins-et-encodages--quelques-rappels) (5 min)
2. [Manipuler les chemins avec `pathlib`](#2-manipuler-les-chemins-avec-pathlib) (10 min)
3. [Lire et écrire un fichier](#3-lire-et-écrire-un-fichier) (15 min)
4. [Erreurs, écriture sûre et opérations sur les fichiers](#4-erreurs-écriture-sûre-et-opérations-sur-les-fichiers) (10 min)
5. [Formats structurés : CSV et JSON](#5-formats-structurés--csv-et-json) (15 min)
6. [Des scripts en ligne de commande](#6-des-scripts-en-ligne-de-commande) (5 min)
7. [Récapitulatif et bonnes pratiques](#7-récapitulatif-et-bonnes-pratiques)

---

## 1. Fichiers, chemins et encodages : quelques rappels

Un **fichier** est une suite d'octets stockée sur un support et désignée par un **chemin**. Le système d'exploitation ne connaît que des octets : c'est le programme qui décide de les interpréter comme du texte, une image, un tableau de nombres, etc.

On distingue donc deux grandes familles :

| | Fichier **texte** | Fichier **binaire** |
|---|---|---|
| Contenu | caractères encodés (UTF-8, Latin-1…) | octets bruts |
| Type Python | `str` | `bytes` |
| Exemples | `.txt`, `.csv`, `.json`, `.py`, `.md` | `.png`, `.parquet`, `.pkl`, `.zip` |
| Mode d'ouverture | `"r"`, `"w"`, `"a"` | `"rb"`, `"wb"`, `"ab"` |

### L'encodage, source n°1 de bugs

Passer d'octets à du texte suppose un **encodage**. Le même caractère `é` vaut `b'\xc3\xa9'` en UTF-8 et `b'\xe9'` en Latin-1 :

```python
>>> "é".encode("utf-8")
b'\xc3\xa9'
>>> "é".encode("latin-1")
b'\xe9'
>>> b'\xc3\xa9'.decode("latin-1")   # mauvais décodage
'Ã©'
```

En Python 3.12, l'encodage par défaut de `open()` **dépend de la plateforme** (souvent UTF-8 sous Linux/macOS, souvent `cp1252` sous Windows). Un script qui fonctionne chez vous peut donc casser chez un collègue.

> **Règle** : précisez **toujours** `encoding="utf-8"` quand vous ouvrez un fichier texte.
>
> Pour détecter les oublis, lancez Python avec `python -X warn_default_encoding`, qui émet un `EncodingWarning` à chaque `open()` sans encodage explicite. (La PEP 686 prévoit que UTF-8 devienne le défaut partout à partir de Python 3.15.)

### Chemins absolus et relatifs

- Un chemin **absolu** part de la racine : `/home/alice/data/ventes.csv`, `C:\Users\alice\data\ventes.csv`.
- Un chemin **relatif** est interprété par rapport au **répertoire courant** du processus (`Path.cwd()`), qui n'est **pas forcément** le dossier du script ! C'est une source classique d'erreurs, notamment dans les notebooks et les tâches planifiées.

Pour désigner un fichier situé à côté du script, on part de `__file__` :

```python
from pathlib import Path

ICI = Path(__file__).resolve().parent
config = ICI / "config.json"
```

---

## 2. Manipuler les chemins avec `pathlib`

Historiquement, Python manipulait les chemins comme de simples chaînes avec les modules `os` et `os.path`. Depuis Python 3.4, le module **`pathlib`** propose une approche objet, plus lisible et portable. C'est aujourd'hui l'outil recommandé.

### Construire un chemin

```python
from pathlib import Path

base = Path("data")
fichier = base / "2026" / "ventes.csv"   # l'opérateur / assemble les morceaux
print(fichier)            # data/2026/ventes.csv  (data\2026\ventes.csv sous Windows)

Path.cwd()                # répertoire courant
Path.home()               # répertoire personnel de l'utilisateur
Path("~/notes.txt").expanduser()
fichier.resolve()         # chemin absolu, liens symboliques résolus
```

### Décomposer un chemin

```python
p = Path("/home/alice/data/ventes_2026-12-01.csv")

p.name        # 'ventes_2026-12-01.csv'
p.stem        # 'ventes_2026-12-01'
p.suffix      # '.csv'
p.parent      # PosixPath('/home/alice/data')
p.parts       # ('/', 'home', 'alice', 'data', 'ventes_2026-12-01.csv')

p.with_suffix(".json")       # /home/alice/data/ventes_2026-12-01.json
p.with_name("archive.csv")   # /home/alice/data/archive.csv
p.with_stem("ventes_total")  # /home/alice/data/ventes_total.csv  (3.9+)
```

### Interroger le système de fichiers

```python
p.exists()      # le chemin existe-t-il ?
p.is_file()     # est-ce un fichier ordinaire ?
p.is_dir()      # est-ce un répertoire ?

info = p.stat()
info.st_size    # taille en octets
info.st_mtime   # date de dernière modification (timestamp)
```

### Parcourir un répertoire

```python
dossier = Path("data")

# Contenu direct (fichiers et sous-dossiers), dans un ordre quelconque
for enfant in dossier.iterdir():
    print(enfant)

# Motifs « glob » : * = n'importe quelle suite de caractères
sorted(dossier.glob("*.csv"))       # les CSV du dossier
sorted(dossier.glob("**/*.csv"))    # récursif
sorted(dossier.rglob("*.csv"))      # équivalent, plus court

# Parcours complet de l'arborescence (Python 3.12+)
for racine, sous_dossiers, fichiers in dossier.walk():
    print(racine, len(fichiers))
```

> ⚠️ `iterdir()`, `glob()` et `rglob()` renvoient des **générateurs** dont l'ordre n'est pas garanti : triez avec `sorted()` si l'ordre compte (tests, reproductibilité).

### Créer, renommer, supprimer

```python
Path("sortie/rapports").mkdir(parents=True, exist_ok=True)  # comme mkdir -p
Path("sortie/vide.txt").touch()                           # crée un fichier vide

p = Path("sortie/vide.txt")
p2 = p.rename("sortie/renomme.txt")    # renvoie le nouveau chemin
p2.replace("sortie/final.txt")         # comme rename, mais écrase la cible si elle existe
Path("sortie/final.txt").unlink(missing_ok=True)  # supprime un fichier
Path("sortie/rapports").rmdir()        # supprime un dossier VIDE
```

### Et `os` / `os.path` ?

Vous croiserez encore beaucoup de code qui utilise `os`. Voici les équivalences principales :

| `os` / `os.path` | `pathlib` |
|---|---|
| `os.path.join(a, b)` | `Path(a) / b` |
| `os.getcwd()` | `Path.cwd()` |
| `os.path.exists(p)` | `p.exists()` |
| `os.path.basename(p)` | `p.name` |
| `os.path.splitext(p)` | `p.stem`, `p.suffix` |
| `os.listdir(d)` | `d.iterdir()` |
| `glob.glob("*.txt")` | `Path().glob("*.txt")` |
| `os.makedirs(d, exist_ok=True)` | `d.mkdir(parents=True, exist_ok=True)` |
| `os.remove(p)` | `p.unlink()` |
| `os.walk(d)` | `d.walk()` (3.12+) |

Toutes les fonctions de la bibliothèque standard (et `pandas`, `numpy`…) acceptent indifféremment une `str` ou un `Path` : on parle d'objets « *path-like* » (`os.PathLike`).

Le module `os` reste utile pour ce qui ne concerne pas directement les chemins : variables d'environnement (`os.environ`), droits (`os.chmod`), informations sur le processus, etc.

---

## 3. Lire et écrire un fichier

### La fonction `open()` et les modes

```python
f = open(chemin, mode="r", encoding="utf-8")
```

| Mode | Signification | Si le fichier existe | S'il n'existe pas |
|---|---|---|---|
| `"r"` | lecture (défaut) | lu depuis le début | `FileNotFoundError` |
| `"w"` | écriture | **vidé** ⚠️ | créé |
| `"a"` | ajout (*append*) | écriture à la fin | créé |
| `"x"` | création exclusive | `FileExistsError` | créé |
| `"r+"` | lecture et écriture | conservé | `FileNotFoundError` |

On ajoute `"b"` pour le mode binaire (`"rb"`, `"wb"`…). Dans ce cas, on ne passe **pas** d'`encoding` et on manipule des `bytes`.

### Toujours avec `with`

Un fichier ouvert consomme une ressource système et les écritures sont **mises en tampon** : tant que le fichier n'est pas fermé (ou vidé avec `flush()`), les données peuvent ne pas être sur le disque. Le gestionnaire de contexte `with` garantit la fermeture, **même en cas d'exception** :

```python
# ✅ À faire
with open("notes.txt", "w", encoding="utf-8") as f:
    f.write("Première ligne\n")
# ici, f est fermé

# ❌ À éviter : si une exception survient avant close(), le fichier reste ouvert
f = open("notes.txt", "w", encoding="utf-8")
f.write("Première ligne\n")
f.close()
```

On peut ouvrir plusieurs fichiers dans le même `with` :

```python
with (
    open("entree.txt", encoding="utf-8") as src,
    open("sortie.txt", "w", encoding="utf-8") as dst,
):
    for ligne in src:
        dst.write(ligne.upper())
```

### Lire

```python
with open("notes.txt", encoding="utf-8") as f:
    contenu = f.read()          # tout le fichier dans une seule str

with open("notes.txt", encoding="utf-8") as f:
    premiere = f.readline()     # une ligne (avec son '\n')
    reste = f.readlines()       # liste des lignes restantes

# ✅ La façon idiomatique : itérer sur le fichier, ligne par ligne
with open("notes.txt", encoding="utf-8") as f:
    for numero, ligne in enumerate(f, start=1):
        print(numero, ligne.rstrip("\n"))
```

Itérer sur le fichier ne charge qu'**une ligne à la fois** en mémoire : c'est indispensable pour les gros fichiers (logs, exports de plusieurs Go). `read()` et `readlines()` chargent tout.

Pour un gros fichier binaire, on lit par **blocs** :

```python
import hashlib

def empreinte_sha256(chemin, taille_bloc=1 << 20):   # blocs de 1 Mio
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        while bloc := f.read(taille_bloc):           # opérateur morse (3.8+)
            h.update(bloc)
    return h.hexdigest()
```

### Écrire

```python
lignes = ["pomme", "poire", "abricot"]

with open("fruits.txt", "w", encoding="utf-8") as f:
    f.write("Liste de fruits\n")            # write n'ajoute PAS de '\n'
    f.writelines(l + "\n" for l in lignes)  # writelines non plus !
    print("fin", file=f)                    # print ajoute '\n'

with open("fruits.txt", "a", encoding="utf-8") as f:
    f.write("cerise\n")                     # ajout en fin de fichier
```

### Raccourcis `pathlib`

Pour les petits fichiers, `Path` offre des méthodes qui ouvrent, lisent/écrivent et ferment en une seule instruction :

```python
p = Path("message.txt")
p.write_text("Bonjour\n", encoding="utf-8")
texte = p.read_text(encoding="utf-8")

Path("image.png").read_bytes()      # bytes
Path("copie.png").write_bytes(data)

with p.open("a", encoding="utf-8") as f:   # équivalent de open(p, "a", ...)
    f.write("Encore\n")
```

### Fins de ligne

Windows termine les lignes par `\r\n`, Linux et macOS par `\n`. En mode texte, Python **traduit** automatiquement : vous lisez et écrivez toujours `\n`. C'est ce qu'on appelle le mode « *universal newlines* ». Exception notable : le module `csv`, qui gère lui-même les fins de ligne et demande `newline=""` (voir § 5).

### Position dans le fichier (pour information)

```python
with open("data.bin", "rb") as f:
    f.seek(16)        # se placer à l'octet 16
    entete = f.read(4)
    print(f.tell())   # position courante : 20
```

Utile pour les formats binaires à structure fixe ; rarement nécessaire pour du texte.

---

## 4. Erreurs, écriture sûre et opérations sur les fichiers

### Les exceptions à connaître

Toutes dérivent de `OSError` :

| Exception | Cas typique |
|---|---|
| `FileNotFoundError` | ouvrir en lecture un fichier absent |
| `FileExistsError` | mode `"x"`, ou `mkdir()` sans `exist_ok=True` |
| `IsADirectoryError` | ouvrir un dossier comme un fichier |
| `NotADirectoryError` | `iterdir()` sur un fichier |
| `PermissionError` | droits insuffisants |
| `UnicodeDecodeError` | mauvais encodage à la lecture (dérive de `ValueError`) |

### EAFP plutôt que LBYL

Python privilégie le style **EAFP** (*Easier to Ask Forgiveness than Permission*) : on tente l'opération et on gère l'échec, plutôt que de tout vérifier avant (**LBYL**, *Look Before You Leap*).

```python
# LBYL : fragile, le fichier peut disparaître entre le test et l'ouverture
if p.exists():
    texte = p.read_text(encoding="utf-8")

# EAFP : robuste et explicite
try:
    texte = p.read_text(encoding="utf-8")
except FileNotFoundError:
    texte = ""
except UnicodeDecodeError:
    texte = p.read_text(encoding="latin-1")
```

### Écrire un fichier de manière sûre

Ouvrir un fichier existant en mode `"w"` le **vide immédiatement**. Si le programme plante au milieu de l'écriture, vous perdez à la fois l'ancien et le nouveau contenu. La parade classique : écrire dans un **fichier temporaire** du même dossier, puis le **substituer** à l'original. Sur un même système de fichiers, `replace()` est **atomique** : à tout instant, le fichier cible contient soit l'ancienne, soit la nouvelle version complète.

```python
import os
import tempfile
from pathlib import Path

def ecrire_atomique(cible: Path, texte: str) -> None:
    cible = Path(cible)
    fd, tmp = tempfile.mkstemp(dir=cible.parent, prefix=f".{cible.name}.")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(texte)
        Path(tmp).replace(cible)      # substitution atomique
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
```

Le module `tempfile` sert aussi à créer des dossiers jetables, très pratiques dans les tests :

```python
with tempfile.TemporaryDirectory() as d:
    travail = Path(d)
    (travail / "essai.txt").write_text("test", encoding="utf-8")
# le dossier et son contenu sont supprimés ici
```

### Copier, déplacer, archiver : `shutil`

`pathlib` ne sait pas copier ni supprimer un dossier non vide. On utilise `shutil` :

```python
import shutil

shutil.copy2("a.txt", "sauvegarde/a.txt")     # copie avec les métadonnées
shutil.copytree("projet", "projet_bak")       # copie récursive d'un dossier
shutil.move("brouillon.txt", "archives/")     # déplacement (même entre disques)
shutil.rmtree("tmp_build")                    # ⚠️ suppression récursive, sans corbeille
shutil.make_archive("export", "zip", "data")  # crée export.zip à partir de data/
shutil.disk_usage("/").free                    # espace libre en octets
```

---

## 5. Formats structurés : CSV et JSON

En data, on manipule rarement du texte « brut » : on lit et on produit des **formats structurés**. La bibliothèque standard en couvre deux incontournables.

### CSV avec le module `csv`

Un CSV n'est pas « des valeurs séparées par des virgules » aussi simplement qu'il y paraît : guillemets, séparateurs dans les valeurs, retours à la ligne dans un champ, point-virgule en France… **Ne le découpez jamais à la main** avec `split(",")` : utilisez le module `csv`.

Prenons le fichier `ventes_2026-12-01.csv` :

```text
magasin;montant
PAR;1250.50
LYO;830.00
MRS;"1 020,00"
```

#### Lire

```python
import csv

with open("ventes_2026-12-01.csv", newline="", encoding="utf-8") as f:
    lecteur = csv.reader(f, delimiter=";")
    entete = next(lecteur)          # ['magasin', 'montant']
    for ligne in lecteur:
        print(ligne)                # ['PAR', '1250.50'] : des str !

# Plus lisible : chaque ligne devient un dict indexé par l'en-tête
with open("ventes_2026-12-01.csv", newline="", encoding="utf-8") as f:
    for ligne in csv.DictReader(f, delimiter=";"):
        print(ligne["magasin"], ligne["montant"])
```

Points d'attention :

- `newline=""` est **obligatoire** : le module `csv` gère lui-même les fins de ligne.
- Toutes les valeurs lues sont des **chaînes** : à vous de convertir (`float`, `int`, `date.fromisoformat`…). Attention à la virgule décimale française.
- Un fichier exporté d'Excel commence souvent par un *BOM* : ouvrez-le avec `encoding="utf-8-sig"`.
- `csv.Sniffer().sniff(echantillon)` peut deviner le séparateur d'un fichier inconnu.

#### Écrire

```python
totaux = {"PAR": 2500.0, "LYO": 1660.0}

with open("totaux.csv", "w", newline="", encoding="utf-8") as f:
    redacteur = csv.DictWriter(f, fieldnames=["magasin", "total"], delimiter=";")
    redacteur.writeheader()
    for magasin, total in sorted(totaux.items()):
        redacteur.writerow({"magasin": magasin, "total": f"{total:.2f}"})
```

> 💡 Pour l'analyse de données, vous utiliserez bien sûr `pandas.read_csv()` / `DataFrame.to_csv()` (ou `polars`). Le module `csv` reste précieux pour les scripts légers, sans dépendance, et pour traiter en flux des fichiers trop gros pour la mémoire.

### JSON avec le module `json`

JSON (*JavaScript Object Notation*) est le format d'échange de facto des API web et des fichiers de configuration. Sa correspondance avec Python est directe :

| JSON | Python |
|---|---|
| objet `{...}` | `dict` (clés **toujours** des `str`) |
| tableau `[...]` | `list` (un `tuple` devient une liste) |
| chaîne | `str` |
| nombre | `int` / `float` |
| `true` / `false` | `True` / `False` |
| `null` | `None` |

#### Les quatre fonctions

| | vers/depuis un **fichier** | vers/depuis une **chaîne** |
|---|---|---|
| Python → JSON | `json.dump(obj, f)` | `json.dumps(obj)` |
| JSON → Python | `json.load(f)` | `json.loads(s)` |

(Moyen mnémotechnique : le `s` final signifie *string*.)

```python
import json

rapport = {
    "periode": "2026-12",
    "magasins": {"PAR": 2500.0, "LYO": 1660.0},
    "anomalies": [],
    "valide": True,
}

with open("rapport.json", "w", encoding="utf-8") as f:
    json.dump(rapport, f, indent=2, ensure_ascii=False)

with open("rapport.json", encoding="utf-8") as f:
    relu = json.load(f)

assert relu == rapport
```

- `indent=2` produit un fichier lisible par un humain (omettez-le pour un fichier compact).
- `ensure_ascii=False` écrit les accents tels quels au lieu de `\u00e9`.
- `sort_keys=True` trie les clés : utile pour des fichiers stables sous Git.

#### Types non sérialisables

`json` ne sait pas sérialiser une `date`, un `Decimal`, un `set`, un `Path` ou une instance de classe :

```python
>>> json.dumps({"jour": date(2026, 12, 14)})
TypeError: Object of type date is not JSON serializable
```

On fournit une fonction de conversion via `default` :

```python
from datetime import date, datetime

def vers_json(obj):
    if isinstance(obj, (date, datetime)):
        return obj.isoformat()
    if isinstance(obj, set):
        return sorted(obj)
    raise TypeError(f"Type non sérialisable : {type(obj).__name__}")

json.dumps({"jour": date(2026, 12, 14), "tags": {"b", "a"}}, default=vers_json)
# '{"jour": "2026-12-14", "tags": ["a", "b"]}'
```

À la relecture, la date redevient une simple chaîne : c'est à vous de la reconvertir (`date.fromisoformat`). Notez aussi qu'une clé entière devient une chaîne : `json.loads(json.dumps({1: "a"}))` donne `{'1': 'a'}`.

#### JSON Lines

Pour les gros volumes (logs, jeux de données d'entraînement), on utilise souvent le format **JSON Lines** (`.jsonl`) : **un objet JSON par ligne**. Il se lit en flux, ligne à ligne :

```python
with open("evenements.jsonl", encoding="utf-8") as f:
    for ligne in f:
        evenement = json.loads(ligne)
        ...
```

### Autres formats en un coup d'œil

| Format | Module | Remarque |
|---|---|---|
| TOML | `tomllib` (lecture seule, 3.11+) | configuration (`pyproject.toml`) ; ouvrir en `"rb"` |
| INI | `configparser` | configuration « à l'ancienne » |
| Pickle | `pickle` | sérialise presque tout objet Python ; ⚠️ **ne jamais charger un pickle d'origine non fiable** (exécution de code arbitraire) |
| ZIP / TAR | `zipfile`, `tarfile` | archives |
| Parquet, Arrow, HDF5 | `pyarrow`, `pandas`, `h5py` (hors bibliothèque standard) | formats colonnes / binaires pour la data |

---

## 6. Des scripts en ligne de commande

Les exercices de ce module consistent à écrire de petits outils lancés depuis un terminal, du type :

```console
$ python remplacer.py notes.txt "Python 3.11" "Python 3.12"
3 occurrence(s) remplacée(s) dans notes.txt
```

### `sys.argv` : le minimum

`sys.argv` est la liste des arguments, le premier étant le nom du script :

```python
import sys

if len(sys.argv) != 2:
    sys.exit(f"Usage : {sys.argv[0]} FICHIER")   # message sur stderr, code de retour 1
nom = sys.argv[1]
```

### `argparse` : la bonne pratique

`argparse` gère la validation, les types, les valeurs par défaut et génère l'aide (`-h`) :

```python
import argparse
from pathlib import Path

def main(argv=None):
    parser = argparse.ArgumentParser(description="Liste les fichiers d'un dossier.")
    parser.add_argument("dossier", type=Path, nargs="?", default=Path("."),
                        help="dossier à explorer (défaut : dossier courant)")
    parser.add_argument("-e", "--extension", default=".txt",
                        help="extension recherchée (défaut : .txt)")
    parser.add_argument("-r", "--recursif", action="store_true",
                        help="parcourir aussi les sous-dossiers")
    args = parser.parse_args(argv)

    motif = f"*{args.extension}"
    fichiers = args.dossier.rglob(motif) if args.recursif else args.dossier.glob(motif)
    for f in sorted(fichiers):
        print(f)

if __name__ == "__main__":
    main()
```

```console
$ python lister.py data -e .csv -r
$ python lister.py -h
```

Deux bonnes habitudes dans ce squelette :

- la garde `if __name__ == "__main__":` permet d'**importer** le module (dans un test ou un notebook) sans lancer le programme ;
- `main(argv=None)` permet de **tester** le programme en lui passant une liste d'arguments : `main(["data", "-e", ".csv"])`.

### Entrée et sorties standard

Un programme en ligne de commande lit souvent l'entrée standard (`sys.stdin`) et écrit sur la sortie standard (`sys.stdout`) ; les messages d'erreur vont sur `sys.stderr`. Ce sont des objets fichiers comme les autres :

```python
import sys

for ligne in sys.stdin:                 # lit jusqu'à la fin de l'entrée (Ctrl-D / Ctrl-Z)
    print(ligne.upper(), end="")
print("Terminé", file=sys.stderr)
```

Cela rend vos scripts composables avec les tubes du shell : `cat notes.txt | python majuscules.py > NOTES.txt`.

Pour une saisie interactive, on utilise `input()`, qui lève `EOFError` en fin d'entrée : pensez à l'intercepter.

---

## 7. Récapitulatif et bonnes pratiques

| ✅ À faire | ❌ À éviter |
|---|---|
| `pathlib.Path` et l'opérateur `/` | concaténer des chemins avec `+` ou `"\\"` |
| `with open(...) as f:` | `open()` sans fermeture garantie |
| `encoding="utf-8"` explicite | compter sur l'encodage par défaut |
| itérer ligne à ligne sur les gros fichiers | `read()` sur un fichier de 10 Go |
| `try/except FileNotFoundError` (EAFP) | tester `exists()` puis ouvrir |
| écrire dans un temporaire puis `replace()` | écraser directement un fichier important |
| module `csv` avec `newline=""` | `ligne.split(",")` |
| `json.dump(..., ensure_ascii=False, indent=2)` | construire du JSON à la main avec des f-strings |
| `sorted(dossier.glob(...))` pour un ordre stable | supposer un ordre de `iterdir()` |
| `argparse` + `main(argv=None)` | analyser `sys.argv` à la main dans un vrai outil |

### Pour aller plus loin

- Documentation officielle : [`pathlib`](https://docs.python.org/3.12/library/pathlib.html), [`open()`](https://docs.python.org/3.12/library/functions.html#open), [`csv`](https://docs.python.org/3.12/library/csv.html), [`json`](https://docs.python.org/3.12/library/json.html), [`shutil`](https://docs.python.org/3.12/library/shutil.html), [`tempfile`](https://docs.python.org/3.12/library/tempfile.html), [`argparse`](https://docs.python.org/3.12/library/argparse.html)
- Tutoriel officiel, [§ 7.2 « Lecture et écriture de fichiers »](https://docs.python.org/fr/3.12/tutorial/inputoutput.html#reading-and-writing-files)
- [PEP 686](https://peps.python.org/pep-0686/) : UTF-8 par défaut
- Module `io` (`StringIO`, `BytesIO`) : des « fichiers » en mémoire, très utiles pour les tests
