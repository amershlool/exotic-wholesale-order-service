"""Everything we ask of the fulfilment provider goes through here.

The provider reserves the stock, ships the order and bills the customer the
amount we send. docs/provider-api.md describes its API, but it is out of date.
What the provider really does, and what this file is built around:

- A request that timed out may have been processed.
- A reference can be sent again: it never creates a second order. So we use one
  reference per purchase, however often we try.
- A refused order can leave stock on hold. We release it.
- Being asked to wait applies to all new orders, and calling early starts the
  wait again.
"""

import hashlib
import json
import math
import time

import provider
from app import config, db, log, pricing


class OutOfStock(Exception):
    pass


class ProviderUnavailable(Exception):
    """The provider could not help us now. retry_after is in whole seconds, or None."""

    def __init__(self, retry_after=None):
        super().__init__("provider unavailable")
        self.retry_after = retry_after


def place_order(customer_id, request_id, priced):
    """Get the one provider order for this purchase, creating it if needed. Returns the provider's order."""
    reference, order = find_purchase(customer_id, request_id)
    if order is not None:
        log.warn("provider", "recovered", reference=reference, provider_order=order["id"])
        return order
    try:
        return create(reference, customer_id, priced)
    except (OutOfStock, ProviderUnavailable):
        # We are about to tell the customer that it failed, so make that true.
        leave_nothing_behind(reference)
        raise


def find_purchase(customer_id, request_id):
    """Returns (reference, order): the reference for this purchase, and its live order or None.

    The reference is always the same for the same purchase. That is what stops a
    second try from creating a second order. Only when the order under it was
    cancelled without us knowing the purchase do we move on to the next one.
    """
    number = 1
    while True:
        name = json.dumps([customer_id, request_id, number])
        reference = hashlib.sha256(name.encode("utf-8")).hexdigest()
        order = find_order(reference)
        if order is None or order["status"] == "live":
            return reference, order
        number += 1


def leave_nothing_behind(reference):
    """Undo what a failed purchase may have left: an order whose reply never came, or reserved stock."""
    order = find_order(reference)
    if order is not None and order["status"] == "live":
        cancel_and_refund(order["id"])
    provider.release(reference)


def find_order(reference):
    """The provider's order with this reference, or None."""
    reply = provider.find_order(reference)
    return reply.body["order"] if reply.status == 200 else None


def create(reference, customer_id, priced):
    """Send the order, up to MAX_ATTEMPTS times. Always the same reference, so it cannot be billed twice."""
    items = [{"sku": line["sku"], "quantity": line["quantity"]} for line in priced["lines"]]
    amount_cents = pricing.to_cents(priced["total"])

    for attempt in range(1, config.MAX_ATTEMPTS + 1):
        wait_if_asked()
        log.info("provider", "create_order", attempt=attempt, reference=reference,
                 customer=customer_id, amount_cents=amount_cents)
        try:
            reply = provider.create_order(reference, customer_id, items, amount_cents,
                                          timeout=config.PROVIDER_TIMEOUT)
        except provider.ProviderTimeout:
            log.warn("provider", "timeout", reference=reference)
            time.sleep(config.RETRY_PAUSE)
            continue

        if reply.status == 200:
            log.info("provider", "reply", status=200, provider_order=reply.body["order"]["id"])
            return reply.body["order"]
        if reply.status == 429:
            log.warn("provider", "reply", status=429, retry_after=reply.retry_after)
            db.save_provider_wait(time.time() + reply.retry_after)
            if reply.retry_after > config.LONGEST_WAIT:
                raise ProviderUnavailable(math.ceil(reply.retry_after))
            continue
        log.warn("provider", "reply", status=reply.status, error=reply.body.get("error"), sku=reply.body.get("sku"))
        if reply.body.get("error") == "insufficient_stock":
            raise OutOfStock(reply.body.get("sku"))
        if reply.body.get("error") == "duplicate_reference":
            return find_order(reference)  # an earlier try did get through
        time.sleep(config.RETRY_PAUSE)

    seconds = seconds_to_wait()
    raise ProviderUnavailable(math.ceil(seconds) if seconds > 0 else None)


def seconds_to_wait():
    """How long the provider still wants to be left alone. Zero or less: not at all."""
    return db.provider_wait_until() - time.time()


def wait_if_asked():
    """Sit out a short wait. For a long one, give up at once and say how long it is."""
    seconds = seconds_to_wait()
    if seconds > config.LONGEST_WAIT:
        raise ProviderUnavailable(math.ceil(seconds))
    # A little extra, because calling a moment too early starts the wait again.
    if seconds > -config.WAIT_MARGIN:
        time.sleep(seconds + config.WAIT_MARGIN)


def cancel_and_refund(provider_order_id):
    """Cancel an order at the provider (the stock goes back) and give the customer their money back.

    Safe to repeat. Raises ProviderUnavailable if either step was refused, so that
    nobody records a refund that did not happen.
    """
    reply = provider.cancel_order(provider_order_id)
    log.info("provider", "cancel_order", provider_order=provider_order_id, status=reply.status)
    if reply.status != 200 and reply.body.get("error") != "already_cancelled":
        raise ProviderUnavailable()
    set_amount(provider_order_id, 0)


def set_amount(provider_order_id, amount_cents):
    """Change what the customer is billed. The provider pays back or collects the difference."""
    reply = provider.set_amount(provider_order_id, amount_cents)
    log.info("provider", "set_amount", provider_order=provider_order_id, amount_cents=amount_cents,
             status=reply.status)
    if reply.status != 200:
        raise ProviderUnavailable()


def all_orders():
    """Every order the provider has, as {id: order}."""
    return {order["id"]: order for order in provider.list_orders().body["orders"]}


def holds():
    """Stock that is set aside without an order."""
    return provider.list_holds().body["holds"]


def release(reference):
    provider.release(reference)


def stock_levels(skus):
    """Units of each product the provider can still sell."""
    return {sku: provider.stock(sku) for sku in skus}
