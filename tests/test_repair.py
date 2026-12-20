"""The repair, on small weeks of wrong data made here. No order numbers from data/ are used."""

import pytest

import provider
from app import db, pricing, provider_client, repair
from tests.conftest import place


def bought(customer_id, items, billed, total=None, request_id="r", status="confirmed", reference=None):
    """An order as the old service stored it: billed and total may both be wrong. Returns its id."""
    cart = [{"sku": sku, "quantity": quantity} for sku, quantity in items.items()]
    reference = reference or "%s-%s-%d" % (customer_id, request_id, len(db.all_orders()))
    provider_order = provider.create_order(reference, customer_id, cart, billed).body["order"]
    lines = pricing.price_cart(cart)["lines"]
    total = billed / 100 if total is None else total
    lines[0]["line_total"] = round(total - sum(line["line_total"] for line in lines[1:]), 2)
    order_id = db.save_order(customer_id, request_id, provider_order["id"], lines, total, total)
    if status == "cancelled":
        provider_client.cancel_and_refund(provider_order["id"])
        db.mark_cancelled(order_id)
    return order_id


def only_at_provider(customer_id, items, billed, reference):
    cart = [{"sku": sku, "quantity": quantity} for sku, quantity in items.items()]
    return provider.create_order(reference, customer_id, cart, billed).body["order"]["id"]


def at_provider(provider_order_id):
    order = provider.get_order(provider_order_id).body["order"]
    return order["status"], order["amount_cents"]


def everything():
    return db.all_orders(), provider.list_orders().body, provider.list_holds().body


def check_the_rules(billed_less=()):
    """What README.md says must be true of every order, on both sides.

    billed_less are the orders whose bill is too low and stays so: we never collect more.
    """
    ours = {o["provider_order_id"]: o for o in db.all_orders() if o["status"] == "confirmed"}
    orders = provider.list_orders().body["orders"]
    live = {o["id"]: o for o in orders if o["status"] == "live"}
    assert ours.keys() == live.keys()
    for provider_order_id, order in ours.items():
        right = pricing.price_cart(order["lines"])
        billed = live[provider_order_id]["amount_cents"]
        assert (order["lines"], order["total"]) == (right["lines"], right["total"])
        assert order["charged"] == billed / 100
        if order["order_id"] in billed_less:
            assert billed < pricing.to_cents(right["total"])
        else:
            assert billed == pricing.to_cents(right["total"])
    assert all(o["amount_cents"] == 0 for o in orders if o["status"] == "cancelled")
    assert all(o["charged"] == 0 for o in db.all_orders() if o["status"] == "cancelled")
    assert provider.list_holds().body["holds"] == []


@pytest.fixture
def bad_week(client):
    return make_bad_week()


def make_bad_week():
    """One of every problem we know, and some orders that are fine."""
    provider.reset(stock={"TEAPOT": 5})
    week = {
        "fine": bought("ann", {"KETTLE": 1}, 1999),
        "cancelled": bought("ann", {"COFFEE": 4}, 2482, request_id="x", status="cancelled"),
        "rounding": bought("bob", {"COFFEE": 4}, 2482),
        "cut_off_cent": bought("cleo", {"KETTLE": 1}, 1998, total=19.99),
        "mugs": bought("dan", {"MUG-MEDIUM": 6}, 3000),
        "first": bought("eve", {"TEA-BLACK": 2}, 760),
        "second": bought("eve", {"TEA-BLACK": 2}, 760),
        "timed_out": bought("fay", {"KETTLE": 1, "TEA-BLACK": 2}, 2759),
    }
    week["extra_copy"] = only_at_provider("fay", {"KETTLE": 1, "TEA-BLACK": 2}, 2759, "fay-lost")
    week["never_ours"] = only_at_provider("gus", {"SPOON": 6}, 600, "gus-lost")
    week["half_cancelled"] = only_at_provider("hal", {"SPOON": 3}, 300, "hal-lost")
    provider.cancel_order(week["half_cancelled"])  # cancelled, but never refunded
    provider.create_order("refused", "ida", [{"sku": "GRINDER", "quantity": 2}, {"sku": "TEAPOT", "quantity": 99}], 1)
    assert provider.list_holds().body["holds"]
    return week


def billed_too_little(week):
    return week["rounding"], week["cut_off_cent"]


def test_everything_follows_the_rules_after_the_repair(bad_week):
    repair.main()
    check_the_rules(billed_less=billed_too_little(bad_week))


def test_prices_are_corrected_also_on_cancelled_orders(bad_week):
    repair.main()
    totals = {name: db.get_order(bad_week[name])["total"] for name in ("fine", "cancelled", "rounding", "mugs")}
    assert totals == {"fine": 19.99, "cancelled": 24.84, "rounding": 24.84, "mugs": 24.00}


