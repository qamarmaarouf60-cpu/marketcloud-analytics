#!/usr/bin/env python3

import sys
import csv

from decimal import Decimal


reader = csv.reader(sys.stdin)

for row in reader:

    # Ignorer les lignes vides et l'en-tete
    if not row or row[0] == "transaction_id":
        continue

    # Recuperation des donnees
    city = row[3]
    quantity = int(row[6])
    unit_price = Decimal(row[7])

    # Calcul du chiffre d'affaires en centimes
    revenue = int(quantity * unit_price * 100)

    # Emission de la cle et de la valeur
    print(f"{city}\t{revenue}")