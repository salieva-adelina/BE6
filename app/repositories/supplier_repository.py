from uuid import UUID
from sqlalchemy.orm import Session
from app.models.models import Supplier
from app.schemas.schemas import SupplierCreate


class SupplierRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, dto: SupplierCreate) -> Supplier:
        supplier = Supplier(name=dto.name, phone_number=dto.phone_number)
        self.db.add(supplier)
        self.db.commit()
        self.db.refresh(supplier)
        return supplier

    def get(self, supplier_id: UUID) -> Supplier | None:
        return self.db.get(Supplier, supplier_id)

    def list(self) -> list[Supplier]:
        return self.db.query(Supplier).order_by(Supplier.name).all()
