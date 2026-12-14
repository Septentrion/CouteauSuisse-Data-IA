# Mémento Cypher et Neo4j

Dec 13, 2026 · @Michel Cadennes

Ce mémento rassemble la syntaxe Cypher 25 et les commandes Neo4j les plus utiles pour le cours et le TP. Les exemples utilisent les jeux *Movies* et *OpenFlights*.

## Motifs

| Syntaxe | Sens |
| --- | --- |
| `(n)` | un nœud, lié à la variable `n` |
| `(:Person)` | un nœud de label `Person`, sans variable |
| `(p:Person {name: 'Tom Hanks'})` | label et propriété |
| `(n:Person\|Movie)`, `(n:!Movie)`, `(n:A&B)` | expressions de labels : ou, non, et |
| `(m:Movie WHERE m.released > 2000)` | filtre dans le motif |
| `(a)-[r:ACTED_IN]->(m)` | relation orientée, typée, nommée `r` |
| `(a)-[:ACTED_IN\|DIRECTED]-(m)` | plusieurs types, sens indifférent |
| `(a)-->(b)`, `(a)--(b)` | relation de type quelconque |
| `(a)-->(m)<--(b)` | chaîne de motifs |
| `MATCH (a)-->(b), (c)-->(d)` | plusieurs motifs : attention au produit cartésien s'ils ne partagent aucune variable |

Dans un même `MATCH`, une relation n'est jamais parcourue deux fois. Les labels, types et noms de propriétés sont sensibles à la casse ; les mots-clés ne le sont pas.

## Lire

| Clause | Rôle | Exemple |
| --- | --- | --- |
| `MATCH` | trouve les occurrences d'un motif | `MATCH (p:Person)-[:ACTED_IN]->(m)` |
| `OPTIONAL MATCH` | garde la ligne, `null` si absent (LEFT JOIN) | `OPTIONAL MATCH (m)<-[r:REVIEWED]-()` |
| `WHERE` | filtre | `WHERE m.released >= 2000 AND p.born IS NOT NULL` |
| `RETURN` | projette ; regroupe sur les colonnes non agrégées | `RETURN p.name AS nom, count(m) AS nb` |
| `RETURN DISTINCT` | dédoublonne | `RETURN DISTINCT m.title` |
| `WITH` | enchaîne les étapes, filtre après agrégation (HAVING) | `WITH p, count(m) AS nb WHERE nb > 3` |
| `ORDER BY` · `SKIP` · `LIMIT` | tri et pagination (`null` en dernier en ordre croissant) | `ORDER BY nb DESC, nom SKIP 10 LIMIT 10` |
| `UNWIND` | déplie une liste en lignes | `UNWIND $lignes AS l` |
| `UNION` / `UNION ALL` | concatène deux requêtes aux mêmes colonnes | `RETURN a.name AS n UNION RETURN b.title AS n` |
| `CALL (x) { … }` | sous-requête exécutée pour chaque ligne | `CALL (p) { MATCH (p)-->(m) RETURN count(m) AS c }` |

**Opérateurs de filtre** : `=`, `<>`, `<`, `>=`, `AND`, `OR`, `XOR`, `NOT`, `IN […]`, `IS NULL`, `IS NOT NULL`, `STARTS WITH`, `ENDS WITH`, `CONTAINS`, `=~ '(?i)tom.*'` (expression régulière), comparaisons enchaînées `1990 <= x <= 1999`.

**Sous-requêtes dans une expression**

| Forme | Renvoie | Exemple |
| --- | --- | --- |
| `EXISTS { motif }` | booléen | `WHERE NOT EXISTS { (p)-[:DIRECTED]->() }` |
| `COUNT { motif }` | entier | `RETURN COUNT { (m)<-[:ACTED_IN]-() } AS acteurs` |
| `COLLECT { MATCH … RETURN x }` | liste | `COLLECT { MATCH (p)-->(m:Movie) RETURN m.title }` |
| `[(a)-->(b) WHERE … \| b.name]` | liste (compréhension de motif) | `[(p)-[:ACTED_IN]->(m) \| m.title]` |
| `CASE WHEN … THEN … ELSE … END` | valeur conditionnelle | `CASE WHEN m.released < 2000 THEN 'ancien' ELSE 'récent' END` |

## Écrire

