import copy

import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    """A fresh store for every test (function scope): no shared state between tests."""
    return Bookstore({"A": 5, "B": 20, "Z": 0})


@pytest.fixture
def snapshot():
    """Returns a function that copies stock and orders, to prove that nothing changed."""
    def take(store):
        return copy.deepcopy(store.stock), copy.deepcopy(store.orders)
    return take
