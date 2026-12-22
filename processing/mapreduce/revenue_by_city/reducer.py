#!/usr/bin/env python3

import sys


current_city = None
total_revenue = 0


def display_result(city, revenue):

    mad, centimes = divmod(revenue, 100)

    print(f"{city}\t{mad}.{centimes:02d}")


for line in sys.stdin:

    line = line.strip()

    if not line:
        continue

    city, revenue = line.split("\t", 1)

    revenue = int(revenue)

    if current_city == city:

        total_revenue += revenue

    else:

        if current_city is not None:

            display_result(
                current_city,
                total_revenue
            )

        current_city = city
        total_revenue = revenue


# Afficher le resultat de la derniere ville
if current_city is not None:

    display_result(
        current_city,
        total_revenue
    )