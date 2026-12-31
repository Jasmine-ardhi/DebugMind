from shop.models import Order
from shop.pricing import order_total
from shop.store import Store


def place_order(store: Store, user_id: str, items: dict[str, int]) -> Order:
    if store.get_user(user_id) is None:
        raise ValueError("unknown user")
    for product_id, quantity in items.items():
        product = store.get_product(product_id)
        if product is None:
            raise ValueError("unknown product")
        if quantity <= 0 or quantity > product.stock:
            raise ValueError("invalid quantity")

    order = Order(user_id, items, order_total(store, items))
    for product_id, quantity in items.items():
        store.products[product_id].stock -= quantity
    store.orders.append(order)
    return order


def latest_order(store: Store, user_id: str) -> Order | None:
    orders = store.orders_for(user_id)
    return orders[-1] if orders else None


def order_summary(store: Store, order: Order) -> str:
    user = store.get_user(order.user_id)
    name = user.name if user else "Unknown"
    return f"{name}: Rs. {order.total}"
