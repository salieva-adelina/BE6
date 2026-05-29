import asyncio
import json
import threading
import time
import pika
from app.config import settings
from app.db.session import SessionLocal
from app.repositories.product_repository import ProductRepository
from app.schemas.schemas import ProductUpdateEventMessage
from app.services.realtime import manager


def _connect_with_retry() -> pika.BlockingConnection:
    params = pika.URLParameters(settings.rabbitmq_url)
    last_error = None
    for _ in range(30):
        try:
            return pika.BlockingConnection(params)
        except Exception as exc:
            last_error = exc
            time.sleep(2)
    raise RuntimeError(f"RabbitMQ is unavailable: {last_error}")


def publish_product_update(product_id: str, price: str, available_stock: int) -> None:
    connection = _connect_with_retry()
    channel = connection.channel()
    channel.exchange_declare(exchange=settings.rabbitmq_exchange, exchange_type="direct", durable=True)
    body = json.dumps({
        "product_id": product_id,
        "price": price,
        "available_stock": available_stock,
    })
    channel.basic_publish(
        exchange=settings.rabbitmq_exchange,
        routing_key=settings.rabbitmq_routing_key,
        body=body.encode("utf-8"),
        properties=pika.BasicProperties(delivery_mode=2, content_type="application/json"),
    )
    connection.close()


def start_product_update_consumer(loop: asyncio.AbstractEventLoop) -> None:
    def run() -> None:
        connection = _connect_with_retry()
        channel = connection.channel()
        channel.exchange_declare(exchange=settings.rabbitmq_exchange, exchange_type="direct", durable=True)
        channel.queue_declare(queue=settings.rabbitmq_queue, durable=True)
        channel.queue_bind(
            exchange=settings.rabbitmq_exchange,
            queue=settings.rabbitmq_queue,
            routing_key=settings.rabbitmq_routing_key,
        )
        channel.basic_qos(prefetch_count=1)

        def on_message(ch, method, properties, body):
            db = SessionLocal()
            try:
                payload = json.loads(body.decode("utf-8"))
                message = ProductUpdateEventMessage.model_validate(payload)
                product = ProductRepository(db).update_price_and_stock(
                    product_id=message.product_id,
                    price=message.price,
                    available_stock=message.available_stock,
                )
                if product:
                    event = {
                        "event_type": "product_updated",
                        "product_id": str(product.id),
                        "name": product.name,
                        "price": str(product.price),
                        "available_stock": product.available_stock,
                        "last_update_date": product.last_update_date.isoformat() if product.last_update_date else None,
                    }
                    asyncio.run_coroutine_threadsafe(manager.broadcast_product_update(event), loop)
                ch.basic_ack(delivery_tag=method.delivery_tag)
            except Exception as exc:
                print(f"[gateway-consumer] failed to process message: {exc}", flush=True)
                ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
            finally:
                db.close()

        print("[gateway-consumer] listening RabbitMQ product_updates queue", flush=True)
        channel.basic_consume(queue=settings.rabbitmq_queue, on_message_callback=on_message)
        channel.start_consuming()

    thread = threading.Thread(target=run, daemon=True)
    thread.start()
