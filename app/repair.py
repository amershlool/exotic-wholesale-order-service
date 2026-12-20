"""Puts right the orders that are already wrong.

Run it with:

    uv run python -m app.repair

It works on the database named by ORDERS_DB and the provider state named by
PROVIDER_STATE (by default the files in data/). Stop the service first.

It compares our orders with the provider's and brings both in line with the rules
in README.md. Every step works towards a final value ("the bill is 24.00") and not
a change ("pay back 6.00"). So it is safe to run twice, and after an interruption
you simply run it again.

It never takes extra money from a customer. If a confirmed order is billed less than
it costs, our records get the right total and the amount that was really billed. The
bill itself stays as it is, and the order is listed.

What it cannot decide from the data is listed at the end and left alone.
"""

from app import config, db, log, pricing, provider_client
from app.pricing import merge_quantities, to_cents


def main():
    db.init()
    release_holds()
    cancel_duplicates()
    cancel_unknown_provider_orders()
    unresolved = find_unresolved()
    underbilled = find_underbilled(skip=unresolved)
    correct_prices()
    correct_bills(skip=unresolved)
    for order_id, reason in unresolved.items():
        print("NOT RESOLVED: order %d: %s" % (order_id, reason))
    if underbilled:
        print("NOT COLLECTED: %d orders are billed less than their total, %.2f together: %s" % (
            len(underbilled), sum(underbilled.values()) / 100, ", ".join(str(order_id) for order_id in underbilled)))
    for customer_id, balance in db.credit_balances().items():
        if to_cents(balance) > config.MAX_CREDIT_CENTS:
            print("NOT CHANGED: %s holds %.2f of shop credit, more than the limit" % (customer_id, balance))
    print("Done. %d orders need a person to look at them." % len(unresolved))


def did(event, **details):
    """Tell the person running the repair, and leave a trace in the service log."""
    log.info("repair", event, **details)
    print(event, " ".join("%s=%s" % detail for detail in details.items()))


def confirmed_orders():
    return [order for order in db.all_orders() if order["status"] == "confirmed"]


def release_holds():
    """The service is stopped, so no order is being put together: every hold is a leftover."""
    for hold in provider_client.holds():
        provider_client.release(hold["reference"])
        did("released_hold", reference=hold["reference"],
            items=",".join("%s:%d" % (item["sku"], item["quantity"]) for item in hold["items"]))


def cancel_duplicates():
    """One customer plus one request_id is one purchase. Keep the first order, cancel the others."""
    at_provider = provider_client.all_orders()
    purchases = {}
    for order in confirmed_orders():
        purchases.setdefault((order["customer_id"], order["request_id"]), []).append(order)

    def best_first(order):
        provider_order = at_provider.get(order["provider_order_id"])
        is_live = provider_order is not None and provider_order["status"] == "live"
        return (not is_live, order["order_id"])

    for orders in purchases.values():
        keep, *extra = sorted(orders, key=best_first)
        for order in extra:
            provider_order_id = order["provider_order_id"]
            if provider_order_id in at_provider and provider_order_id != keep["provider_order_id"]:
                provider_client.cancel_and_refund(provider_order_id)
            db.mark_cancelled(order["order_id"])
            did("cancelled_duplicate", order=order["order_id"], same_purchase_as=keep["order_id"],
                provider_order=provider_order_id, refunded_cents=to_cents(order["charged"]))


def cancel_unknown_provider_orders():
    """Nothing may be live or billed at the provider unless a confirmed order of ours belongs to it."""
    known = {order["provider_order_id"] for order in confirmed_orders()}
    for provider_order in provider_client.all_orders().values():
        if provider_order["id"] in known:
            continue
        if provider_order["status"] == "live" or provider_order["amount_cents"] != 0:
            provider_client.cancel_and_refund(provider_order["id"])
            did("cancelled_provider_order", provider_order=provider_order["id"],
                customer=provider_order["customer_id"], refunded_cents=provider_order["amount_cents"])


def find_underbilled(skip):
    """Confirmed orders that are billed less than they cost. Returns {order_id: missing cents}."""
    at_provider = provider_client.all_orders()
    underbilled = {}
    for order in confirmed_orders():
        if order["order_id"] in skip:
            continue
        right = to_cents(pricing.price_cart(order["lines"])["total"])
        billed = at_provider[order["provider_order_id"]]["amount_cents"]
        if billed < right:
            underbilled[order["order_id"]] = right - billed
    return underbilled


def correct_prices():
    """Work out every order again, cancelled ones too, with the prices the shop uses now."""
    for order in db.all_orders():
        priced = pricing.price_cart(order["lines"])
        if priced["lines"] != order["lines"] or priced["total"] != order["total"]:
            db.update_prices(order["order_id"], priced["lines"], priced["total"])
            did("corrected_total", order=order["order_id"], was=order["total"], now=priced["total"])


def find_unresolved():
    """Confirmed orders without a matching live provider order. Returns {order_id: reason}."""
    at_provider = provider_client.all_orders()
    unresolved, owner = {}, {}
    for order in confirmed_orders():
        provider_order = at_provider.get(order["provider_order_id"])
        if provider_order is None:
            reason = "the provider does not know it"
        elif provider_order["status"] != "live":
            reason = "the provider has cancelled it"
        elif provider_order["customer_id"] != order["customer_id"]:
            reason = "the provider has it for another customer"
        elif merge_quantities(provider_order["items"]) != merge_quantities(order["lines"]):
            reason = "the provider has other items for it"
        elif provider_order["id"] in owner:
            reason = "order %d has the same provider order" % owner[provider_order["id"]]
        else:
            owner[provider_order["id"]] = order["order_id"]
            continue
        unresolved[order["order_id"]] = reason
    return unresolved


def correct_bills(skip):
    """Bring bills down to the order's total, and store in charged what is billed. Never raises a bill."""
    at_provider = provider_client.all_orders()
    for order in db.all_orders():
        if order["order_id"] in skip or order["provider_order_id"] not in at_provider:
            continue
        billed = at_provider[order["provider_order_id"]]["amount_cents"]
        right = to_cents(order["total"]) if order["status"] == "confirmed" else 0
        if billed > right:
            provider_client.set_amount(order["provider_order_id"], right)
            did("corrected_bill", order=order["order_id"], provider_order=order["provider_order_id"],
                was_cents=billed, now_cents=right)
            billed = right
        if to_cents(order["charged"]) != billed:
            db.set_charged(order["order_id"], billed / 100)
            did("corrected_charged", order=order["order_id"], was=order["charged"], now=billed / 100)


if __name__ == "__main__":
    main()