def test_orders_billed_too_little_are_corrected_only_on_our_side(bad_week, capsys):
    """Our records show the right price and what was really billed. The provider is not touched."""
    def at_the_provider():
        return [provider.get_order(db.get_order(order_id)["provider_order_id"]).body
                for order_id in billed_too_little(bad_week)]
    before = at_the_provider()
    repair.main()
    assert at_the_provider() == before
    ours = [db.get_order(order_id) for order_id in billed_too_little(bad_week)]
    assert [(order["total"], order["charged"]) for order in ours] == [(24.84, 24.82), (19.99, 19.98)]
    assert ours[0]["lines"][0]["line_total"] == 24.84
    assert ("NOT COLLECTED: 2 orders are billed less than their total, 0.03 together: %d, %d"
            % billed_too_little(bad_week)) in capsys.readouterr().out


def test_no_bill_is_ever_raised(bad_week, monkeypatch):
    real, changes = provider.set_amount, []

    def set_amount(provider_order_id, cents):
        changes.append((at_provider(provider_order_id)[1], cents))
        return real(provider_order_id, cents)
    monkeypatch.setattr(provider, "set_amount", set_amount)
    repair.main()
    assert changes
    assert all(now <= before for before, now in changes)


def test_a_wrong_total_with_the_right_bill_is_corrected(client):
    order_id = bought("ann", {"COFFEE": 4}, 2484, total=24.82)
    repair.main()
    assert (db.get_order(order_id)["total"], db.get_order(order_id)["charged"]) == (24.84, 24.84)
    check_the_rules()


def test_orders_we_do_not_have_are_cancelled_and_refunded(bad_week):
    repair.main()
    for name in ("extra_copy", "never_ours", "half_cancelled"):
        assert at_provider(bad_week[name]) == ("cancelled", 0)
    assert db.get_order(bad_week["timed_out"])["charged"] == 27.59


def test_the_first_of_two_orders_for_one_purchase_is_kept(bad_week, client):
    before = len(db.all_orders())
    repair.main()
    first, second = db.get_order(bad_week["first"]), db.get_order(bad_week["second"])
    assert (first["status"], first["charged"]) == ("confirmed", 7.60)
    assert (second["status"], second["charged"]) == ("cancelled", 0)
    assert at_provider(second["provider_order_id"]) == ("cancelled", 0)
    assert len(db.all_orders()) == before  # nothing is deleted
    again = place(client, {"TEA-BLACK": 2}, customer_id="eve", request_id="r")
    assert (again.status_code, again.json()["order_id"]) == (200, first["order_id"])


def test_a_repeated_request_gets_the_order_that_still_counts(client):
    cancelled = bought("eve", {"KETTLE": 1}, 1999, status="cancelled")
    confirmed = bought("eve", {"KETTLE": 1}, 1999)
    assert cancelled < confirmed
    assert db.find_order("eve", "r")["order_id"] == confirmed


def test_reserved_stock_goes_back_on_sale(bad_week):
    reserved = provider.stock("GRINDER")
    repair.main()
    assert provider.stock("GRINDER") == reserved + 2


def test_a_second_run_changes_nothing(bad_week, capsys):
    repair.main()
    after_one = everything()
    capsys.readouterr()
    repair.main()
    assert everything() == after_one
    printed = capsys.readouterr().out.splitlines()
    assert [line.split(":")[0] for line in printed] == ["NOT COLLECTED", "Done. 0 orders need a person to look at them."]


def test_an_interrupted_repair_can_be_finished(client, monkeypatch, tmp_path):
    """Stop before every single change in turn, each time on a fresh week, and run it again."""
    changes = [(provider, "cancel_order"), (provider, "set_amount"), (provider, "release"),
               (db, "mark_cancelled"), (db, "update_prices"), (db, "set_charged")]

    def repair_until(allowed):
        """Returns True if the repair finished, False if it was stopped after that many changes."""
        done = []

        def counted(real):
            def call(*args):
                if len(done) == allowed:
                    raise InterruptedError()
                done.append(real)
                return real(*args)
            return call
        with monkeypatch.context() as patch:
            for module, name in changes:
                patch.setattr(module, name, counted(getattr(module, name)))
            try:
                repair.main()
                return True
            except InterruptedError:
                return False

    for allowed in range(200):
        monkeypatch.setenv("ORDERS_DB", str(tmp_path / ("week-%d.db" % allowed)))
        db.init()
        week = make_bad_week()
        finished = repair_until(allowed)
        repair.main()
        check_the_rules(billed_less=billed_too_little(week))
        if finished:
            break
    assert finished and allowed > 10


def test_what_cannot_be_known_is_reported_and_left_alone(client, capsys):
    fine = bought("ann", {"KETTLE": 1}, 1999)
    gone = bought("bob", {"KETTLE": 1}, 1999)
    provider.cancel_order(db.get_order(gone)["provider_order_id"])
    before = db.all_orders()
    repair.main()
    assert "NOT RESOLVED: order %d: the provider has cancelled it" % gone in capsys.readouterr().out
    assert db.all_orders() == before
    assert at_provider(db.get_order(fine)["provider_order_id"]) == ("live", 1999)


def test_too_much_shop_credit_is_reported_and_left_alone(client, capsys):
    connection = db.connect()
    connection.execute("INSERT INTO credits (customer_id, amount, note, created_at) VALUES ('ann', 30, 'Sorry', '')")
    connection.commit()
    connection.close()
    repair.main()
    assert "NOT CHANGED: ann holds 30.00" in capsys.readouterr().out
    assert db.credit_balance("ann") == 30
