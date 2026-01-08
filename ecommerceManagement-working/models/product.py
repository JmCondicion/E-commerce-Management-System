# models/product.py
from typing import Optional
from datetime import datetime


class Product:
    """
    Domain object representing one product row.
    The DAO converts DB tuples into this object and vice-versa.
    """

    def __init__(
        self,
        product_id: Optional[int] = None,
        category_id: Optional[int] = None,
        name: str = "",
        description: str = "",
        price: float = 0.0,
        stock: int = 0,
        image: Optional[str] = None,
        created_at: Optional[datetime] = None,
    ):
        self.id = product_id
        self.category_id = category_id
        self.name = name
        self.description = description
        self.price = price
        self.stock = stock
        self.image = image  # base64 string OR file path – DAO decides
        self.created_at = created_at

    # ---- convenience factory for updates ----
    @staticmethod
    def for_update(
        product_id: int,
        category_id: int,
        name: str,
        description: str,
        price: float,
        stock: int,
        image: Optional[str],
    ) -> "Product":
        """
        Build a Product instance that contains *all* fields required for
        an UPDATE query (DAO will turn the image into base64 if needed).
        """
        return Product(
            product_id=product_id,
            category_id=category_id,
            name=name,
            description=description,
            price=price,
            stock=stock,
            image=image,
        )

    def __str__(self) -> str:
        return f"Product(id={self.id}, name='{self.name}', price={self.price}, stock={self.stock})"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "category_id": self.category_id,
            "name": self.name,
            "description": self.description,
            "price": self.price,
            "stock": self.stock,
            "image": self.image,
            "created_at": self.created_at,
        }