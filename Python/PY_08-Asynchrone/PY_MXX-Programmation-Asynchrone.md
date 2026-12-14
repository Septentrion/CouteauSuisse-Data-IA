# Fondements des programmes parallèles et concurrents


## Introduction

La plupart des programmes que nousécrivons sont fondamentalement **synchrones**,
Il s'exécutent de manière linéaire, hormis les structures de contrôle qui permettent d'agir sur les séquences d'instructions.
Néanmoins, chaque instruction est exécutée dans un **ordre total** (comme les nombres sont eux-mêmes totalement ordonnés).

Mais les systèmes d'exploitation sont depuis très longtemps **multi-tâches**.
Ils sont capables d'exécuter plusieurs programmes simultanément, ou du moins de donnéer l'illusion de cette simultanéité.
L'apparition de micro-processeurs multi-cœurs aencore accentué cette capacité des oridinateurs à faire plusieurs choses à la fois.

On peut regrouper les choses en trois grandes catégories :
- la programmation aynschrone
- la programmation concurrente
- la programmation parallèle

## Architecture des ordinateurs

Il existe quatre grands modèles d'exécution des programmes, qui peuvent se représenter dans un carré, entre les instructions et les données

### SISD

La première possibilité s'appelle **Single Instruction Single Data**.
C'est le modèle séquentiel traditionnel.
L'ordinateur exécute une instruction sur une donnée.
Par exemple, si vous voulez multiplier par 2 tous les éléments d'un tableau, vous devrez faire une boucle pour traiter successivement chacun de ces éléments.
L'instruction unique est la multiplication et la donnée l'élément deu tableau 
C'est la manière la plus simple de représenter un calcul

### SIMD

Une seconde possibilité s'appelle **Single Intruction Multiple Data**.
C'est ce que l'on appelle les architectures vectorielles.
En particulier, les cartes graphiques (GPU) utilisent beaucoup cette architecture pour accélérer les traitement des images.
Dans ce cadre, les micro-processeurs exécutent toujours une instruction à la fois, mais sur un vecteur de données.
Si vous souhaitez multiplier par 2 tous les éléments d'un tableau, vous n'aurez plus besoin d'une boucle car le traitement va être parallélisé.

### MISD

La troisième possibilité est **Multiple Instruction Single Data**
Dans cette perspective, il s'agit d'applicauer simultanément plusieurs calculs sur la même donnée.
C'est une architecture peu courante, mais que l'on trouve dans des applications nécessitant de la redondance.

### MIMD

La dernière possibilité est **Multiple Instruction Multiple Data**.
Dans ce modèle, différents processeurs exécutent de manière indépendante des instructions sur des jeux de données.
Les calculateurs parallèles modernes sont maintenant très majoritairement MIMD.
Cela pose naturellement des problèmes de conception aigüs, en particulier du point de vue de la gestion de la mémoire.
On doit s'assurer que les données restent cohérentes bien que manipulées par différents processeurs.
L'architecture MIMD est très liée à la notion de « _grid computing_ »


## Systèmes d'exploitation

En dehors des architectures matérielles rendant possibles différentes formes de parallélisme, les logiciels doivent aussi mettre en œuvre leurs propres méthodes pour les exploiter.
Depuis longtemps, les systèmes d'exploitation font cela de manière native.
Un système d'exploitation est, en particulier, conçu pour gérer des **processus**.

### Processus

Un processus peut être défini comme un espace de la machine regroupant des ressources, en particulier un espace mémoire comprenant :
- une plage de mémoire pour le code exécutable
- un plage de mémoire en accès aléatoire, nommée **tas** (_heap_ en anglais)
- une plage dé mémoire consacrée aux contextes d'exécution des fonctions, apelée **pile** (_stack_ en anglais)

Les processus représentant différents programmes sont isolés les un des autres et ne peuvent (en théorie) pas accéder directement les uns aux autres.

Pour communiquer entre eux, les processus empruntent des tchniques particulières comme les « **sockets** » ou les ou des bus de communication.

Le système d'exploitation maintient un superviseur (ou _scheduler_ en anglais) dont le rôle est d'attribuer à chaque processus du temps de calcul.
Cela se fait de manière **préemptive**.
C'est-à-dire que le superviseur interrompt un processus en un point arbitraire de son exécution pour donner la main à un autre processus.
En particulier, un processus peut être interrompu au milieu d'une instruction (comme x := x + 1, par exemple).
Le travail du superviseur est basé sur des interrupetions matérielles, qui gèrent les signaux électroniques venant notamment de l'horloge interne de l'ordinateur.

Les processus sont des objets lourds et les passage d'un processusà un autre peut prendre du temps, pour restaurer les contextes d'exécution, par exsmple.
Il faut compter égalemnet que les ordinateurs modernes utilisent massivment des techniques de « _swap_ » qui consistent à utiliser temporairement des parties de disque dur pour stocker des données de processus non actifs. Cela peut encore ralentir la tâche du superviseur.


### Threads


 

## Sources

- []()
