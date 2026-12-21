#!/bin/bash

set -e

cd "$(dirname "$0")/.."

export MSYS_NO_PATHCONV=1

SOURCE="${1:-/workspace/processing/data/processed/transactions.csv}"
DESTINATION="/marketcloud/input"

echo "Verification du fichier source..."

docker compose exec -T master test -f "$SOURCE"

echo "Creation du repertoire HDFS..."

docker compose exec -T master \
    hdfs dfs -mkdir -p "$DESTINATION"

echo "Importation des donnees..."

docker compose exec -T master \
    hdfs dfs -put -f \
    "$SOURCE" "$DESTINATION/transactions.csv"

echo "Verification des fichiers importes..."

docker compose exec -T master \
    hdfs dfs -ls "$DESTINATION"

echo "Importation HDFS terminee."