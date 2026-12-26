#!/bin/bash

set -euo pipefail

cd "$(dirname "$0")/.."

export MSYS_NO_PATHCONV=1

HDFS_ROOT="/marketcloud/output"

RESULTS_DIR="./results"

JOBS=(
    "revenue_by_city"
    "sales_by_product"
    "monthly_sales"
    "campaign_performance"
)

echo "========== MARKETCLOUD ANALYTICS =========="
echo "Exportation des resultats MapReduce..."

mkdir -p "$RESULTS_DIR"

# Repertoire temporaire pour preparer les fichiers
TEMP_DIR=$(mktemp -d "$RESULTS_DIR/.export.XXXXXX")

trap 'rm -rf "$TEMP_DIR"' EXIT

for JOB in "${JOBS[@]}"; do

    echo ""
    echo "Exportation : $JOB"

    # Verification du succes du traitement
    docker compose exec -T master \
        hdfs dfs -test -f "$HDFS_ROOT/$JOB/_SUCCESS"

    # Exportation des resultats HDFS
    docker compose exec -T master \
        hdfs dfs -cat "$HDFS_ROOT/$JOB/part-00000" \
        > "$TEMP_DIR/$JOB.tsv"

    # Verification du fichier exporte
    if [[ ! -s "$TEMP_DIR/$JOB.tsv" ]]; then

        echo "Erreur : fichier $JOB.tsv vide."
        exit 1

    fi

    echo "Exportation reussie : $JOB.tsv"

done

# Publication apres verification des quatre fichiers
for JOB in "${JOBS[@]}"; do

    mv -f \
        "$TEMP_DIR/$JOB.tsv" \
        "$RESULTS_DIR/$JOB.tsv"

done

echo ""
echo "========== RESULTATS EXPORTES =========="

ls -lh "$RESULTS_DIR"

echo ""
echo "Exportation terminee avec succes."
echo "Le dashboard peut maintenant lire les resultats."