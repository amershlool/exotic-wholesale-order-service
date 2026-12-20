import pytest

import provider
from tests.conftest import place


def price(client, items):
    cart = [{"sku": sku, "quantity": quantity} for sku, quantity in items.items()]
    response = client.post("/price", json={"items": cart})
    assert response.status_code == 200
    return response.json()


def test_a_single_item_costs_its_price(client):
    assert price(client, {"KETTLE": 1})["total"] == 19.99


def test_items_without_a_deal_add_up(client):
    assert price(client, {"KETTLE": 1, "TEA-BLACK": 2, "GRINDER": 1})["total"] == 62.49


def test_percent_off(client):
    assert price(client, {"TEAPOT": 1})["total"] == 21.60


def test_three_teaspoons_for_three(client):
    assert price(client, {"SPOON": 3})["total"] == 3.00


def test_a_fourth_teaspoon_costs_the_normal_price(client):
    assert price(client, {"SPOON": 4})["total"] == 4.20


def test_buy_two_mugs_get_the_cheapest_free(client):
    priced = price(client, {"MUG-LARGE": 2, "MUG-SMALL": 1})
    assert priced["total"] == 17.00


def test_two_mugs_are_not_enough_for_the_deal(client):
    assert price(client, {"MUG-LARGE": 1, "MUG-MEDIUM": 1})["total"] == 14.50


def test_the_total_is_the_sum_of_the_lines(client):
    priced = price(client, {"KETTLE": 1, "TEAPOT": 2, "SPOON": 5})
    assert priced["total"] == round(sum(line["line_total"] for line in priced["lines"]), 2)


def test_a_product_listed_twice_becomes_one_line(client):
    response = client.post("/price", json={"items": [{"sku": "TEA-BLACK", "quantity": 1},
                                                    {"sku": "TEA-BLACK", "quantity": 2}]})
    assert response.json()["lines"] == [
        {"sku": "TEA-BLACK", "quantity": 3, "unit_price": 3.80, "line_total": 11.40}
    ]


def test_an_unknown_product_is_refused(client):
    response = client.post("/price", json={"items": [{"sku": "SAMOVAR", "quantity": 1}]})
    assert response.status_code == 422


# --- Percent off is rounded per unit (complaint 3) ------------------------------------

@pytest.mark.parametrize("items, total", [
    ({"TEA-GREEN": 1}, 4.01),   # 4.005: half a cent rounds up
    ({"TEA-GREEN": 3}, 12.03),
    ({"COFFEE": 4}, 24.84),     # order 1017 in the complaint
    ({"FILTERS": 1}, 1.58),     # 1.575
    ({"FILTERS": 1000}, 1580.00),
    ({"TEAPOT": 3}, 64.80),
])
def test_percent_off_is_rounded_for_one_unit_and_then_multiplied(client, items, total):
    assert price(client, items)["total"] == total


# --- Buy 2, get 1 free (complaint 4) --------------------------------------------------

@pytest.mark.parametrize("mugs, paid_for", [(2, 2), (3, 2), (5, 4), (6, 4), (9, 6), (1000, 667)])
def test_one_mug_in_every_three_is_free(client, mugs, paid_for):
    assert price(client, {"MUG-MEDIUM": mugs})["total"] == paid_for * 6.00


def test_the_free_mugs_are_the_cheapest_ones_even_across_lines(client):
    priced = price(client, {"MUG-LARGE": 5, "MUG-SMALL": 1})
    line_totals = {line["sku"]: line["line_total"] for line in priced["lines"]}
    assert line_totals == {"MUG-LARGE": 34.00, "MUG-SMALL": 0.00}
    assert priced["total"] == 34.00


def test_free_mugs_do_not_change_the_unit_price(client):
    line = price(client, {"MUG-SMALL": 3})["lines"][0]
    assert line["unit_price"] == 4.50
    assert line["line_total"] == 9.00


# --- What the provider bills (complaint 3) --------------------------------------------

@pytest.mark.parametrize("items, cents", [
    ({"KETTLE": 1}, 1999),      # order 1267 in the complaint: was billed 1998
    ({"KETTLE": 2, "COFFEE": 2}, 5240),
    ({"MUG-MEDIUM": 6}, 2400),
])
def test_the_provider_bills_exactly_the_total(client, items, cents):
    order = place(client, items).json()
    assert provider.get_order(order["provider_order_id"]).body["order"]["amount_cents"] == cents
    assert order["total"] == cents / 100
