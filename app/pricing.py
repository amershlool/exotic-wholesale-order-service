"""Works out what a cart costs, applying the deals in catalog.py.

All sums are done in whole cents. A decimal number like 19.99 cannot be stored
exactly, so adding and rounding such numbers loses a cent now and then.
"""

from app.catalog import DEALS, PRODUCTS, find_deal


def to_cents(amount):
    """19.99 -> 1999. Rounds to the nearest cent; int() would cut 1998.9999 down to 1998."""
    return round(amount * 100)


def price_cart(items):
    """Price a cart.

    items is a list of {"sku": ..., "quantity": ...}.
    Returns {"lines": [...], "total": ...} with one line per product:
    {"sku", "quantity", "unit_price", "line_total"}.
    """
    quantities = merge_quantities(items)
    cents = {}  # what each product's units cost after the deals
    for sku, quantity in quantities.items():
        unit_cents = to_cents(PRODUCTS[sku]["price"])
        deal = find_deal(sku)
        if deal is not None and deal["type"] == "percent_off":
            cents[sku] = percent_off(unit_cents, quantity, deal["percent"])
        elif deal is not None and deal["type"] == "multi_buy":
            cents[sku] = multi_buy(unit_cents, quantity, deal["quantity"], to_cents(deal["price"]))
        else:
            cents[sku] = unit_cents * quantity

    for deal in DEALS:
        if deal["type"] == "buy_get_free":
            apply_buy_get_free(cents, quantities, deal)

    lines = [{
        "sku": sku,
        "quantity": quantity,
        "unit_price": PRODUCTS[sku]["price"],
        "line_total": cents[sku] / 100,
    } for sku, quantity in quantities.items()]
    return {"lines": lines, "total": sum(cents.values()) / 100}


def merge_quantities(items):
    """Add up the quantity per product, in case a product is listed twice."""
    quantities = {}
    for item in items:
        quantities[item["sku"]] = quantities.get(item["sku"], 0) + item["quantity"]
    return quantities


def percent_off(unit_cents, quantity, percent):
    """The reduced price of one unit, half a cent rounded up, times the quantity."""
    reduced = (unit_cents * (100 - percent) + 50) // 100
    return reduced * quantity


def multi_buy(unit_cents, quantity, deal_quantity, deal_cents):
    """e.g. 3 for 3.00: full sets cost the deal price, the rest the normal price."""
    sets, left_over = divmod(quantity, deal_quantity)
    return sets * deal_cents + left_over * unit_cents


def apply_buy_get_free(cents, quantities, deal):
    """Mix and match across the deal's products, e.g. buy 2, get 1 free.

    Every full set of (buy + free) units has free ones. They are the cheapest
    units in the cart, so they are taken from the cheapest product upwards.
    """
    in_deal = [sku for sku in quantities if sku in deal["skus"]]
    units = sum(quantities[sku] for sku in in_deal)
    still_free = units // (deal["buy"] + deal["free"]) * deal["free"]
    for sku in sorted(in_deal, key=lambda sku: PRODUCTS[sku]["price"]):
        free_here = min(still_free, quantities[sku])
        cents[sku] -= free_here * to_cents(PRODUCTS[sku]["price"])
        still_free -= free_here
