# Architecture du cluster Hadoop

## HDFS

HDFS assure le stockage distribué des données.

Le NameNode gère les métadonnées et les DataNodes
stockent les blocs de données.

## YARN

YARN assure la gestion des ressources nécessaires
à l'exécution des applications distribuées.

Le ResourceManager coordonne les ressources et
les NodeManagers exécutent les tâches.

## MapReduce

MapReduce permet de traiter les données distribuées
en utilisant les phases Map, Shuffle et Reduce.

## Persistance

Les données Hadoop sont conservées dans les
volumes Docker persistants.

## Configuration retenue

- Un Master.
- Deux Workers.
- Facteur de réplication : 2.
- Hadoop : 3.4.3.
- Java : 11.
- Réseau : marketcloud-network.
- Port HDFS Web : 9870.
- Port YARN Web : 8088.

## Chemins HDFS

- Données d'entrée : /marketcloud/input/
- Résultats analytiques : /marketcloud/output/
- Tests techniques : /marketcloud/tests/

## Limites

Le cluster utilise un seul NameNode et ne possède
pas de mécanisme de haute disponibilité du Master.

La réplication protège les blocs contre la perte
d'un Worker lorsque les deux copies sont disponibles.