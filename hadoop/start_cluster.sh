#!/bin/bash

set -e

cd "$(dirname "$0")/.."

export MASTER_ROLE=master
export WORKER_ROLE=worker

echo "Preparation de l'image Hadoop..."

if ! docker image inspect marketcloud-hadoop:3.4.3 >/dev/null 2>&1; then
    docker build \
        -t marketcloud-hadoop:3.4.3 \
        -f docker/hadoop/Dockerfile .
fi

echo "Demarrage du cluster Hadoop..."

docker compose up -d --no-build master worker1 worker2

docker compose ps

echo "Demarrage des conteneurs termine."