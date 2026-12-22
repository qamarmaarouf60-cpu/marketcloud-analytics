# Data & MapReduce — MarketCloud Analytics

## Objectif

Ce module assure la génération, le nettoyage et l'analyse
distribuée des transactions commerciales.

## Technologies

- Python
- Faker
- Hadoop Streaming
- MapReduce
- HDFS
- YARN
- Docker Compose
- Unittest

## Dataset

Le dataset contient des transactions commerciales fictives.

Colonnes :

- transaction_id
- date
- customer_id
- city
- product
- category
- quantity
- unit_price
- campaign

## Génération des données

```bash
python processing/data/generate_data.py --rows 10000
```

## Nettoyage des données

```bash
python processing/data/clean_data.py
```

Le fichier nettoyé est enregistré dans :

processing/data/processed/transactions.csv

## Importation HDFS

```bash
bash hadoop/import_hdfs.sh
```

Les transactions sont stockées dans :

/marketcloud/input/transactions.csv

## Traitements MapReduce

| Traitement | Indicateurs |
|---|---|
| revenue_by_city | Chiffre d'affaires par ville |
| sales_by_product | Quantité et CA par produit |
| monthly_sales | Quantité et CA par mois |
| campaign_performance | Transactions, quantité et CA par campagne |

## Exécution automatique

```bash
bash processing/run_jobs.sh --overwrite
```

L'option --overwrite remplace les anciens résultats.

Les résultats sont enregistrés dans :

/marketcloud/output/

## Format des résultats

Les fichiers de résultats utilisent des tabulations
comme séparateurs, sans ligne d'en-tête.

- revenue_by_city : city, revenue
- sales_by_product : product, quantity, revenue
- monthly_sales : month, quantity, revenue
- campaign_performance : campaign, transactions, quantity, revenue

Les montants sont exprimés en MAD.

## Résultats sur 10 000 transactions

- Transactions : 10 000
- Quantité totale : 30 048
- Chiffre d'affaires : 53 803 700 MAD
- Nombre de villes : 10
- Nombre de produits : 12
- Nombre de mois : 24
- Nombre de groupes marketing : 5

## Benchmark

```bash
python processing/benchmark.py --sizes 10000 100000
```

| Transactions | Temps local | Temps Hadoop | Speedup |
|---:|---:|---:|---:|
| 10000 | 0.559 s | 27.976 s | 0.020 |
| 100000 | 1.024 s | 25.745 s | 0.040 |

Les résultats locaux et distribués sont identiques.

Hadoop présente un coût de démarrage supérieur sur
les petits volumes de données.

Ces mesures ont été réalisées sur une seule machine
physique hébergeant trois conteneurs Docker.

## Tests unitaires

```bash
python -m unittest discover -s tests -p test_processing.py -v
```

Résultat : 6 tests réussis.

## État

Module développé et validé.
Prêt pour son intégration avec le dashboard Streamlit.