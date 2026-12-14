"""Intentionally order-dependent tests (flaky-test demonstration, NOT part of the final suite).

Cause: all tests share one module-level Bookstore object (shared mutable state), and
test_cancel_restores_stock silently depends on test_place_reduces_stock having run first.
"""
from bookstore.orders import Bookstore

SHOP = Bookstore({"A": 5})  # shared by every test in this module


def test_place_reduces_stock():
    SHOP.place("O1", "A", 2, 1000)
    assert SHOP.stock["A"] == 3          # only true if no other test changed SHOP before


def test_cancel_restores_stock():
    SHOP.cancel("O1")                    # needs order O1 from the test above
    assert SHOP.stock["A"] == 5


def test_new_store_has_full_stock():
    assert SHOP.stock["A"] == 5          # fails if it runs between place and cancel
