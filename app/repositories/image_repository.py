from uuid import UUID
from sqlalchemy.orm import Session
from app.models.models import Product, ProductImage


class ImageRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_or_replace(self, product_id: UUID, image_bytes: bytes) -> ProductImage:
        product = self.db.get(Product, product_id)
        if not product:
            raise ValueError("Product not found")
        image = self.db.query(ProductImage).filter(ProductImage.product_id == product_id).first()
        if image:
            image.image = image_bytes
        else:
            image = ProductImage(product_id=product_id, image=image_bytes)
            self.db.add(image)
        self.db.commit()
        self.db.refresh(image)
        return image

    def get_by_id(self, image_id: UUID) -> ProductImage | None:
        return self.db.get(ProductImage, image_id)

    def get_by_product_id(self, product_id: UUID) -> ProductImage | None:
        return self.db.query(ProductImage).filter(ProductImage.product_id == product_id).first()

    def delete(self, image_id: UUID) -> bool:
        image = self.get_by_id(image_id)
        if not image:
            return False
        self.db.delete(image)
        self.db.commit()
        return True
