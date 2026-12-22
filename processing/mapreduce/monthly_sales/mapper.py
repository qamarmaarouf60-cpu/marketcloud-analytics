#!/usr/bin/env python3

import sys
import csv

from decimal import Decimal


reader = csv.reader(sys.stdin)

for row in reader:

    if not row or row[0] == "transaction_id":
        continue

    transaction_date = row[1]

    month = transaction_date[:7]

    quantity = int(row[6])
    unit_price = Decimal(row[7])

    revenue = int(quantity * unit_price * 100)

    print(f"{month}\t{quantity}\t{revenue}")