#!/bin/bash

set -e

echo "Verification de Docker..."
docker --version
docker compose version

echo "Validation de Docker Compose..."
docker compose config --quiet

echo "Verification des conteneurs..."
docker compose ps

echo "Test de communication avec Worker 1..."
docker compose exec -T master ping -c 3 worker1

echo "Test de communication avec Worker 2..."
docker compose exec -T master ping -c 3 worker2

echo "Verification des volumes..."
docker volume ls

echo "Verification du reseau..."
docker network inspect marketcloud-network

echo "Tous les tests Docker ont reussi."