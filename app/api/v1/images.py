from uuid import UUID
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import Response
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.repositories.image_repository import ImageRepository
from app.schemas.schemas import ImageRead
from app.services.redis_cache import cache_product_image, delete_product_image_cache, get_cached_product_image

router = APIRouter(prefix="/images", tags=["images"])


@router.post("/product/{product_id}", response_model=ImageRead, status_code=201)
def upload_product_image(product_id: UUID, file: UploadFile = File(...), db: Session = Depends(get_db)):
    image_bytes = file.file.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Empty image file")
    try:
        image = ImageRepository(db).create_or_replace(product_id, image_bytes)
        cache_product_image(product_id, image.id, image_bytes)
        return image
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.get("/product/{product_id}")
def get_product_image(product_id: UUID, db: Session = Depends(get_db)):
    cached = get_cached_product_image(product_id)
    if cached:
        return Response(
            cached,
            media_type="application/octet-stream",
            headers={"Content-Disposition": f"attachment; filename=product-{product_id}.bin", "X-Cache": "HIT"},
        )
    image = ImageRepository(db).get_by_product_id(product_id)
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    cache_product_image(product_id, image.id, image.image)
    return Response(
        image.image,
        media_type="application/octet-stream",
        headers={"Content-Disposition": f"attachment; filename=product-{product_id}.bin", "X-Cache": "MISS"},
    )


@router.get("/{image_id}")
def get_image_by_id(image_id: UUID, db: Session = Depends(get_db)):
    image = ImageRepository(db).get_by_id(image_id)
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    cache_product_image(image.product_id, image.id, image.image)
    return Response(
        image.image,
        media_type="application/octet-stream",
        headers={"Content-Disposition": f"attachment; filename=image-{image_id}.bin"},
    )


@router.delete("/{image_id}", status_code=204)
def delete_image(image_id: UUID, db: Session = Depends(get_db)):
    repo = ImageRepository(db)
    image = repo.get_by_id(image_id)
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    product_id = image.product_id
    repo.delete(image_id)
    delete_product_image_cache(product_id=product_id, image_id=image_id)
    return None
