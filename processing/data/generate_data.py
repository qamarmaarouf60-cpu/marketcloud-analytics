import csv
import random
import argparse

from pathlib import Path
from datetime import date
from faker import Faker


fake = Faker("fr_FR")
fake.seed_instance(42)
random.seed(42)


CITIES = [
    "Casablanca",
    "Rabat",
    "Marrakech",
    "Tanger",
    "Fes",
    "Agadir",
    "Meknes",
    "Oujda",
    "Kenitra",
    "Tetouan"
]


PRODUCTS = [
    ("Smartphone", "Electronique", 2500),
    ("Ordinateur portable", "Electronique", 7500),
    ("Casque Bluetooth", "Electronique", 350),
    ("Tablette", "Electronique", 1800),
    ("Television", "Electronique", 4200),
    ("T-shirt", "Mode", 150),
    ("Chaussures", "Mode", 450),
    ("Veste", "Mode", 600),
    ("Sac a dos", "Accessoires", 250),
    ("Montre", "Accessoires", 500),
    ("Machine a cafe", "Maison", 1200),
    ("Aspirateur", "Maison", 1800)
]


CAMPAIGNS = [
    "Black Friday",
    "Ramadan",
    "Soldes Ete",
    "Rentrée scolaire",
    "Sans campagne"
]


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


def generate_data(number_of_rows, output_file):

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        output_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)
        writer.writerow(COLUMNS)

        for i in range(1, number_of_rows + 1):

            product, category, price = random.choice(PRODUCTS)

            transaction_date = fake.date_between_dates(
                date_start=date(2025, 1, 1),
                date_end=date(2026, 12, 21)
            )

            row = [
                f"TRX{i:07d}",
                transaction_date.isoformat(),
                f"CLI{random.randint(1, 5000):05d}",
                random.choice(CITIES),
                product,
                category,
                random.randint(1, 5),
                f"{price:.2f}",
                random.choice(CAMPAIGNS)
            ]

            writer.writerow(row)

    print("Generation terminee avec succes.")
    print(f"Nombre de transactions : {number_of_rows}")
    print(f"Fichier genere : {output_file}")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--rows",
        type=int,
        default=10000
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent
        / "samples"
        / "transactions.csv"
    )

    args = parser.parse_args()

    if args.rows <= 0:
        parser.error("--rows doit etre superieur a zero")

    generate_data(args.rows, args.output)