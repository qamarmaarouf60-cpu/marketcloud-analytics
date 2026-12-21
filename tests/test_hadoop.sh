#!/bin/bash

set -euo pipefail

cd "$(dirname "$0")/.."

echo "========== TEST DU CLUSTER =========="

docker compose exec -T master hdfs dfsadmin -report

docker compose exec -T master yarn node -list

echo "========== TEST HDFS ET MAPREDUCE =========="

docker compose exec -T master bash -s <<'EOF'

set -euo pipefail

TEST_ROOT="/marketcloud/tests/wordcount-$(date +%s)-$$"

INPUT="$TEST_ROOT/input"
OUTPUT="$TEST_ROOT/output"

LOCAL_FILE=$(mktemp)

cleanup() {
    rm -f "$LOCAL_FILE"
    hdfs dfs -rm -r -f "$TEST_ROOT" >/dev/null 2>&1 || true
}

trap cleanup EXIT

printf "hadoop docker hadoop marketcloud\n" > "$LOCAL_FILE"

echo "Creation du repertoire de test..."

hdfs dfs -mkdir -p "$INPUT"

echo "Importation du fichier..."

hdfs dfs -put "$LOCAL_FILE" "$INPUT/test.txt"

echo "Lecture des donnees..."

hdfs dfs -cat "$INPUT/test.txt"

echo "Verification des blocs HDFS..."

hdfs fsck "$INPUT" -files -blocks -locations

echo "Execution de MapReduce WordCount..."

hadoop jar \
    "$HADOOP_HOME/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.4.3.jar" \
    wordcount "$INPUT" "$OUTPUT"

echo "Resultats MapReduce :"

RESULT=$(hdfs dfs -cat "$OUTPUT/part-r-*")

printf '%s\n' "$RESULT"

printf '%s\n' "$RESULT" | grep -Fx $'docker\t1'
printf '%s\n' "$RESULT" | grep -Fx $'hadoop\t2'
printf '%s\n' "$RESULT" | grep -Fx $'marketcloud\t1'

echo "Test WordCount reussi."

EOF

echo "========== TESTS TERMINES =========="