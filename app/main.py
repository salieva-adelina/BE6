import asyncio
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.api.v1 import events, images, products, suppliers
from app.db.session import Base, engine, SessionLocal
from app.models import models  # noqa: F401 - registers SQLAlchemy models
from app.repositories.product_repository import ProductRepository
from app.repositories.supplier_repository import SupplierRepository
from app.schemas.schemas import ProductCreate, SupplierCreate
from app.services.rabbitmq import start_product_update_consumer

app = FastAPI(
    title="ShopAPI Events",
    description="Gateway with RabbitMQ events, WebSockets, SSE and Redis image cache",
    version="1.0.0",
    docs_url="/swagger/index.html",
    redoc_url=None,
)

app.include_router(suppliers.router, prefix="/api/v1")
app.include_router(products.router, prefix="/api/v1")
app.include_router(images.router, prefix="/api/v1")
app.include_router(events.router, prefix="/api/v1")
app.mount("/", StaticFiles(directory="static", html=True), name="static")


def seed_data_if_empty() -> None:
    db = SessionLocal()
    try:
        product_repo = ProductRepository(db)
        if product_repo.list():
            return
        supplier = SupplierRepository(db).create(SupplierCreate(name="Default Supplier", phone_number="+79990000000"))
        product_repo.create(ProductCreate(
            name="Demo Refrigerator",
            category="refrigerator",
            price="59999.99",
            available_stock=5,
            supplier_id=supplier.id,
        ))
        product_repo.create(ProductCreate(
            name="Demo Kettle",
            category="kettle",
            price="3999.99",
            available_stock=20,
            supplier_id=supplier.id,
        ))
    finally:
        db.close()


@app.on_event("startup")
async def startup() -> None:
    Base.metadata.create_all(bind=engine)
    seed_data_if_empty()
    loop = asyncio.get_running_loop()
    start_product_update_consumer(loop)


@app.get("/health", tags=["service"])
def health():
    return {"status": "ok"}
