from datetime import datetime
from decimal import Decimal
from uuid import UUID
from pydantic import BaseModel, Field


class SupplierCreate(BaseModel):
    name: str = Field(..., min_length=1, examples=["TechnoSupplier"])
    phone_number: str = Field(..., min_length=5, examples=["+79991234567"])


class SupplierRead(BaseModel):
    id: UUID
    name: str
    phone_number: str

    model_config = {"from_attributes": True}


class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, examples=["Samsung Washing Machine"])
    category: str = Field(..., min_length=1, examples=["washing_machine"])
    price: Decimal = Field(..., gt=0, examples=[49999.99])
    available_stock: int = Field(..., ge=0, examples=[10])
    supplier_id: UUID


class ProductRead(BaseModel):
    id: UUID
    name: str
    category: str
    price: Decimal
    available_stock: int
    last_update_date: datetime | None
    supplier_id: UUID

    model_config = {"from_attributes": True}


class ProductEvent(BaseModel):
    event_type: str = "product_updated"
    product_id: UUID
    name: str
    price: Decimal
    available_stock: int
    last_update_date: datetime | None = None


class ProductUpdateEventMessage(BaseModel):
    product_id: UUID
    price: Decimal = Field(..., gt=0)
    available_stock: int = Field(..., ge=0)


class ImageRead(BaseModel):
    id: UUID
    product_id: UUID

    model_config = {"from_attributes": True}
