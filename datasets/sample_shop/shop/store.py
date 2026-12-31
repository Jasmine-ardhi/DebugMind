from shop.models import Order, Product, User


class Store:
    def __init__(self) -> None:
        self.users: dict[str, User] = {}
        self.products: dict[str, Product] = {}
        self.orders: list[Order] = []

    def get_user(self, user_id: str) -> User | None:
        return self.users.get(user_id)

    def get_product(self, product_id: str) -> Product | None:
        return self.products.get(product_id)

    def orders_for(self, user_id: str) -> list[Order]:
        return [order for order in self.orders if order.user_id == user_id]
