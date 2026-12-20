"""Creates and cancels orders."""

import threading

from app import db, log, pricing, provider_client
from app.provider_client import OutOfStock, ProviderUnavailable  # noqa: F401  (main.py catches these)

# One new order at a time. Without this, two identical requests at the same moment
# both see that there is no order yet, and both create one.
_creating = threading.Lock()


class NoSuchOrder(Exception):
    pass


class DifferentCart(Exception):
    """This customer already used this request_id for another cart."""


def create_order(customer_id, request_id, items):
    """Returns (order, created). created is False if the order already existed."""
    log.info("orders", "request", customer=customer_id, request_id=request_id,
             items=",".join("%s:%d" % (item["sku"], item["quantity"]) for item in items))
    with _creating:
        existing = db.find_order(customer_id, request_id)
        if existing is not None:
            log.info("orders", "seen_before", order=existing["order_id"])
            check_same_cart(existing["lines"], items)
            return existing, False
        return place_new_order(customer_id, request_id, items)


def place_new_order(customer_id, request_id, items):
    priced = pricing.price_cart(items)
    try:
        provider_order = provider_client.place_order(customer_id, request_id, priced)
    except OutOfStock as refused:
        log.info("orders", "refused", reason="out_of_stock", sku=refused)
        raise
    except ProviderUnavailable:
        log.error("orders", "failed", reason="provider_unavailable", customer=customer_id, request_id=request_id)
        raise

    # Normally these are the items we just sent. After a crash it can be the order from
    # the first try, so we store what was really bought before comparing the carts.
    priced = pricing.price_cart(provider_order["items"])
    order_id = db.save_order(customer_id, request_id, provider_order["id"], priced["lines"], priced["total"],
                             provider_order["amount_cents"] / 100)
    log.info("orders", "stored", order=order_id, total=priced["total"], provider_order=provider_order["id"])
    check_same_cart(priced["lines"], items)
    return db.get_order(order_id), True


def check_same_cart(lines, items):
    """The order of the products does not matter, and neither does listing one twice."""
    if pricing.merge_quantities(lines) != pricing.merge_quantities(items):
        log.info("orders", "refused", reason="different_cart")
        raise DifferentCart()


def cancel_order(order_id):
    """The customer changed their mind. Cancelling twice is fine."""
    order = db.get_order(order_id)
    if order is None:
        raise NoSuchOrder()
    if order["status"] == "cancelled":
        return order
    provider_client.cancel_and_refund(order["provider_order_id"])
    db.mark_cancelled(order_id)
    log.info("orders", "cancelled", order=order_id)
    return db.get_order(order_id)
