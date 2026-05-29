import json
import os
import random
import time
from decimal import Decimal
import pika
from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
import uuid

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://postgres:postgres@localhost:5432/shopapi")
RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
UPDATE_INTERVAL_SECONDS = int(os.getenv("UPDATE_INTERVAL_SECONDS", "5"))
EXCHANGE = "product_events"
ROUTING_KEY = "product.updated"

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


class Product(Base):
    __tablename__ = "products"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    category = Column(String(255), nullable=False)
    price = Column(Numeric(12, 2), nullable=False)
    available_stock = Column(Integer, nullable=False, default=0)
    last_update_date = Column(DateTime(timezone=True))
    supplier_id = Column(UUID(as_uuid=True), ForeignKey("suppliers.id"), nullable=False)


def connect_rabbitmq() -> pika.BlockingConnection:
    params = pika.URLParameters(RABBITMQ_URL)
    last_error = None
    for _ in range(30):
        try:
            return pika.BlockingConnection(params)
        except Exception as exc:
            last_error = exc
            time.sleep(2)
    raise RuntimeError(f"RabbitMQ is unavailable: {last_error}")


def get_random_product():
    db = SessionLocal()
    try:
        return db.query(Product).order_by(func.random()).first()
    finally:
        db.close()


def mutate(product: Product) -> dict:
    old_price = Decimal(product.price)
    price_delta_percent = Decimal(random.randint(-10, 10)) / Decimal(100)
    new_price = old_price + (old_price * price_delta_percent)
    if new_price <= 0:
        new_price = Decimal("1.00")
    new_price = new_price.quantize(Decimal("0.01"))

    stock_delta = random.randint(-3, 5)
    new_stock = max(0, int(product.available_stock) + stock_delta)
    return {
        "product_id": str(product.id),
        "price": str(new_price),
        "available_stock": new_stock,
    }


def main() -> None:
    connection = connect_rabbitmq()
    channel = connection.channel()
    channel.exchange_declare(exchange=EXCHANGE, exchange_type="direct", durable=True)
    print("[worker] started product event generator", flush=True)

    while True:
        try:
            product = get_random_product()
            if not product:
                print("[worker] no products found, waiting...", flush=True)
                time.sleep(UPDATE_INTERVAL_SECONDS)
                continue
            event = mutate(product)
            channel.basic_publish(
                exchange=EXCHANGE,
                routing_key=ROUTING_KEY,
                body=json.dumps(event).encode("utf-8"),
                properties=pika.BasicProperties(delivery_mode=2, content_type="application/json"),
            )
            print(f"[worker] sent event: {event}", flush=True)
            time.sleep(UPDATE_INTERVAL_SECONDS)
        except Exception as exc:
            print(f"[worker] error: {exc}", flush=True)
            time.sleep(UPDATE_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
