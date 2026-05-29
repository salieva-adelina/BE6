from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.repositories.product_repository import ProductRepository
from app.schemas.schemas import ProductCreate, ProductRead

router = APIRouter(prefix="/products", tags=["products"])


@router.post("", response_model=ProductRead, status_code=201)
def create_product(dto: ProductCreate, db: Session = Depends(get_db)):
    try:
        return ProductRepository(db).create(dto)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.get("", response_model=list[ProductRead])
def list_products(db: Session = Depends(get_db)):
    return ProductRepository(db).list()


@router.get("/available", response_model=list[ProductRead])
def list_available_products(db: Session = Depends(get_db)):
    return ProductRepository(db).list_available()


@router.get("/{product_id}", response_model=ProductRead)
def get_product(product_id: UUID, db: Session = Depends(get_db)):
    product = ProductRepository(db).get(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.delete("/{product_id}", status_code=204)
def delete_product(product_id: UUID, db: Session = Depends(get_db)):
    deleted = ProductRepository(db).delete(product_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Product not found")
    return None
