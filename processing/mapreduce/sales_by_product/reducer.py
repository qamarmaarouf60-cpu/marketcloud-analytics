#!/usr/bin/env python3

import sys


current_product = None
total_quantity = 0
total_revenue = 0


def display_result(product, quantity, revenue):

    mad, centimes = divmod(revenue, 100)

    print(f"{product}\t{quantity}\t{mad}.{centimes:02d}")


for line in sys.stdin:

    line = line.strip()

    if not line:
        continue

    product, quantity, revenue = line.split("\t")

    quantity = int(quantity)
    revenue = int(revenue)

    if current_product == product:

        total_quantity += quantity
        total_revenue += revenue

    else:

        if current_product is not None:

            display_result(
                current_product,
                total_quantity,
                total_revenue
            )

        current_product = product
        total_quantity = quantity
        total_revenue = revenue


if current_product is not None:

    display_result(
        current_product,
        total_quantity,
        total_revenue
    )