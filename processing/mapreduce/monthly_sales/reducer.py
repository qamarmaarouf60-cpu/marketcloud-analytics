#!/usr/bin/env python3

import sys


current_month = None

total_quantity = 0
total_revenue = 0


def display_result(month, quantity, revenue):

    mad, centimes = divmod(revenue, 100)

    print(f"{month}\t{quantity}\t{mad}.{centimes:02d}")


for line in sys.stdin:

    line = line.strip()

    if not line:
        continue

    month, quantity, revenue = line.split("\t")

    quantity = int(quantity)
    revenue = int(revenue)

    if current_month == month:

        total_quantity += quantity
        total_revenue += revenue

    else:

        if current_month is not None:

            display_result(
                current_month,
                total_quantity,
                total_revenue
            )

        current_month = month

        total_quantity = quantity
        total_revenue = revenue


if current_month is not None:

    display_result(
        current_month,
        total_quantity,
        total_revenue
    )