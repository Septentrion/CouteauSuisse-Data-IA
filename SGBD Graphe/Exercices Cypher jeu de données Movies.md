# Exercices Cypher : jeu de données Movies

Master 2 Data/IA · Bases de données graphe · Dec 13, 2026 · @Michel Cadennes

Ces 20 exercices se font pendant le cours dans Neo4j Browser (http://localhost:7474), sur le jeu de données d'exemple *Movies* : 171 nœuds et 253 relations. Ils vont du plus simple au plus complexe. Les corrigés sont en fin de document.

## Mise en place

1. Démarrer Neo4j avec Docker (même commande que dans le carnet du TP) :

```bash
docker run -d --name neo4j-tp \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/graphes2026 \
  -e NEO4J_PLUGINS='["apoc","graph-data-science"]' \
  neo4j:2026.10.2
```

2. Ouvrir http://localhost:7474 et se connecter avec `neo4j` / `graphes2026`.
3. Charger les données : taper `:guide movies` (ou `:play movies` sur les anciennes versions du Browser) et exécuter le bloc de création. Autre possibilité : coller le script [movies.cypher](https://github.com/neo4j-graph-examples/movies/blob/main/scripts/movies.cypher).
4. Vérifier le chargement avec `MATCH (n) RETURN count(n)` (171 attendu), puis afficher le schéma avec `CALL db.schema.visualization()`.

**Schéma du graphe**

| Élément | Propriétés |
| --- | --- |
| `(:Movie)` | `title` (unique), `released`, `tagline` |
| `(:Person)` | `name` (unique), `born` (parfois absente) |
| `(:Person)-[:ACTED_IN]->(:Movie)` | `roles` (liste de chaînes) |
| `(:Person)-[:DIRECTED\|PRODUCED\|WROTE]->(:Movie)` | aucune |
| `(:Person)-[:REVIEWED]->(:Movie)` | `summary`, `rating` (0 à 100) |
| `(:Person)-[:FOLLOWS]->(:Person)` | aucune |

## Niveau 1 : lecture simple

Objectif : maîtriser `MATCH`, `WHERE`, `RETURN`, `ORDER BY`, `LIMIT` et `count()`. Compter environ 10 minutes.

1. **Inventaire.** En une seule requête, renvoyer le nombre de films et le nombre de personnes, dans deux colonnes. *Indice : `COUNT { ... }` ou deux `MATCH` reliés par `WITH`.*
2. **Les années 1990.** Lister le titre et l'année des films sortis de 1990 à 1999 inclus, du plus ancien au plus récent.
3. **Une propriété.** Quelle est l'année de naissance de Tom Hanks ?
4. **Une filmographie.** Lister les films dans lesquels Keanu Reeves a joué, avec le ou les rôles tenus. *Indice : les rôles sont une propriété de la relation, il faut donc la nommer.*
5. **Les aînés.** Les 5 personnes les plus âgées de la base, avec leur année de naissance.
6. **Données manquantes.** Quelles personnes n'ont pas d'année de naissance renseignée ? Que renvoie la requête de l'exercice 5 si l'on trie par ordre décroissant, et pourquoi ?

## Niveau 2 : motifs et agrégations

Objectif : écrire des motifs à plusieurs nœuds et utiliser l'agrégation implicite, `DISTINCT`, `collect()`, `WITH` et `OPTIONAL MATCH`. Compter environ 15 minutes.

7. **Équipe de réalisation.** Qui a réalisé *Cloud Atlas* ?
8. **Co-acteurs.** Combien de personnes différentes ont joué dans au moins un film avec Tom Hanks ? *Piège : sans `DISTINCT`, on compte une personne autant de fois qu'elle partage de films avec lui.*
9. **Palmarès.** Les 5 acteurs qui ont joué dans le plus de films, avec leur nombre de films. Que se passe-t-il en cas d'égalité ?
10. **Double casquette.** Quelles personnes ont joué dans un film qu'elles ont elles-mêmes réalisé ? Écrire la requête en un seul motif.
11. **Distributions.** Les 5 films qui ont le plus d'acteurs, avec leur nombre d'acteurs et la liste de leurs noms.
12. **Critiques.** Pour chaque film, y compris ceux qui n'ont aucune critique (`REVIEWED`), donner la note moyenne arrondie à 2 décimales et le nombre de critiques. Trier de la meilleure à la moins bonne note, films non critiqués à la fin. *Attention à la place de `null` dans un tri décroissant.*
13. **Requête en deux temps.** Pour chaque acteur de *The Matrix*, donner le nombre total de films dans lesquels il a joué. *Indice : un premier `MATCH` sélectionne les acteurs, `WITH` passe le relais à un second `MATCH`.*
14. **Collaborations régulières.** Quels acteurs ont joué au moins 2 fois avec Keanu Reeves ? Pourquoi faut-il filtrer *après* l'agrégation, et avec quelle clause ?

## Niveau 3 : chemins, recommandation, écriture, modélisation

Objectif : utiliser les chemins de longueur variable et les plus courts chemins, écrire une recommandation, modifier le graphe sans créer de doublons et passer d'un schéma relationnel à un modèle de graphe. Ces exercices peuvent se terminer après la séance.

15. **Nombre de Bacon.** Trouver un plus court chemin entre Kevin Bacon et Meg Ryan, quel que soit le type de relation. Quelle est sa longueur ? Combien existe-t-il de plus courts chemins ? Écrire la requête de deux façons : avec la fonction historique `shortestPath()`, puis avec la syntaxe GQL `SHORTEST` / `ALL SHORTEST`.
16. **Voisinage.** Combien de nœuds distincts se trouvent à 4 sauts ou moins de Kevin Bacon ? Répartir le résultat entre films et personnes. Kevin Bacon fait-il partie du résultat ? Pourquoi ?
17. **Recommandation.** Proposer à Tom Hanks 5 acteurs avec qui il n'a jamais joué mais qui ont joué avec ses co-acteurs. Classer les candidats par nombre de chemins qui les relient à lui (en cas d'égalité, par ordre alphabétique).
18. **Réseau social.** Paul Blythe suit des personnes, qui en suivent d'autres. Lister les critiques (film, note, auteur) écrites par les personnes qu'il suit directement ou indirectement. *Indice : chemin de longueur variable, `-[:FOLLOWS]->+` ou `-[:FOLLOWS*]->`.*
19. **Écrire sans dupliquer.**
    1. Créer un nœud `Person` pour vous-même, puis un film fictif *Graphes en folie* (2026) dans lequel vous jouez avec Tom Hanks. Exécuter la requête deux fois : le graphe ne doit pas changer la deuxième fois.
    2. Exécuter `MERGE (:Person {name:'Tom Hanks'})-[:ACTED_IN]->(:Movie {title:'Graphes en folie 2'})`. Que se passe-t-il, et pourquoi ? Corriger la requête.
    3. Supprimer tout ce que vous avez créé.
20. **Modélisation.** Une base relationnelle de scolarité contient les tables `Etudiant(id, nom)`, `Cours(code, intitule, ects)`, `Inscription(etudiant_id, cours_code, annee, note)`, `Prerequis(cours_code, prerequis_code)` et `Enseignant(id, nom)`, plus une colonne `Cours.enseignant_id`.
    1. Proposer un modèle de graphe : labels, types de relations, propriétés. Où placer `annee` et `note` ?
    2. Écrire la requête qui renvoie tous les prérequis, directs et indirects, du cours `M2-GRAPH`.
    3. Écrire la requête qui trouve les étudiants inscrits à `M2-GRAPH` à qui il manque au moins un prérequis direct validé (note ≥ 10).
    4. Pourquoi la question 2 est-elle pénible en SQL ?

## Corrigés

Les résultats attendus ont été calculés directement à partir du script officiel du jeu *Movies*. Toutes les requêtes sont écrites en Cypher 25, le langage par défaut des bases créées depuis Neo4j 2026.02.

### Niveau 1

**1.** Résultat : 38 films et 133 personnes. Les sous-requêtes `COUNT { }` évitent un produit cartésien.

```cypher
RETURN COUNT { (:Movie) } AS films, COUNT { (:Person) } AS personnes
```

**2.** Résultat : 20 films, de *Joe Versus the Volcano* (1990) à *The Matrix* (1999). Cypher accepte les comparaisons enchaînées.

```cypher
MATCH (m:Movie)
WHERE 1990 <= m.released <= 1999
RETURN m.title AS titre, m.released AS annee
ORDER BY annee, titre
```

**3.** Résultat : 1956.

```cypher
MATCH (p:Person {name: 'Tom Hanks'})
RETURN p.born
```

**4.** Résultat : 7 films, dont la trilogie *Matrix* (Neo), *The Devil's Advocate* (Kevin Lomax) et *Johnny Mnemonic*.

```cypher
MATCH (:Person {name: 'Keanu Reeves'})-[r:ACTED_IN]->(m:Movie)
RETURN m.title AS film, r.roles AS roles
ORDER BY m.released
```

**5.** Résultat : Max von Sydow (1929), puis Clint Eastwood, Gene Hackman et Richard Harris (1930), puis Mike Nichols (1931). Trois personnes sont nées en 1930 : sans second critère de tri, leur ordre n'est pas garanti.

```cypher
MATCH (p:Person)
WHERE p.born IS NOT NULL
RETURN p.name AS nom, p.born AS naissance
ORDER BY naissance, nom
LIMIT 5
```

**6.** Résultat : 5 personnes (Naomie Harris, Paul Blythe, Angela Scope, Jessica Thompson, James Thompson). En Cypher, `null` est classé après toutes les valeurs dans un tri croissant, donc en tête dans un tri décroissant. Sans le filtre `IS NOT NULL`, un tri `DESC` renvoie ces 5 personnes en premier.

```cypher
MATCH (p:Person)
WHERE p.born IS NULL
RETURN p.name
```

### Niveau 2

**7.** Résultat : Tom Tykwer, Lilly Wachowski et Lana Wachowski.

```cypher
MATCH (p:Person)-[:DIRECTED]->(:Movie {title: 'Cloud Atlas'})
RETURN p.name
```

**8.** Résultat : 34. Tom Hanks ne se compte pas lui-même : dans un même `MATCH`, une relation ne peut pas être parcourue deux fois.

```cypher
MATCH (:Person {name: 'Tom Hanks'})-[:ACTED_IN]->(:Movie)<-[:ACTED_IN]-(c:Person)
RETURN count(DISTINCT c) AS coacteurs
```

**9.** Résultat : Tom Hanks (12), Keanu Reeves (7), puis Hugo Weaving, Jack Nicholson et Meg Ryan (5). Le regroupement est implicite : toute colonne non agrégée du `RETURN` sert de clé. Un second critère de tri rend le résultat stable en cas d'égalité.

```cypher
MATCH (p:Person)-[:ACTED_IN]->(m:Movie)
RETURN p.name AS acteur, count(m) AS nb
ORDER BY nb DESC, acteur
LIMIT 5
```

**10.** Résultat : Clint Eastwood (*Unforgiven*), Danny DeVito (*Hoffa*), Tom Hanks (*That Thing You Do*). Réutiliser la variable `p` impose que ce soit le même nœud aux deux bouts.

```cypher
MATCH (p:Person)-[:ACTED_IN]->(m:Movie)<-[:DIRECTED]-(p)
RETURN p.name, m.title
```

**11.** Résultat : *A Few Good Men* (12), *Jerry Maguire* (9), *The Green Mile* (8), *Stand By Me* (7), *Speed Racer* (7).

```cypher
MATCH (a:Person)-[:ACTED_IN]->(m:Movie)
RETURN m.title AS film, count(a) AS nb, collect(a.name) AS acteurs
ORDER BY nb DESC, film
LIMIT 5
```

**12.** Résultat : 38 lignes. En tête : *Cloud Atlas* (95, 1 critique), *Jerry Maguire* (92), *Unforgiven* (85), *The Replacements* (75.67, 3 critiques), *The Da Vinci Code* (66.5, 2), *The Birdcage* (45). Suivent 32 films avec une moyenne `null` et 0 critique. `OPTIONAL MATCH` garde les films sans critique, comme une jointure externe. Trier d'abord sur `moyenne IS NULL` (false avant true) renvoie les `null` en fin de liste.

```cypher
MATCH (m:Movie)
OPTIONAL MATCH (:Person)-[r:REVIEWED]->(m)
WITH m, round(avg(r.rating), 2) AS moyenne, count(r) AS nb
RETURN m.title AS film, moyenne, nb
ORDER BY moyenne IS NULL, moyenne DESC, film
```

**13.** Résultat : Keanu Reeves (7), Hugo Weaving (5), Carrie-Anne Moss (3), Laurence Fishburne (3), Emil Eifrem (1). C'est le piège de l'exercice. Dans un seul `MATCH (a)-[:ACTED_IN]->(:Movie {title:'The Matrix'}), (a)-[:ACTED_IN]->(m)`, la seconde relation doit être différente de la première. *The Matrix* est alors exclu du décompte : chaque total perd 1, et Emil Eifrem disparaît du résultat. Le `WITH` ouvre un nouveau `MATCH` sans cette contrainte.

```cypher
MATCH (a:Person)-[:ACTED_IN]->(:Movie {title: 'The Matrix'})
WITH a
MATCH (a)-[:ACTED_IN]->(m:Movie)
RETURN a.name AS acteur, count(m) AS nb
ORDER BY nb DESC, acteur
// variante : RETURN a.name, COUNT { (a)-[:ACTED_IN]->() } AS nb
```

**14.** Résultat : Carrie-Anne Moss, Hugo Weaving et Laurence Fishburne, 3 films chacun (la trilogie *Matrix*). Un `WHERE` placé après un `WITH` porte sur le résultat agrégé : il joue le rôle du `HAVING` de SQL.

```cypher
MATCH (:Person {name: 'Keanu Reeves'})-[:ACTED_IN]->(m:Movie)<-[:ACTED_IN]-(c:Person)
WITH c, count(m) AS nb
WHERE nb >= 2
RETURN c.name, nb
```

### Niveau 3

**15.** Résultat : longueur 4, et 5 plus courts chemins. Exemple : Kevin Bacon → *A Few Good Men* → Tom Cruise → *Top Gun* → Meg Ryan. Les autres passent par Rob Reiner ou par Tom Hanks (*Apollo 13*, puis l'un de ses trois films avec Meg Ryan).

```cypher
// fonction historique
MATCH p = shortestPath(
  (:Person {name: 'Kevin Bacon'})-[*]-(:Person {name: 'Meg Ryan'}))
RETURN p, length(p)

// syntaxe GQL (motifs quantifiés)
MATCH p = ALL SHORTEST (:Person {name: 'Kevin Bacon'})--+(:Person {name: 'Meg Ryan'})
RETURN count(p) AS nb, min(length(p)) AS longueur
```

**16.** Résultat : 134 nœuds distincts (107 personnes et 27 films). Sans le filtre `n <> b`, on en compte 135, car Kevin Bacon apparaît lui-même. Le cycle Kevin Bacon → *Apollo 13* → Ron Howard (réalisateur) → *Frost/Nixon* → Kevin Bacon fait 4 relations toutes différentes, ce qui est autorisé.

```cypher
MATCH (b:Person {name: 'Kevin Bacon'})-[*1..4]-(n)
WHERE n <> b
RETURN labels(n)[0] AS type, count(DISTINCT n) AS nb
// variante GQL : (b)-[]-{1,4}(n)
```

**17.** Résultat : Tom Cruise (5), Zach Grenier (5), Cuba Gooding Jr. (4), Keanu Reeves (4), Anthony Edwards (3). `count(*)` compte les chemins distincts : plus un candidat est relié par de nombreux chemins, plus la recommandation est forte. C'est le principe du filtrage collaboratif.

```cypher
MATCH (tom:Person {name: 'Tom Hanks'})-[:ACTED_IN]->(m)<-[:ACTED_IN]-(co)
      -[:ACTED_IN]->(m2)<-[:ACTED_IN]-(cand:Person)
WHERE cand <> tom
  AND NOT EXISTS { (tom)-[:ACTED_IN]->()<-[:ACTED_IN]-(cand) }
RETURN cand.name AS candidat, count(*) AS force
ORDER BY force DESC, candidat
LIMIT 5
```

**18.** Résultat : 7 critiques. Paul Blythe suit Angela Scope, qui suit Jessica Thompson. Angela a écrit 1 critique (*The Replacements*, 62) et Jessica 6 (*Cloud Atlas* 95, *Jerry Maguire* 92, *Unforgiven* 85, *The Da Vinci Code* 68, *The Replacements* 65, *The Birdcage* 45).

```cypher
MATCH (:Person {name: 'Paul Blythe'})-[:FOLLOWS]->+(p:Person)-[r:REVIEWED]->(m:Movie)
RETURN DISTINCT m.title AS film, r.rating AS note, p.name AS auteur
ORDER BY note DESC
```

**19.** Chaque nœud doit être fusionné (`MERGE`) séparément, avant la relation.

```cypher
// a) idempotent : la deuxième exécution ne crée rien
MATCH (tom:Person {name: 'Tom Hanks'})
MERGE (moi:Person {name: 'Ada Lovelace'})
MERGE (f:Movie {title: 'Graphes en folie'})
  ON CREATE SET f.released = 2026
MERGE (moi)-[:ACTED_IN]->(f)
MERGE (tom)-[:ACTED_IN]->(f)
```

b) `MERGE` cherche le motif **entier**. Ici, il ne le trouve pas, puisque le film n'existe pas : il crée donc tout le motif, y compris un second nœud Tom Hanks. La contrainte d'unicité sur `Person.name` provoque alors une erreur. Sans cette contrainte, le doublon passerait inaperçu. Correction : `MERGE (t:Person {name:'Tom Hanks'}) MERGE (f:Movie {title:'Graphes en folie 2'}) MERGE (t)-[:ACTED_IN]->(f)`.

```cypher
// c) nettoyage : DETACH supprime aussi les relations
MATCH (n)
WHERE n.name = 'Ada Lovelace' OR n.title STARTS WITH 'Graphes en folie'
DETACH DELETE n
```

**20.** Les clés étrangères deviennent des relations. La table d'association `Inscription` devient une relation qui porte `annee` et `note`. Pour attacher d'autres données à une inscription (copies, jurys), il faudrait la réifier en nœud `(:Inscription)`.

| Relationnel | Graphe |
| --- | --- |
| `Etudiant`, `Cours`, `Enseignant` | nœuds `(:Etudiant)`, `(:Cours)`, `(:Enseignant)` |
| `Inscription(annee, note)` | `(:Etudiant)-[:INSCRIT {annee, note}]->(:Cours)` |
| `Prerequis` | `(:Cours)-[:REQUIERT]->(:Cours)` |
| `Cours.enseignant_id` | `(:Enseignant)-[:ENSEIGNE]->(:Cours)` |

```cypher
// 2) prérequis directs et indirects, à toute profondeur
MATCH (:Cours {code: 'M2-GRAPH'})-[:REQUIERT]->+(p:Cours)
RETURN DISTINCT p.code, p.intitule

// 3) inscrits à qui il manque un prérequis direct validé
MATCH (e:Etudiant)-[:INSCRIT]->(c:Cours {code: 'M2-GRAPH'})-[:REQUIERT]->(p:Cours)
WHERE NOT EXISTS { (e)-[i:INSCRIT]->(p) WHERE i.note >= 10 }
RETURN e.nom AS etudiant, collect(p.code) AS prerequis_manquants
```

4. En SQL, la profondeur de la chaîne de prérequis n'est pas connue à l'avance. Il faut une requête récursive (`WITH RECURSIVE`) qui refait une jointure à chaque niveau. En Cypher, le quantificateur `+` suffit, et chaque saut suit directement un pointeur stocké avec le nœud (*index-free adjacency*).