| Clause | Rôle | Exemple |
| --- | --- | --- |
| `CREATE` | crée toujours (risque de doublons) | `CREATE (:Person {name: 'Ada'})` |
| `MERGE` | trouve le motif **entier** ou le crée entier | `MERGE (p:Person {name: $nom})` |
| `ON CREATE SET` / `ON MATCH SET` | après un `MERGE`, selon le cas | `ON CREATE SET p.cree = datetime()` |
| `SET` | propriété, label, ou plusieurs propriétés | `SET p.age = 30, p:Acteur` · `SET p += {ville: 'Brest'}` |
| `REMOVE` | retire une propriété ou un label | `REMOVE p.age, p:Acteur` |
| `DELETE` | supprime un nœud sans relation, ou une relation | `MATCH ()-[r:FOLLOWS]->() DELETE r` |
| `DETACH DELETE` | supprime un nœud et ses relations | `MATCH (p:Person {name: 'Ada'}) DETACH DELETE p` |
| `FOREACH` | écrit pour chaque élément d'une liste | `FOREACH (t IN $tags \| MERGE (:Tag {nom: t}))` |

**Règle d'or du `MERGE`** : un `MERGE` par nœud, sur sa clé seulement, puis un `MERGE` pour la relation.

```cypher
MERGE (a:Person {name: $acteur})
MERGE (m:Movie {title: $film}) ON CREATE SET m.released = $annee
MERGE (a)-[:ACTED_IN]->(m)
```

**Importer**

```cypher
// fichier du dossier import/ (ou URL https://), une ligne par enregistrement, valeurs en texte
LOAD CSV WITH HEADERS FROM 'file:///airports.csv' AS row
CALL (row) {
  MERGE (a:Airport {iata: row.iata})
  SET a.altitude = toInteger(row.altitude),
      a.location = point({latitude: toFloat(row.lat), longitude: toFloat(row.lon)})
} IN TRANSACTIONS OF 2000 ROWS

// lots envoyés depuis un programme
UNWIND $lignes AS l
MERGE (a:Airline {id: l.id}) SET a.name = l.name
```

`CALL { … } IN TRANSACTIONS` valide par lots ; il doit être lancé en transaction implicite (`session.run` en Python, ou tel quel dans le Browser).

## Chemins

| Syntaxe | Sens |
| --- | --- |
| `(a)-[:R]->{2}(b)` | exactement 2 sauts |
| `(a)-[:R]->{1,3}(b)` | de 1 à 3 sauts (motif quantifié, norme GQL) |
| `(a)-[:R]->+(b)` · `(a)-[:R]->*(b)` | 1 saut ou plus · 0 ou plus |
| `(a)-[:R*1..3]->(b)` | ancienne syntaxe, toujours acceptée |
| `(a) (()-[r:R]->() WHERE r.w > 1)+ (b)` | condition sur chaque saut |
| `MATCH p = SHORTEST 1 (a)-[:R]->+(b)` | un plus court chemin (en nombre de sauts) |
| `MATCH p = SHORTEST 3 (a)-[:R]->+(b)` | les 3 plus courts chemins |
| `MATCH p = ALL SHORTEST (a)-[:R]->+(b)` | tous les plus courts |
| `MATCH p = ANY (a)-[:R]->+(b)` | un chemin quelconque |
| `shortestPath((a)-[*]-(b))` · `allShortestPaths(…)` | anciennes fonctions, toujours acceptées |

| Fonction | Renvoie |
| --- | --- |
| `length(p)` | nombre de relations du chemin |
| `nodes(p)` · `relationships(p)` | listes des nœuds, des relations |
| `[n IN nodes(p) \| n.name]` | liste d'une propriété le long du chemin |
| `reduce(s = 0.0, r IN relationships(p) \| s + r.distance_km)` | coût total du chemin |

Bornez toujours un motif de longueur variable, ou utilisez un sélecteur `SHORTEST` : le nombre de chemins croît de façon exponentielle avec la longueur. Pour un plus court chemin **pondéré** (distance, coût), utilisez GDS (Dijkstra, A\*).

## Fonctions

