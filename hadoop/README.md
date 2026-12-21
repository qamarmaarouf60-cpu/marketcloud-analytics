# Hadoop Cluster — MarketCloud Analytics

## Objectif

Mettre en place un cluster Hadoop distribué permettant
de stocker et de traiter les données marketing.

## Technologies

- Apache Hadoop 3.4.3
- OpenJDK 11
- HDFS
- YARN
- MapReduce
- Docker Compose
- XML
- Bash

## Architecture

Le cluster est composé de trois conteneurs :

| Conteneur | Services |
|-----------|----------|
| master | NameNode, ResourceManager |
| worker1 | DataNode, NodeManager |
| worker2 | DataNode, NodeManager |

## Configuration

- core-site.xml : configuration générale de Hadoop.
- hdfs-site.xml : stockage distribué et réplication.
- yarn-site.xml : gestion des ressources.
- mapred-site.xml : exécution MapReduce.
- hadoop-env.sh : variables d'environnement.
- workers : identification des Workers.

## Scripts

- start_cluster.sh : démarrage du cluster.
- stop_cluster.sh : arrêt du cluster.
- check_cluster.sh : supervision.
- import_hdfs.sh : importation des données dans HDFS.

## Interfaces web

- HDFS : http://localhost:9870
- YARN : http://localhost:8088

## Réplication

Le facteur de réplication HDFS est fixé à 2.

## Tests prévus

- Vérification des processus Hadoop.
- Vérification des deux DataNodes et NodeManagers.
- Lecture et écriture dans HDFS.
- Réplication des blocs.
- Exécution distribuée de WordCount.
- Tolérance à la panne d'un Worker.

## État

Configuration et scripts préparés.
Validation technique à effectuer sur le PC disposant
de l'infrastructure Docker fonctionnelle.