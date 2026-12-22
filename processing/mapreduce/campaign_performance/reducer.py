#!/usr/bin/env python3

import sys


current_campaign = None

total_transactions = 0
total_quantity = 0
total_revenue = 0


def display_result(campaign, transactions, quantity, revenue):

    mad, centimes = divmod(revenue, 100)

    print(
        f"{campaign}\t"
        f"{transactions}\t"
        f"{quantity}\t"
        f"{mad}.{centimes:02d}"
    )


for line in sys.stdin:

    line = line.strip()

    if not line:
        continue

    campaign, transactions, quantity, revenue = line.split("\t")

    transactions = int(transactions)
    quantity = int(quantity)
    revenue = int(revenue)

    if current_campaign == campaign:

        total_transactions += transactions
        total_quantity += quantity
        total_revenue += revenue

    else:

        if current_campaign is not None:

            display_result(
                current_campaign,
                total_transactions,
                total_quantity,
                total_revenue
            )

        current_campaign = campaign

        total_transactions = transactions
        total_quantity = quantity
        total_revenue = revenue


if current_campaign is not None:

    display_result(
        current_campaign,
        total_transactions,
        total_quantity,
        total_revenue
    )