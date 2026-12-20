"""Timeouts, refusals and waits. What matters is what is left at the provider afterwards."""

import time

import pytest

import provider
from app import config, db, provider_client
from tests.conftest import place


def live_orders():
    return [order for order in provider.list_orders().body["orders"] if order["status"] == "live"]


def holds():
    return provider.list_holds().body["holds"]


def what_happened():
    return [outcome for _, outcome in provider.calls()]


@pytest.fixture
def lost_requests(monkeypatch):
    """Make the first calls time out without reaching the provider. Returns the references used."""
    real, references = provider.create_order, []

    def arrange(how_many):
        def create_order(reference, *args, **kwargs):
            references.append(reference)
            if len(references) <= how_many:
                raise provider.ProviderTimeout()
            return real(reference, *args, **kwargs)
        monkeypatch.setattr(provider, "create_order", create_order)
        return references
    return arrange


# --- Timeouts and double billing (complaints 1 and 2) ---------------------------------
# The sandbox's "timeout" creates the order and then fails to answer.

def test_a_timeout_after_the_order_was_created_bills_once(client):
    provider.set_plan(["timeout", "ok"])
    response = place(client, {"KETTLE": 1})
    assert response.status_code == 201
    assert [order["id"] for order in live_orders()] == [response.json()["provider_order_id"]]
    assert provider.stock("KETTLE") == 999


def test_a_timeout_before_the_order_was_created_is_tried_again(client, lost_requests):
    references = lost_requests(1)
    assert place(client, {"KETTLE": 1}).status_code == 201
    assert len(references) == 2
    assert len(live_orders()) == 1


def test_buying_again_after_timeouts_bills_once(client):
    provider.set_plan(["timeout", "timeout", "timeout"])
    assert place(client, {"KETTLE": 1}).status_code == 503
    assert place(client, {"KETTLE": 1}).status_code == 201
    assert len(live_orders()) == 1
    assert sum(order["amount_cents"] for order in provider.list_orders().body["orders"]) == 1999


def test_when_we_say_it_failed_nothing_is_billed_or_reserved(client):
    provider.set_plan(["timeout", "timeout", "timeout"])
    assert place(client, {"KETTLE": 1}).status_code == 503
    assert [order["amount_cents"] for order in provider.list_orders().body["orders"]] == [0]
    assert live_orders() == []
    assert provider.stock("KETTLE") == 1000


def test_a_long_wait_after_a_timeout_leaves_nothing_billed(client):
    provider.set_plan(["timeout", ("busy", 30)])
    assert place(client, {"KETTLE": 1}).status_code == 503
    assert live_orders() == []


def test_a_failed_order_can_be_placed_later_with_the_same_request(client, lost_requests):
    lost_requests(3)
    assert place(client, {"KETTLE": 1}).status_code == 503
    assert live_orders() == []
    assert place(client, {"KETTLE": 1}).status_code == 201
    assert len(live_orders()) == 1


def test_the_provider_is_tried_three_times_at_most(client, lost_requests):
    references = lost_requests(99)
    assert place(client, {"KETTLE": 1}).status_code == 503
    assert len(references) == 3
    assert client.get("/customers/cust-1").json()["orders"] == []


def test_a_slow_answer_bills_once(client, monkeypatch):
    monkeypatch.setattr(config, "PROVIDER_TIMEOUT", 0.05)
    provider.set_plan(["slow"])
    assert place(client, {"KETTLE": 1}).status_code == 201
    assert len(live_orders()) == 1


