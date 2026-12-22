import csv
import argparse

from pathlib import Path
from datetime import date
from decimal import Decimal, InvalidOperation


BASE_DIR = Path(__file__).resolve().parent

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


def clean_data(input_file, output_file):

    if input_file.resolve() == output_file.resolve():
        raise ValueError("Les fichiers source et destination doivent etre differents.")

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    total = 0
    valid = 0
    duplicates = 0
    invalid = 0

    seen_ids = set()

    with open(
        input_file,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as source:

        reader = csv.DictReader(source)

        if reader.fieldnames != COLUMNS:
            raise ValueError("Colonnes du fichier CSV incorrectes.")

        with open(
            output_file,
            "w",
            encoding="utf-8",
            newline=""
        ) as destination:

            writer = csv.DictWriter(
                destination,
                fieldnames=COLUMNS,
                lineterminator="\n"
            )

            writer.writeheader()

            for row in reader:

                total += 1

                # Suppression des espaces inutiles
                row = {
                    key: (row.get(key) or "").strip()
                    for key in COLUMNS
                }

                # Verification des valeurs manquantes
                if not all(row.values()):
                    invalid += 1
                    continue

                # Verification des caracteres incompatibles
                if any(
                    c in value
                    for value in row.values()
                    for c in ("\n", "\r", "\t")
                ):
                    invalid += 1
                    continue

                # Validation de la date, quantite et prix
                try:

                    transaction_date = date.fromisoformat(
                        row["date"]
                    )

                    quantity = int(row["quantity"])
                    price = Decimal(row["unit_price"])

                    if quantity <= 0:
                        raise ValueError("Quantite invalide")

                    if not price.is_finite() or price <= 0:
                        raise ValueError("Prix invalide")

                    if price != price.quantize(Decimal("0.01")):
                        raise ValueError("Prix invalide")

                except (ValueError, InvalidOperation):

                    invalid += 1
                    continue

                # Verification des doublons
                transaction_id = row["transaction_id"]

                if transaction_id in seen_ids:
                    duplicates += 1
                    continue

                seen_ids.add(transaction_id)

                # Normalisation des valeurs
                row["date"] = transaction_date.isoformat()
                row["quantity"] = quantity
                row["unit_price"] = format(price, ".2f")

                # Enregistrement de la transaction propre
                writer.writerow(row)

                valid += 1

    print("========== RAPPORT DE NETTOYAGE ==========")

    print(f"Transactions initiales : {total}")
    print(f"Transactions valides   : {valid}")
    print(f"Doublons supprimes     : {duplicates}")
    print(f"Lignes invalides       : {invalid}")
    print(f"Fichier nettoye        : {output_file}")

    print("Nettoyage termine avec succes.")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--input",
        type=Path,
        default=BASE_DIR / "samples" / "transactions.csv"
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=BASE_DIR / "processed" / "transactions.csv"
    )

    args = parser.parse_args()

    clean_data(args.input, args.output)