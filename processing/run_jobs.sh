#!/bin/bash

set -euo pipefail

cd "$(dirname "$0")/.."

export MSYS_NO_PATHCONV=1

STREAMING_JAR="/opt/hadoop/share/hadoop/tools/lib/hadoop-streaming-3.4.3.jar"

INPUT="/marketcloud/input/transactions.csv"

OUTPUT_ROOT="/marketcloud/output"

SCRIPTS_ROOT="/workspace/processing/mapreduce"

JOBS=(
    "revenue_by_city"
    "sales_by_product"
    "monthly_sales"
    "campaign_performance"
)

OVERWRITE="${1:-}"

if [[ -n "$OVERWRITE" && "$OVERWRITE" != "--overwrite" ]]; then
    echo "Usage : bash processing/run_jobs.sh [--overwrite]"
    exit 1
fi

echo "========== MARKETCLOUD ANALYTICS =========="

echo "Verification du fichier source HDFS..."

docker compose exec -T master hdfs dfs -test -f "$INPUT"

echo "Verification de Hadoop Streaming..."

docker compose exec -T master test -f "$STREAMING_JAR"

# Verification des scripts et des dossiers de sortie
for JOB in "${JOBS[@]}"; do

    docker compose exec -T master \
        test -f "$SCRIPTS_ROOT/$JOB/mapper.py"

    docker compose exec -T master \
        test -f "$SCRIPTS_ROOT/$JOB/reducer.py"

    if docker compose exec -T master \
        hdfs dfs -test -e "$OUTPUT_ROOT/$JOB"; then

        if [[ "$OVERWRITE" != "--overwrite" ]]; then
            echo "Le resultat $JOB existe deja."
            echo "Utilisez --overwrite pour le recalculer."
            exit 1
        fi

    fi

done

START_TOTAL=$(date +%s)

run_job() {

    local JOB="$1"

    local MAPPER="$SCRIPTS_ROOT/$JOB/mapper.py"
    local REDUCER="$SCRIPTS_ROOT/$JOB/reducer.py"

    local OUTPUT="$OUTPUT_ROOT/$JOB"

    echo ""
    echo "========== JOB : $JOB =========="

    # Suppression de l'ancien resultat si autorisee
    if docker compose exec -T master \
        hdfs dfs -test -e "$OUTPUT"; then

        docker compose exec -T master \
            hdfs dfs -rm -r "$OUTPUT"

    fi

    local START=$(date +%s)

    # Execution Hadoop Streaming
    docker compose exec -T master \
        hadoop jar "$STREAMING_JAR" \
        -D "mapreduce.job.name=$JOB" \
        -D mapreduce.job.reduces=1 \
        -files "$MAPPER,$REDUCER" \
        -mapper "python3 mapper.py" \
        -reducer "python3 reducer.py" \
        -input "$INPUT" \
        -output "$OUTPUT"

    # Verification du succes
    docker compose exec -T master \
        hdfs dfs -test -f "$OUTPUT/_SUCCESS"

    local END=$(date +%s)

    echo "Job termine avec succes : $JOB"
    echo "Duree : $((END - START)) secondes"

    echo "Resultats :"

    docker compose exec -T master \
        hdfs dfs -cat "$OUTPUT/part-00000"
}

# Execution des quatre traitements
for JOB in "${JOBS[@]}"; do

    run_job "$JOB"

done

END_TOTAL=$(date +%s)

echo ""
echo "========== BILAN FINAL =========="
echo "Nombre de jobs reussis : ${#JOBS[@]}/4"
echo "Duree totale : $((END_TOTAL - START_TOTAL)) secondes"
echo "Tous les traitements sont termines."