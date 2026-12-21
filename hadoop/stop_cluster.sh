#!/bin/bash

set -e

cd "$(dirname "$0")/.."

echo "Arret du cluster Hadoop..."

docker compose stop master worker1 worker2

echo "Cluster arrete."
echo "Les volumes et les donnees sont conserves."