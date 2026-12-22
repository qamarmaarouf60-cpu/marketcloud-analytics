#!/usr/bin/env python3

import sys
import csv

from decimal import Decimal


reader = csv.reader(sys.stdin)

for row in reader:

    if not row or row[0] == "transaction_id":
        continue

    product = row[4]
    quantity = int(row[6])
    unit_price = Decimal(row[7])

    revenue = int(quantity * unit_price * 100)

    print(f"{product}\t{quantity}\t{revenue}")