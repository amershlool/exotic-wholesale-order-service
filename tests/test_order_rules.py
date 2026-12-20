"""One request is one purchase: different carts, limits, cancelling and requests at the same moment."""

import threading

import pytest

import provider
from app import db
from tests.conftest import place


def post(client, lines, request_id="req-1", path="/orders"):
    """Like place(), but a product can be listed more than once."""
    items = [{"sku": sku, "quantity": quantity} for sku, quantity in lines]
    return client.post(path, json={"customer_id": "cust-1", "request_id": request_id, "items": items})


def live_orders():
    return [order for order in provider.list_orders().body["orders"] if order["status"] == "live"]


# --- The same request with another cart -----------------------------------------------

@pytest.mark.parametrize("other_cart", [{"TEAPOT": 1}, {"KETTLE": 2}, {"KETTLE": 1, "SPOON": 1}])
def test_the_same_request_with_another_cart_is_refused(client, other_cart):
    order = place(client, {"KETTLE": 1}).json()
    assert place(client, other_cart).status_code == 409
    assert client.get("/customers/cust-1").json()["orders"] == [order]
    assert len(live_orders()) == 1


def test_the_same_cart_written_differently_is_the_same_purchase(client):
    first = post(client, [("KETTLE", 2), ("SPOON", 3)])
    second = post(client, [("SPOON", 3), ("KETTLE", 1), ("KETTLE", 1)])
    assert second.status_code == 200
    assert second.json() == first.json()


def test_another_cart_after_a_crash_does_not_get_the_first_order(client, monkeypatch):
    real = db.save_order
    monkeypatch.setattr(db, "save_order", lambda *args: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        place(client, {"KETTLE": 1})
    monkeypatch.setattr(db, "save_order", real)
    assert place(client, {"TEAPOT": 1}).status_code == 409
    # The kettle was bought and billed, so it is now in the customer's account.
    orders = client.get("/customers/cust-1").json()["orders"]
    assert [(order["lines"][0]["sku"], order["charged"]) for order in orders] == [("KETTLE", 19.99)]
    assert len(live_orders()) == 1


# --- Quantities -----------------------------------------------------------------------

@pytest.mark.parametrize("path", ["/orders", "/price"])
@pytest.mark.parametrize("lines, accepted", [
    ([("SPOON", 1000)], True),
    ([("SPOON", 400), ("SPOON", 600)], True),
    ([("SPOON", 400), ("SPOON", 601)], False),
    ([("SPOON", 1001)], False),
    ([("SPOON", 0)], False),
])
def test_the_quantity_limit_is_for_the_whole_cart(client, path, lines, accepted):
    status = post(client, lines, path=path).status_code
    assert status in (200, 201) if accepted else status == 422


# --- Cancelling -----------------------------------------------------------------------

def test_a_cancel_the_provider_refuses_is_not_recorded_as_a_refund(client, monkeypatch):
    order = place(client, {"KETTLE": 1}).json()
    monkeypatch.setattr(provider, "cancel_order", lambda order_id: provider.Reply(404, {}))
    assert client.post("/orders/%d/cancel" % order["order_id"]).status_code == 503
    assert client.get("/orders/%d" % order["order_id"]).json() == order


def test_a_cancel_that_stopped_before_the_refund_can_be_finished(client, monkeypatch):
    order = place(client, {"KETTLE": 1}).json()
    real = provider.set_amount
    monkeypatch.setattr(provider, "set_amount", lambda order_id, cents: provider.Reply(500, {}))
    assert client.post("/orders/%d/cancel" % order["order_id"]).status_code == 503
    assert client.get("/orders/%d" % order["order_id"]).json()["charged"] == 19.99
    monkeypatch.setattr(provider, "set_amount", real)
    assert client.post("/orders/%d/cancel" % order["order_id"]).json()["charged"] == 0
    assert provider.get_order(order["provider_order_id"]).body["order"]["amount_cents"] == 0


def test_repeating_a_request_after_cancelling_buys_nothing(client):
    order = place(client, {"KETTLE": 1}).json()
    client.post("/orders/%d/cancel" % order["order_id"])
    again = place(client, {"KETTLE": 1})
    assert again.status_code == 200
    assert again.json()["status"] == "cancelled"
    assert live_orders() == []


# --- At the same moment ---------------------------------------------------------------

def test_the_same_request_at_the_same_moment_is_one_order(client):
    provider.set_plan(["slow"] * 8)
    start, answers = threading.Barrier(8), []

    def buy():
        start.wait()
        answers.append(place(client, {"KETTLE": 1}))

    threads = [threading.Thread(target=buy) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert sorted(answer.status_code for answer in answers) == [200] * 7 + [201]
    assert len({answer.json()["order_id"] for answer in answers}) == 1
    assert len(live_orders()) == 1
