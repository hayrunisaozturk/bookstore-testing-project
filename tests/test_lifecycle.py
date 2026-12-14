"""Tests for the order lifecycle: ship() and cancel().

Requirements T1-T5 (and O6/O7 for the NONE row). Design rows: docs/design_orders.md,
section 3 (state-transition table) and the 1-switch sequences.
The "place" column for existing IDs is tested in test_inventory.py (EP-I-DUP-*).
Store from the `shop` fixture: A = 5. Every order here is place("O1", "A", 2, 1000),
so stock A is 3 while the order is reserved.
"""
import pytest


def placed_order(shop):
    shop.place("O1", "A", 2, 1000)
    return shop


# --- Row NONE (ID not registered) -----------------------------------------------------

@pytest.mark.req("O7", "T1")
def test_valid_place_enters_placed_state(shop):
    """ST-NONE-place: NONE -> PLACED, stock reserved."""
    placed_order(shop)
    assert shop.orders["O1"]["status"] == "PLACED"
    assert shop.stock["A"] == 3


@pytest.mark.req("O6")
def test_invalid_place_leaves_id_unregistered(shop, snapshot):
    """ST-NONE-place-invalid: the ID stays unregistered and nothing changes."""
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place("O1", "A", 0, 1000)
    assert "O1" not in shop.orders
    assert snapshot(shop) == before


@pytest.mark.req("T5")
@pytest.mark.parametrize("event", [
    pytest.param("ship", id="ST-NONE-ship"),
    pytest.param("cancel", id="ST-NONE-cancel"),
])
def test_unknown_order_id_raises_key_error(shop, snapshot, event):
    placed_order(shop)  # another order exists; "O9" does not
    before = snapshot(shop)
    with pytest.raises(KeyError):
        getattr(shop, event)("O9")
    assert snapshot(shop) == before


# --- Row PLACED (valid transitions) --------------------------------------------------

@pytest.mark.req("T1", "T2")
def test_ship_placed_order(shop):
    """ST-PLACED-ship: PLACED -> SHIPPED, stock unchanged."""
    placed_order(shop)
    shop.ship("O1")
    assert shop.orders["O1"] == {"sku": "A", "quantity": 2, "total": 3000,
                                 "status": "SHIPPED"}
    assert shop.stock["A"] == 3


@pytest.mark.req("T1", "T3")
def test_cancel_placed_order_restores_stock(shop):
    """ST-PLACED-cancel: PLACED -> CANCELLED, reserved stock is restored."""
    placed_order(shop)
    shop.cancel("O1")
    assert shop.orders["O1"]["status"] == "CANCELLED"
    assert shop.stock["A"] == 5


# --- Rows SHIPPED and CANCELLED (terminal states, invalid transitions) ---------------

@pytest.mark.parametrize("first, second", [
    pytest.param("ship", "ship", id="ST-SHIPPED-ship", marks=pytest.mark.req("T1", "T4")),
    pytest.param("ship", "cancel", id="ST-SHIPPED-cancel", marks=pytest.mark.req("T1", "T4")),
    pytest.param("cancel", "ship", id="ST-CANCELLED-ship", marks=pytest.mark.req("T1", "T4")),
    pytest.param("cancel", "cancel", id="ST-CANCELLED-cancel",
                 marks=pytest.mark.req("T1", "T3", "T4")),
])
def test_transition_from_terminal_state_is_rejected_and_changes_nothing(shop, snapshot,
                                                                        first, second):
    placed_order(shop)
    getattr(shop, first)("O1")
    before = snapshot(shop)
    with pytest.raises(ValueError):
        getattr(shop, second)("O1")
    assert snapshot(shop) == before


# --- 1-switch sequences ---------------------------------------------------------------

@pytest.mark.req("T1", "T4")
def test_sequence_place_ship_cancel(shop):
    """SEQ-PLACE-SHIP-CANCEL: a shipped order cannot be cancelled; stock is not returned."""
    placed_order(shop)
    shop.ship("O1")
    with pytest.raises(ValueError):
        shop.cancel("O1")
    assert shop.orders["O1"]["status"] == "SHIPPED"
    assert shop.stock["A"] == 3


@pytest.mark.req("T3", "T4")
def test_sequence_place_cancel_cancel(shop):
    """SEQ-PLACE-CANCEL-CANCEL: stock is restored exactly once (5, not 7)."""
    placed_order(shop)
    shop.cancel("O1")
    with pytest.raises(ValueError):
        shop.cancel("O1")
    assert shop.orders["O1"]["status"] == "CANCELLED"
    assert shop.stock["A"] == 5
