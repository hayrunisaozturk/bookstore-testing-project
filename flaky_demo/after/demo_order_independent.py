"""Repaired version of demo_order_dependent.py: every test is isolated.

Repair: each test creates its own Bookstore (no shared state) and arranges everything it needs,
so the result no longer depends on the execution order.
"""
from bookstore.orders import Bookstore


def new_shop():
    return Bookstore({"A": 5})


def test_place_reduces_stock():
    shop = new_shop()
    shop.place("O1", "A", 2, 1000)
    assert shop.stock["A"] == 3


def test_cancel_restores_stock():
    shop = new_shop()
    shop.place("O1", "A", 2, 1000)       # arrange its own order instead of relying on another test
    shop.cancel("O1")
    assert shop.stock["A"] == 5


def test_new_store_has_full_stock():
    shop = new_shop()
    assert shop.stock["A"] == 5
