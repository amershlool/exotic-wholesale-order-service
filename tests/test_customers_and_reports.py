from app import clock
from tests.conftest import place


def test_a_customer_sees_their_orders(client):
    place(client, {"KETTLE": 1}, customer_id="cust-7", request_id="a")
    place(client, {"SPOON": 3}, customer_id="cust-7", request_id="b")
    place(client, {"SPOON": 3}, customer_id="cust-8", request_id="a")
    customer = client.get("/customers/cust-7").json()
    assert [order["total"] for order in customer["orders"]] == [19.99, 3.00]
    assert customer["credit"] == 0


def test_shop_credit_adds_up(client):
    client.post("/customers/cust-7/credit", json={"amount": 5, "note": "Late delivery"})
    response = client.post("/customers/cust-7/credit", json={"amount": 2.5, "note": "Broken mug"})
    assert response.json() == {"customer_id": "cust-7", "credit": 7.50}
    assert client.get("/customers/cust-7").json()["credit"] == 7.50


def test_the_stock_of_every_product(client):
    place(client, {"KETTLE": 2})
    stock = client.get("/stock").json()
    assert stock["KETTLE"] == 998
    assert stock["TEAPOT"] == 1000


def test_the_daily_report(client):
    place(client, {"KETTLE": 1}, request_id="a")
    place(client, {"TEAPOT": 1, "SPOON": 3}, request_id="b")
    report = client.get("/reports/daily").json()
    assert report == {
        "date": clock.today(),
        "orders": 2,
        "revenue": 44.59,
        "units_sold": {"KETTLE": 1, "TEAPOT": 1, "SPOON": 3},
    }


def test_the_report_for_a_day_without_orders(client):
    report = client.get("/reports/daily", params={"date": "2020-01-01"}).json()
    assert report["orders"] == 0
    assert report["revenue"] == 0


def test_cancelled_orders_are_not_in_the_report(client):
    place(client, {"KETTLE": 1}, request_id="a")
    cancelled = place(client, {"KETTLE": 1, "TEAPOT": 1}, request_id="b").json()
    client.post("/orders/%d/cancel" % cancelled["order_id"])
    report = client.get("/reports/daily").json()
    assert report["orders"] == 1
    assert report["revenue"] == 19.99
    assert report["units_sold"] == {"KETTLE": 1}


def give(client, amount):
    return client.post("/customers/cust-7/credit", json={"amount": amount, "note": "Sorry"})


def test_shop_credit_can_reach_the_limit_but_not_pass_it(client):
    for amount in (0.10, 0.20, 24.70):  # adds up to 25.000000000000004 as decimals
        assert give(client, amount).status_code == 200
    assert give(client, 0.01).status_code == 409
    assert client.get("/customers/cust-7").json()["credit"] == 25.00


def test_too_much_credit_at_once_is_refused(client):
    for amount in (25.01, 30, 5000):
        assert give(client, amount).status_code == 409
    assert give(client, 25).json()["credit"] == 25.00


def test_credit_is_in_whole_cents(client):
    assert give(client, 0.001).status_code == 422
