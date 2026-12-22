import csv
import os
import sys
import unittest
import tempfile
import subprocess

from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "processing" / "data"

MAPREDUCE_DIR = ROOT / "processing" / "mapreduce"

COLUMNS = [
    "transaction_id",
    "date",
    "customer_id",
    "city",
    "product",
    "category",
    "quantity",
    "unit_price",
    "campaign"
]

SAMPLE_ROWS = [
    [
        "TRX001", "2026-01-05", "CLI001",
        "Casablanca", "Smartphone", "Electronique",
        2, "100.00", "Ramadan"
    ],
    [
        "TRX002", "2026-01-10", "CLI002",
        "Rabat", "Tablette", "Electronique",
        1, "50.00", "Sans campagne"
    ],
    [
        "TRX003", "2026-02-15", "CLI003",
        "Casablanca", "Smartphone", "Electronique",
        3, "100.00", "Ramadan"
    ]
]


def run_python(script, *args, input_data=None):

    return subprocess.run(
        [sys.executable, str(script), *args],
        input=input_data,
        capture_output=True,
        encoding="utf-8",
        env={
            **os.environ,
            "PYTHONIOENCODING": "utf-8"
        },
        check=True
    ).stdout


class TestProcessing(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.folder = Path(self.temp_dir.name)

        self.input_file = self.folder / "input.csv"

        self.output_file = self.folder / "output.csv"

    def tearDown(self):

        self.temp_dir.cleanup()

    def write_csv(self, rows):

        with open(
            self.input_file,
            "w",
            encoding="utf-8",
            newline=""
        ) as file:

            writer = csv.writer(file)

            writer.writerow(COLUMNS)
            writer.writerows(rows)

    def execute_mapreduce(self, job):

        self.write_csv(SAMPLE_ROWS)

        data = self.input_file.read_text(
            encoding="utf-8"
        )

        mapped = run_python(
            MAPREDUCE_DIR / job / "mapper.py",
            input_data=data
        )

        sorted_data = "\n".join(
            sorted(mapped.splitlines())
        ) + "\n"

        reduced = run_python(
            MAPREDUCE_DIR / job / "reducer.py",
            input_data=sorted_data
        )

        return reduced.strip().splitlines()

    # TEST 1 : Generation des donnees
    def test_generate_data(self):

        run_python(
            DATA_DIR / "generate_data.py",
            "--rows", "20",
            "--output", str(self.output_file)
        )

        with open(
            self.output_file,
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            self.assertEqual(reader.fieldnames, COLUMNS)

            rows = list(reader)

        self.assertEqual(len(rows), 20)

        ids = {row["transaction_id"] for row in rows}

        self.assertEqual(len(ids), 20)

    # TEST 2 : Nettoyage
    def test_clean_data(self):

        duplicate = SAMPLE_ROWS[0].copy()

        missing_city = SAMPLE_ROWS[0].copy()
        missing_city[0] = "TRX004"
        missing_city[3] = ""

        invalid_quantity = SAMPLE_ROWS[1].copy()
        invalid_quantity[0] = "TRX005"
        invalid_quantity[6] = -2

        invalid_price = SAMPLE_ROWS[2].copy()
        invalid_price[0] = "TRX006"
        invalid_price[7] = "invalid"

        invalid_date = SAMPLE_ROWS[2].copy()
        invalid_date[0] = "TRX007"
        invalid_date[1] = "2026-15-40"

        self.write_csv(
            SAMPLE_ROWS + [
                duplicate,
                missing_city,
                invalid_quantity,
                invalid_price,
                invalid_date
            ]
        )

        run_python(
            DATA_DIR / "clean_data.py",
            "--input", str(self.input_file),
            "--output", str(self.output_file)
        )

        with open(
            self.output_file,
            encoding="utf-8"
        ) as file:

            rows = list(csv.DictReader(file))

        self.assertEqual(len(rows), 3)

        self.assertEqual(
            {row["transaction_id"] for row in rows},
            {"TRX001", "TRX002", "TRX003"}
        )

    # TEST 3 : Chiffre d'affaires par ville
    def test_revenue_by_city(self):

        result = self.execute_mapreduce(
            "revenue_by_city"
        )

        self.assertEqual(
            result,
            [
                "Casablanca\t500.00",
                "Rabat\t50.00"
            ]
        )

    # TEST 4 : Ventes par produit
    def test_sales_by_product(self):

        result = self.execute_mapreduce(
            "sales_by_product"
        )

        self.assertEqual(
            result,
            [
                "Smartphone\t5\t500.00",
                "Tablette\t1\t50.00"
            ]
        )

    # TEST 5 : Ventes mensuelles
    def test_monthly_sales(self):

        result = self.execute_mapreduce(
            "monthly_sales"
        )

        self.assertEqual(
            result,
            [
                "2026-01\t3\t250.00",
                "2026-02\t3\t300.00"
            ]
        )

    # TEST 6 : Campagnes marketing
    def test_campaign_performance(self):

        result = self.execute_mapreduce(
            "campaign_performance"
        )

        self.assertEqual(
            result,
            [
                "Ramadan\t2\t5\t500.00",
                "Sans campagne\t1\t1\t50.00"
            ]
        )


if __name__ == "__main__":

    unittest.main()