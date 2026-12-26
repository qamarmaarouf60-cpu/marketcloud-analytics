# Dashboard — MarketCloud Analytics

## Objectif

Visualiser les résultats des traitements distribués
et superviser le cluster Hadoop.

## Technologies

- Python
- Streamlit
- Pandas
- Plotly
- Docker Compose
- API REST Hadoop
- Bash
- CSS

## Fonctionnalités

- Indicateurs clés de performance commerciale.
- Analyse des ventes par ville.
- Évolution mensuelle du chiffre d'affaires.
- Classement des produits.
- Analyse des campagnes marketing.
- Filtres interactifs.
- Téléchargement des résultats CSV.
- Supervision HDFS et YARN.
- Visualisation du benchmark.

## Architecture

HDFS -> Export Bash -> Fichiers TSV -> Pandas -> Streamlit

Les fichiers exportés sont stockés dans le dossier results/.

Le conteneur Dashboard accède à ce dossier en lecture seule.

## Pages

- app.py : accueil et indicateurs globaux.
- 1_Sales.py : analyse des ventes.
- 2_Products.py : analyse des produits.
- 3_Campaigns.py : analyse des campagnes marketing.
- 4_Cluster.py : supervision Hadoop.

## Exportation des résultats

```bash
bash dashboard/export_results.sh
```

## Déploiement

```bash
docker compose --profile dashboard up -d --build dashboard
```

Le dashboard est accessible sur :

http://localhost:8501

## Tests

```bash
python -m unittest discover -s tests -p test_dashboard.py -v
```

Les tests utilisent des fichiers temporaires et des
réponses API simulées.

## État

Module développé.

La validation des tests unitaires et de l'intégration
Docker/Hadoop doit être effectuée sur le PC hébergeant
le cluster.