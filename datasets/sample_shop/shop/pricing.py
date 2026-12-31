from shop.config import SETTINGS
from shop.store import Store


def order_total(store: Store, items: dict[str, int]) -> int:
    subtotal = sum(store.products[pid].price * qty for pid, qty in items.items())
    return subtotal + subtotal * SETTINGS["tax_percent"] // 100