def test_a_crash_before_saving_does_not_lose_the_order(client, monkeypatch):
    real = db.save_order
    monkeypatch.setattr(db, "save_order", lambda *args: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        place(client, {"KETTLE": 1})
    monkeypatch.setattr(db, "save_order", real)
    response = place(client, {"KETTLE": 1})
    assert response.status_code == 201
    assert [order["id"] for order in live_orders()] == [response.json()["provider_order_id"]]


def test_a_reference_the_provider_already_cancelled_is_not_reused(client, monkeypatch):
    """E.g. billed, then we crashed, then the repair cancelled it. The customer tries again."""
    real = db.save_order
    monkeypatch.setattr(db, "save_order", lambda *args: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        place(client, {"KETTLE": 1})
    monkeypatch.setattr(db, "save_order", real)
    provider_client.cancel_and_refund(live_orders()[0]["id"])
    response = place(client, {"KETTLE": 1})
    assert response.status_code == 201
    assert [order["id"] for order in live_orders()] == [response.json()["provider_order_id"]]


def test_similar_customers_and_requests_do_not_share_a_purchase(client):
    first = place(client, {"KETTLE": 1}, customer_id="a", request_id="b:c")
    second = place(client, {"KETTLE": 1}, customer_id="a:b", request_id="c")
    assert first.status_code == second.status_code == 201
    assert len(live_orders()) == 2


def test_charged_is_what_the_provider_billed(client):
    order = place(client, {"KETTLE": 1, "COFFEE": 4}).json()
    billed = provider.get_order(order["provider_order_id"]).body["order"]["amount_cents"]
    assert order["charged"] == billed / 100 == 44.83


# --- Stock that stays reserved (complaint 5) ------------------------------------------

def test_a_refused_order_leaves_nothing_reserved(client):
    provider.reset(stock={"GRINDER": 1, "TEAPOT": 0})
    assert place(client, {"GRINDER": 1, "TEAPOT": 1}).status_code == 409
    assert holds() == []
    assert place(client, {"GRINDER": 1}, customer_id="cust-2").status_code == 201


def test_timeouts_without_stock_leave_nothing_reserved(client):
    provider.reset(stock={"TEAPOT": 0})
    provider.set_plan(["timeout", "timeout", "timeout"])
    assert place(client, {"GRINDER": 1, "TEAPOT": 1}).status_code == 503
    assert holds() == []
    assert provider.stock("GRINDER") == 1000


def test_a_wait_after_a_timeout_leaves_nothing_reserved(client):
    provider.reset(stock={"TEAPOT": 0})
    provider.set_plan(["timeout", ("busy", 30)])
    assert place(client, {"GRINDER": 1, "TEAPOT": 1}).status_code == 503
    assert holds() == []


# --- When the provider asks us to wait (complaint 6) ----------------------------------

def test_a_short_wait_is_waited_out(client):
    provider.set_plan([("busy", 0.4), "ok"])
    assert place(client, {"KETTLE": 1}).status_code == 201
    assert what_happened() == ["busy", "ok"]


def test_a_wait_of_exactly_two_seconds_is_waited_out(client):
    provider.set_plan([("busy", 2), "ok"])
    assert place(client, {"KETTLE": 1}).status_code == 201
    assert what_happened() == ["busy", "ok"]


@pytest.mark.parametrize("seconds, header", [(30, "30"), (2.1, "3")])
def test_a_long_wait_is_answered_at_once(client, seconds, header):
    provider.set_plan([("busy", seconds)])
    response = place(client, {"KETTLE": 1})
    assert response.status_code == 503
    assert response.headers["Retry-After"] == header
    assert what_happened() == ["busy"]


def test_a_slow_moment_does_not_turn_a_long_wait_into_a_short_one(client, monkeypatch):
    """What counts is the wait the provider asked for, not what is left of it by the time we look."""
    real = db.save_provider_wait
    monkeypatch.setattr(db, "save_provider_wait", lambda until: (real(until), time.sleep(0.3)))
    provider.set_plan([("busy", 2.1)])
    response = place(client, {"KETTLE": 1})
    assert (response.status_code, response.headers.get("Retry-After")) == (503, "3")
    assert what_happened() == ["busy"]


def test_other_customers_do_not_disturb_the_wait(client):
    provider.set_plan([("busy", 30)])
    place(client, {"KETTLE": 1})
    response = place(client, {"SPOON": 1}, customer_id="cust-2")
    assert response.status_code == 503
    assert 28 <= int(response.headers["Retry-After"]) <= 30
    assert what_happened() == ["busy"]


def test_orders_go_through_again_after_a_wait(client):
    provider.set_plan([("busy", 2.2)])
    assert place(client, {"KETTLE": 1}).status_code == 503
    # By now less than 2 seconds are left, so the next order waits and carries on.
    time.sleep(0.3)
    assert place(client, {"KETTLE": 1}).status_code == 201
    assert what_happened() == ["busy", "ok"]


def test_waits_count_as_tries(client):
    provider.set_plan([("busy", 0.05)] * 4)
    assert place(client, {"KETTLE": 1}).status_code == 503
    assert what_happened() == ["busy", "busy", "busy"]
