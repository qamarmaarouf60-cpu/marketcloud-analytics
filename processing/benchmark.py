import csv
import sys
import time
import uuid
import argparse
import tempfile
import subprocess

from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "processing" / "data"

RESULT_FILE = ROOT / "results" / "benchmark.csv"

STREAMING_JAR = (
    "/opt/hadoop/share/hadoop/tools/lib/"
    "hadoop-streaming-3.4.3.jar"
)

MAPPER = (
    "/workspace/processing/mapreduce/"
    "revenue_by_city/mapper.py"
)

REDUCER = (
    "/workspace/processing/mapreduce/"
    "revenue_by_city/reducer.py"
)


def execute(command, capture=False):

    return subprocess.run(
        command,
        cwd=ROOT,
        check=True,
        capture_output=capture
    )


def docker_exec(*args, capture=False):

    return execute(
        ["docker", "compose", "exec", "-T", "master", *args],
        capture=capture
    )


def benchmark(rows):

    print(f"\n========== BENCHMARK : {rows} TRANSACTIONS ==========")

    hdfs_root = f"/marketcloud/benchmark/{uuid.uuid4().hex}"

    hdfs_input = f"{hdfs_root}/transactions.csv"
    hdfs_output = f"{hdfs_root}/output"

    with tempfile.TemporaryDirectory(
        prefix="benchmark_",
        dir=DATA_DIR
    ) as temp:

        temp_dir = Path(temp)

        raw_file = temp_dir / "raw.csv"
        clean_file = temp_dir / "transactions.csv"

        container_file = (
            f"/workspace/processing/data/"
            f"{temp_dir.name}/transactions.csv"
        )

        # 1. Generation des donnees
        execute([
            sys.executable,
            str(DATA_DIR / "generate_data.py"),
            "--rows", str(rows),
            "--output", str(raw_file)
        ])

        # 2. Nettoyage
        execute([
            sys.executable,
            str(DATA_DIR / "clean_data.py"),
            "--input", str(raw_file),
            "--output", str(clean_file)
        ])

        file_size = clean_file.stat().st_size

        try:

            # 3. Importation HDFS
            docker_exec(
                "hdfs", "dfs", "-mkdir", "-p", hdfs_root
            )

            docker_exec(
                "hdfs", "dfs", "-put",
                container_file, hdfs_input
            )

            # 4. Traitement local
            print("Execution du traitement local...")

            start = time.perf_counter()

            local_result = docker_exec(
                "bash", "-o", "pipefail", "-c",
                f"python3 {MAPPER} < {container_file} "
                f"| LC_ALL=C sort | python3 {REDUCER}",
                capture=True
            ).stdout

            local_time = time.perf_counter() - start

            # 5. Traitement Hadoop MapReduce
            print("Execution du traitement distribue...")

            start = time.perf_counter()

            docker_exec(
                "hadoop", "jar", STREAMING_JAR,
                "-D", f"mapreduce.job.name=Benchmark_{rows}",
                "-D", "mapreduce.job.reduces=1",
                "-files", f"{MAPPER},{REDUCER}",
                "-mapper", "python3 mapper.py",
                "-reducer", "python3 reducer.py",
                "-input", hdfs_input,
                "-output", hdfs_output
            )

            hadoop_time = time.perf_counter() - start

            # 6. Recuperation des resultats
            hadoop_result = docker_exec(
                "hdfs", "dfs", "-cat",
                f"{hdfs_output}/part-00000",
                capture=True
            ).stdout

            # 7. Comparaison des resultats
            identical = (
                sorted(local_result.splitlines())
                ==
                sorted(hadoop_result.splitlines())
            )

            if not identical:
                raise RuntimeError(
                    "Les resultats local et Hadoop sont differents."
                )

            speedup = local_time / hadoop_time

            print("\n========== RESULTATS ==========")
            print(f"Transactions : {rows}")
            print(f"Taille : {file_size} octets")
            print(f"Temps local : {local_time:.3f} s")
            print(f"Temps Hadoop : {hadoop_time:.3f} s")
            print(f"Speedup : {speedup:.3f}")
            print("Resultats identiques : OUI")

            return {
                "transactions": rows,
                "file_size_bytes": file_size,
                "local_time_seconds": round(local_time, 3),
                "hadoop_time_seconds": round(hadoop_time, 3),
                "speedup": round(speedup, 3),
                "results_identical": identical
            }

        finally:

            # Nettoyage uniquement des fichiers du benchmark
            subprocess.run(
                [
                    "docker", "compose", "exec", "-T",
                    "master", "hdfs", "dfs", "-rm",
                    "-r", "-f", hdfs_root
                ],
                cwd=ROOT,
                check=False
            )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--sizes",
        nargs="+",
        type=int,
        default=[10000, 100000]
    )

    args = parser.parse_args()

    if any(size <= 0 for size in args.sizes):
        parser.error("Les tailles doivent etre positives.")

    results = []

    for rows in args.sizes:

        result = benchmark(rows)

        results.append(result)

    RESULT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        RESULT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys())
        )

        writer.writeheader()
        writer.writerows(results)

    print("\n========== BENCHMARK TERMINE ==========")
    print(f"Resultats enregistres : {RESULT_FILE}")


if __name__ == "__main__":

    main()