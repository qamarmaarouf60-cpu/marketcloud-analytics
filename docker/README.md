# Docker Infrastructure — MarketCloud Analytics

## Objectif

Mettre en place une infrastructure conteneurisée pour
héberger un cluster Apache Hadoop et un dashboard analytique.

## Technologies

- Docker
- Docker Compose
- Ubuntu 22.04
- OpenJDK 11
- Apache Hadoop 3.4.3
- Python
- Streamlit

## Architecture

- master : NameNode et ResourceManager
- worker1 : DataNode et NodeManager
- worker2 : DataNode et NodeManager
- dashboard : interface analytique Streamlit

## Réseau

Les conteneurs communiquent via un réseau bridge
nommé marketcloud-network.

## Volumes persistants

- namenode-data
- worker1-data
- worker2-data

## Tests réalisés

- Construction des images Hadoop et Dashboard
- Validation du fichier Docker Compose
- Démarrage des trois conteneurs Hadoop en mode idle
- Communication réseau entre les conteneurs
- Persistance des données après recréation du Worker 1
- Vérification des dépendances du Dashboard

Tous les tests de l'infrastructure locale ont réussi.

## Prochaine étape

Configurer HDFS, YARN et MapReduce afin de démarrer
le véritable cluster Hadoop.