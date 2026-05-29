from decimal import Decimal
from uuid import UUID
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.models.models import Product, Supplier
from app.schemas.schemas import ProductCreate


class ProductRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, dto: ProductCreate) -> Product:
        if not self.db.get(Supplier, dto.supplier_id):
            raise ValueError("Supplier not found")
        product = Product(
            name=dto.name,
            category=dto.category,
            price=dto.price,
            available_stock=dto.available_stock,
            supplier_id=dto.supplier_id,
        )
        self.db.add(product)
        self.db.commit()
        self.db.refresh(product)
        return product

    def get(self, product_id: UUID) -> Product | None:
        return self.db.get(Product, product_id)

    def list(self) -> list[Product]:
        return self.db.query(Product).order_by(Product.name).all()

    def list_available(self) -> list[Product]:
        return self.db.query(Product).filter(Product.available_stock > 0).order_by(Product.name).all()

    def get_random(self) -> Product | None:
        return self.db.query(Product).order_by(func.random()).first()

    def update_price_and_stock(self, product_id: UUID, price: Decimal, available_stock: int) -> Product | None:
        product = self.get(product_id)
        if not product:
            return None
        product.price = price
        product.available_stock = available_stock
        self.db.commit()
        self.db.refresh(product)
        return product

    def delete(self, product_id: UUID) -> bool:
        product = self.get(product_id)
        if not product:
            return False
        self.db.delete(product)
        self.db.commit()
        return True
