"""Every error path must raise the specified exception type with a non-empty message.

Added in mutation round 2. The brief defines only the exception types, not the message texts,
so the tests do not compare the text (that would over-specify the requirement). They check that
the exception carries some explanation, because an empty error message is not diagnosable.
These tests kill mutants M39-M45, which replace an error message with an empty string.
"""
import pytest

from bookstore.pricing import discount_rate, shipping_fee


def assert_has_message(excinfo):
    assert str(excinfo.value).strip() != ""


@pytest.mark.req("P1")
@pytest.mark.parametrize("func", [
    pytest.param(discount_rate, id="MSG-discount-negative"),
    pytest.param(shipping_fee, id="MSG-shipping-negative"),
])
def test_negative_subtotal_error_has_message(func):
    with pytest.raises(ValueError) as excinfo:
        func(-1, False, False)
    assert_has_message(excinfo)


@pytest.mark.req("O1", "O6")
def test_duplicate_order_error_has_message(shop):
    shop.place("O1", "A", 1, 100)
    with pytest.raises(ValueError) as excinfo:
        shop.place("O1", "A", 1, 100)
    assert_has_message(excinfo)


@pytest.mark.req("O2", "O6")
def test_invalid_order_error_has_message(shop):
    with pytest.raises(ValueError) as excinfo:
        shop.place("O1", "X", 1, 100)
    assert_has_message(excinfo)


@pytest.mark.req("O5", "O6")
def test_insufficient_stock_error_has_message(shop):
    with pytest.raises(ValueError) as excinfo:
        shop.place("O1", "A", 6, 100)
    assert_has_message(excinfo)


@pytest.mark.req("T1", "T4")
@pytest.mark.parametrize("event", [
    pytest.param("ship", id="MSG-ship-shipped"),
    pytest.param("cancel", id="MSG-cancel-shipped"),
])
def test_invalid_transition_error_has_message(shop, event):
    shop.place("O1", "A", 1, 100)
    shop.ship("O1")
    with pytest.raises(ValueError) as excinfo:
        getattr(shop, event)("O1")
    assert_has_message(excinfo)