#!/bin/bash

set -e

cd "$(dirname "$0")/.."

echo "========== CONTENEURS DOCKER =========="

docker compose ps

echo "========== MASTER =========="

docker compose exec -T master jps

echo "========== WORKER 1 =========="

docker compose exec -T worker1 jps

echo "========== WORKER 2 =========="

docker compose exec -T worker2 jps

echo "========== RAPPORT HDFS =========="

docker compose exec -T master hdfs dfsadmin -report

echo "========== NOEUDS YARN =========="

docker compose exec -T master yarn node -list

echo "Verification terminee."