| Famille | Fonctions | Exemple |
| --- | --- | --- |
| Agrégation | `count(x)`, `count(*)`, `count(DISTINCT x)`, `sum`, `avg`, `min`, `max`, `collect`, `stDev`, `percentileCont`, `percentileDisc` | `collect(DISTINCT m.title)[..5]` |
| Listes | `size`, `head`, `last`, `tail`, `range`, `reverse`, `reduce`, `isEmpty`, `l[0]`, `l[-1]`, `l[1..3]`, `x IN l` | `range(1, 10, 2)` → \[1, 3, 5, 7, 9\] |
| Compréhension de liste | `[x IN l WHERE cond \| expr]` | `[n IN nodes(p) WHERE n:Movie \| n.title]` |
| Prédicats sur liste | `all`, `any`, `none`, `single` | `all(r IN relationships(p) WHERE r.nb_airlines >= 2)` |
| Chaînes | `toUpper`, `toLower`, `trim`, `ltrim`, `rtrim`, `substring(s, début, long)`, `left`, `right`, `replace`, `split`, `size`, `reverse`, `+` (concaténation) | `split('a,b,c', ',')` → \['a', 'b', 'c'\] |
| Nombres | `abs`, `round(x, décimales)`, `ceil`, `floor`, `sqrt`, `exp`, `log`, `sign`, `rand` | `round(avg(r.rating), 2)` |
| Conversion | `toInteger`, `toFloat`, `toBoolean`, `toString`, `toIntegerOrNull`, `coalesce` | `coalesce(p.born, 'inconnu')` |
| Dates et durées | `date()`, `datetime()`, `localdatetime()`, `time()`, `duration('P1Y2M')`, `duration.between(a, b)`, `date.truncate('month', d)`, `.year`, `.month`, `.day` | `date('2026-12-13') + duration('P7D')` |
| Espace | `point({latitude, longitude})`, `point({x, y})`, `point.distance(a, b)` (mètres), `point.withinBBox(p, basGauche, hautDroit)` | `point.distance(a.location, b.location) / 1000` |
| Graphe | `elementId(n)`, `labels(n)`, `type(r)`, `keys(n)`, `properties(n)`, `startNode(r)`, `endNode(r)` | `RETURN type(r), count(*)` |
| Divers | `randomUUID()`, `timestamp()` | `SET n.uid = randomUUID()` |

Les fonctions d'agrégation ignorent `null` : `count(x)` ne compte que les valeurs non nulles, `count(*)` compte les lignes. Un calcul avec `null` donne `null`. L'ancienne fonction `id(n)` est dépréciée : utilisez `elementId(n)`, ou mieux une propriété clé à vous.

## Schéma et performances

| Commande | Effet |
| --- | --- |
| `CREATE CONSTRAINT nom IF NOT EXISTS FOR (p:Person) REQUIRE p.name IS UNIQUE` | unicité, et index associé |
| `… REQUIRE p.name IS NOT NULL` · `… REQUIRE p.born IS :: INTEGER` | existence, type (Enterprise) |
| `CREATE INDEX nom IF NOT EXISTS FOR (m:Movie) ON (m.released)` | index range (égalité, intervalles, tri) |
| `CREATE TEXT INDEX … ON (m.title)` | recherches `CONTAINS`, `ENDS WITH` |
| `CREATE POINT INDEX … ON (a.location)` | requêtes spatiales |
| `CREATE FULLTEXT INDEX nom FOR (m:Movie) ON EACH [m.title, m.tagline]` | plein texte (Lucene), via `db.index.fulltext.queryNodes` |
| `CREATE VECTOR INDEX nom FOR (a:Airport) ON a.embedding OPTIONS {…}` (exemple complet ci-dessous) | plus proches voisins, via la clause `SEARCH` |
| `SHOW CONSTRAINTS` · `SHOW INDEXES` · `DROP INDEX nom` · `DROP CONSTRAINT nom` | inspecter, supprimer |
| `CALL db.awaitIndexes()` | attendre que les index soient prêts |
| `EXPLAIN requête` | plan d'exécution prévu, sans exécuter |
| `PROFILE requête` | exécute et compte les *db hits* par opérateur |

**Recherche vectorielle (Cypher 25, Neo4j 2026.01 et plus)**

```cypher
CREATE VECTOR INDEX fiche_aeroport IF NOT EXISTS
FOR (a:Airport) ON a.embedding
OPTIONS { indexConfig: { `vector.dimensions`: 384, `vector.similarity_function`: 'cosine' } }

MATCH (a:Airport)
  SEARCH a IN (VECTOR INDEX fiche_aeroport FOR $vecteur LIMIT 5) SCORE AS score
RETURN a.iata, score
```

**Dans un plan, à surveiller** : `AllNodesScan` ou `NodeByLabelScan` sur un gros volume (index manquant), `CartesianProduct` (motifs non reliés), `Eager` (lecture complète avant écriture, coûteux pour les gros imports). Passez toujours les valeurs en paramètres (`$nom`) : le plan est mis en cache et la requête est protégée contre l'injection.

## Neo4j Browser, APOC et GDS

**Browser et administration**

