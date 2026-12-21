#!/bin/bash

set -euo pipefail

ROLE="${1:-check}"

PIDS=()

# Arret propre des processus
cleanup() {
    for pid in "${PIDS[@]}"; do
        kill "$pid" 2>/dev/null || true
    done
    wait || true
}

trap cleanup EXIT
trap 'exit 0' TERM INT

case "$ROLE" in

    master)
        echo "Demarrage du Master Hadoop..."

        # Initialisation du NameNode au premier demarrage
        if [ ! -f /data/namenode/current/VERSION ]; then
            if [ -n "$(ls -A /data/namenode)" ]; then
                echo "Erreur : repertoire NameNode non vide."
                exit 1
            fi

            echo "Initialisation du NameNode..."
            hdfs namenode -format -nonInteractive
        fi

        hdfs namenode &
        PIDS+=("$!")

        yarn resourcemanager &
        PIDS+=("$!")

        wait -n "${PIDS[@]}"
        ;;

    worker)
        echo "Demarrage du Worker Hadoop..."

        hdfs datanode &
        PIDS+=("$!")

        yarn nodemanager &
        PIDS+=("$!")

        wait -n "${PIDS[@]}"
        ;;

    idle)
        echo "Conteneur pret pour les tests Docker"
        exec sleep infinity
        ;;

    check)
        echo "Verification de l'environnement Hadoop"

        hadoop version
        java -version
        python3 --version
        ;;

    *)
        exec "$@"
        ;;

esac