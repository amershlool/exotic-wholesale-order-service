"""The daily sales report that finance reads each morning."""

from app import db


def daily(date):
    """What was really sold on one day: confirmed orders only (date is text like 2026-11-03)."""
    orders = [order for order in db.orders_on(date) if order["status"] == "confirmed"]
    units = {}
    for order in orders:
        for line in order["lines"]:
            units[line["sku"]] = units.get(line["sku"], 0) + line["quantity"]
    return {
        "date": date,
        "orders": len(orders),
        "revenue": round(sum(order["total"] for order in orders), 2),
        "units_sold": units,
    }