| Commande | Effet |
| --- | --- |
| `CALL db.schema.visualization()` | dessine le schéma (labels et types de relations) |
| `:param nom => 'Tom Hanks'` | définit un paramètre `$nom` dans le Browser |
| `:guide movies` (`:play movies` sur les anciennes versions) | charge le jeu d'exemple Movies |
| `CALL dbms.components()` | version et édition du serveur |
| `SHOW DATABASES` · `SHOW PROCEDURES` · `SHOW FUNCTIONS` | ce qui est disponible |
| `SHOW TRANSACTIONS` · `TERMINATE TRANSACTION 'id'` | requêtes en cours, et en arrêter une |
| `docker exec -it neo4j-tp cypher-shell -u neo4j -p …` | console Cypher en ligne de commande |

**APOC (procédures utilitaires)**

| Procédure | Effet |
| --- | --- |
| `CALL apoc.meta.data()` | schéma détaillé : labels, propriétés, types |
| `CALL apoc.periodic.iterate('MATCH … RETURN n', 'SET n.x = 1', {batchSize: 10000})` | traitement massif par lots |
| `CALL apoc.load.json('https://…')` | lire un document JSON |
| `apoc.coll.sort(l)`, `apoc.text.join(l, ', ')`, `apoc.date.format(ts)` | fonctions sur listes, texte, dates |

**GDS (Graph Data Science)** : projeter, exécuter (`stream`, `stats`, `mutate`, `write`), libérer.

| Procédure | Usage |
| --- | --- |
| `gds.graph.project('g', 'Airport', {CONNECTS: {properties: 'distance_km'}})` | projeter un graphe en mémoire |
| `gds.graph.list()` · `gds.graph.drop('g')` | lister, libérer les projections |
| `gds.pageRank` · `gds.betweenness` · `gds.degree` | centralité |
| `gds.louvain` · `gds.leiden` · `gds.wcc` | communautés, composantes connexes |
| `gds.shortestPath.dijkstra` · `gds.shortestPath.astar` · `gds.shortestPath.yens` | plus courts chemins pondérés |
| `gds.nodeSimilarity` · `gds.knn` | similarité entre nœuds |
| `gds.fastRP` · `gds.node2vec` · `gds.beta.graphSage` | plongements de nœuds |
| `gds.util.asNode(nodeId)` · `gds.util.asNodes(ids)` | revenir aux nœuds de la base |

```cypher
CALL gds.pageRank.stream('g')
YIELD nodeId, score
RETURN gds.util.asNode(nodeId).iata AS aeroport, score
ORDER BY score DESC LIMIT 10
```

## Pilote Python

```python
from neo4j import GraphDatabase, RoutingControl, Result

driver = GraphDatabase.driver("neo4j://localhost:7687", auth=("neo4j", "graphes2026"))
driver.verify_connectivity()

# lecture : records, résumé, colonnes
records, summary, keys = driver.execute_query(
    "MATCH (p:Person {name: $nom})-[:ACTED_IN]->(m) RETURN m.title AS titre",
    {"nom": "Tom Hanks"}, database_="neo4j", routing_=RoutingControl.READ)
titres = [r["titre"] for r in records]

# directement en DataFrame pandas
df = driver.execute_query("MATCH (m:Movie) RETURN m.title, m.released",
                          database_="neo4j", result_transformer_=Result.to_df)

# plusieurs requêtes dans une même transaction (rejouée si erreur transitoire)
def ajouter(tx, nom, film):
    tx.run("MERGE (p:Person {name: $n})", n=nom)
    tx.run("MATCH (p:Person {name: $n}), (m:Movie {title: $f}) MERGE (p)-[:ACTED_IN]->(m)",
           n=nom, f=film)

with driver.session(database="neo4j") as session:
    session.execute_write(ajouter, "Ada Lovelace", "The Matrix")
    session.run("MATCH (n:Brouillon) CALL (n) { DETACH DELETE n } IN TRANSACTIONS OF 10000 ROWS")  # implicite

driver.close()
```

| À retenir | Pourquoi |
| --- | --- |
| Un seul `driver` par application | il gère le pool de connexions |
| Toujours des paramètres (`$nom`) | cache des plans, pas d'injection |
| `execute_query` pour une requête | transaction gérée, rejouée automatiquement |
| `session.execute_read` / `execute_write` | plusieurs requêtes, tout ou rien |
| `session.run` | transaction implicite, requise pour `IN TRANSACTIONS` |
| `summary.counters` · `summary.profile` · `summary.query_type` | ce qui a changé, plan mesuré, type de requête (`r`, `rw`, `w`, `s`) |

Références : [manuel Cypher 25](https://neo4j.com/docs/cypher-manual/25/), [aide-mémoire Cypher](https://neo4j.com/docs/cypher-cheat-sheet/current/), [pilote Python](https://neo4j.com/docs/python-manual/current/), [Graph Data Science](https://neo4j.com/docs/graph-data-science/current/), [APOC](https://neo4j.com/docs/apoc/current/).
