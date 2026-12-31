from dataclasses import dataclass


@dataclass
class User:
    id: str
    name: str


@dataclass
class Product:
    id: str
    name: str
    price: int
    stock: int


@dataclass
class Order:
    user_id: str
    items: dict[str, int]  # product id -> quantity
    total: int
