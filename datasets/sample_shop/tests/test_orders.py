import pytest

from shop.models import Product, User
from shop.orders import latest_order, order_summary, place_order
from shop.store import Store


@pytest.fixture
def store():
    s = Store()
    s.users["u1"] = User("u1", "Asha")
    s.products["p1"] = Product("p1", "Keyboard", price=500, stock=5)
    return s


def test_total_includes_tax_and_stock_drops(store):
    order = place_order(store, "u1", {"p1": 2})
    assert order.total == 1180
    assert store.products["p1"].stock == 3


@pytest.mark.parametrize(
    "user_id, items",
    [("nobody", {"p1": 1}), ("u1", {"missing": 1}), ("u1", {"p1": 6})],
)
def test_invalid_orders_are_rejected(store, user_id, items):
    with pytest.raises(ValueError):
        place_order(store, user_id, items)


def test_latest_order_when_none(store):
    assert latest_order(store, "u1") is None


def test_summary(store):
    order = place_order(store, "u1", {"p1": 1})
    assert order_summary(store, order) == "Asha: Rs. 590"
