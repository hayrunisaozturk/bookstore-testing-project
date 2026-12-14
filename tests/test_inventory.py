"""Tests for Bookstore.place(): order validation, stock and stored order data.

Requirements O1-O7 (and P3 through place). Design rows: docs/design_orders.md,
sections 1 and 2. Expected values are calculated by hand from the project brief,
never copied from the implementation. Store from the `shop` fixture: A = 5, B = 20, Z = 0.
"""
import pytest


def assert_placed(shop, order_id, returned, sku, quantity, total, stock_after):
    """A successful order: return value, stored order record and new stock (O7)."""
    assert returned == total
    assert shop.orders[order_id] == {"sku": sku, "quantity": quantity,
                                     "total": total, "status": "PLACED"}
    assert shop.stock[sku] == stock_after


# --- Successful orders (EP valid classes, BVA valid values, integration rows) ---------

@pytest.mark.parametrize("sku, quantity, unit_price, premium, total, stock_after", [
    # EP valid classes
    pytest.param("A", 3, 100, False, 1300, 2, id="EP-Q-VALID",
                 marks=pytest.mark.req("O3", "O5", "O7")),
    pytest.param("A", 1, 1000, False, 2000, 4, id="EP-U-VALID",
                 marks=pytest.mark.req("O4", "O7")),
    pytest.param("B", 1, 100, False, 1100, 19, id="EP-K-EXISTS",
                 marks=pytest.mark.req("O2", "O7")),
    # BVA valid values (stock A = 5)
    pytest.param("A", 1, 100, False, 1100, 4, id="BVA-Q-1",
                 marks=pytest.mark.req("O3", "O7")),
    pytest.param("A", 4, 100, False, 1400, 1, id="BVA-Q-STOCK-1",
                 marks=pytest.mark.req("O5", "O7")),
    pytest.param("A", 5, 100, False, 1500, 0, id="BVA-Q-STOCK",
                 marks=pytest.mark.req("O5", "O7")),
    pytest.param("A", 1, 1, False, 1001, 4, id="BVA-U-1",
                 marks=pytest.mark.req("O4", "O7")),
    # Integration rows: total is calculated through order_total
    pytest.param("A", 2, 1000, False, 3000, 3, id="EP-ORDER-BASIC",
                 marks=pytest.mark.req("O7", "P5", "P6")),
    pytest.param("B", 2, 5000, True, 9000, 18, id="EP-ORDER-PREMIUM-10000",
                 marks=pytest.mark.req("O7", "P3", "P6")),
])
def test_valid_order_is_placed_and_recorded(shop, sku, quantity, unit_price, premium,
                                            total, stock_after):
    returned = shop.place("O1", sku, quantity, unit_price, premium=premium)
    assert_placed(shop, "O1", returned, sku, quantity, total, stock_after)


@pytest.mark.req("O1", "O7")
def test_second_order_with_new_id_is_accepted(shop):
    """EP-I-NEW: a different ID is accepted; both orders are kept and stock adds up."""
    shop.place("O1", "A", 2, 100)
    returned = shop.place("O2", "A", 1, 100)
    assert_placed(shop, "O2", returned, "A", 1, 1100, 2)
    assert shop.orders["O1"]["status"] == "PLACED"


# --- Invalid orders: ValueError and nothing changes (single-fault rule) --------------

@pytest.mark.parametrize("sku, quantity, unit_price", [
    pytest.param("A", -1, 100, id="EP-Q-NEG", marks=pytest.mark.req("O3", "O6")),
    pytest.param("A", -1, 100, id="BVA-Q-MINUS1", marks=pytest.mark.req("O3", "O6")),
    pytest.param("A", 0, 100, id="BVA-Q-0", marks=pytest.mark.req("O3", "O6")),
    pytest.param("A", 6, 100, id="EP-Q-OVER", marks=pytest.mark.req("O5", "O6")),
    pytest.param("A", 6, 100, id="BVA-Q-STOCK+1", marks=pytest.mark.req("O5", "O6")),
    pytest.param("A", 1, -1, id="EP-U-NEG", marks=pytest.mark.req("O4", "O6")),
    pytest.param("A", 1, -1, id="BVA-U-MINUS1", marks=pytest.mark.req("O4", "O6")),
    pytest.param("A", 1, 0, id="BVA-U-0", marks=pytest.mark.req("O4", "O6")),
    pytest.param("X", 1, 100, id="EP-K-UNKNOWN", marks=pytest.mark.req("O2", "O6")),
    pytest.param("Z", 1, 100, id="EP-K-ZERO", marks=pytest.mark.req("O5", "O6")),
])
def test_invalid_order_raises_value_error_and_changes_nothing(shop, snapshot, sku,
                                                              quantity, unit_price):
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place("O1", sku, quantity, unit_price)
    assert snapshot(shop) == before


# --- Duplicate order IDs (also the "place" column of the state table) ----------------

@pytest.mark.req("O1", "O6")
@pytest.mark.parametrize("events", [
    pytest.param([], id="EP-I-DUP-PLACED"),             # also ST-PLACED-place
    pytest.param(["ship"], id="EP-I-DUP-SHIPPED"),      # also ST-SHIPPED-place
    pytest.param(["cancel"], id="EP-I-DUP-CANCELLED"),  # also ST-CANCELLED-place (assumption A1)
])
def test_duplicate_order_id_is_rejected_and_changes_nothing(shop, snapshot, events):
    shop.place("O1", "A", 2, 100)
    for event in events:
        getattr(shop, event)("O1")
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place("O1", "B", 1, 100)  # otherwise valid order
    assert snapshot(shop) == before
