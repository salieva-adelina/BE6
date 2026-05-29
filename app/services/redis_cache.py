from uuid import UUID
import redis
from app.config import settings


redis_client = redis.from_url(settings.redis_url, decode_responses=False)


def product_image_key(product_id: UUID | str) -> str:
    return f"image:product:{product_id}"


def image_id_key(image_id: UUID | str) -> str:
    return f"image:id:{image_id}"


def get_cached_product_image(product_id: UUID | str) -> bytes | None:
    return redis_client.get(product_image_key(product_id))


def cache_product_image(product_id: UUID | str, image_id: UUID | str, image: bytes, ttl_seconds: int = 3600) -> None:
    redis_client.setex(product_image_key(product_id), ttl_seconds, image)
    redis_client.setex(image_id_key(image_id), ttl_seconds, image)


def delete_product_image_cache(product_id: UUID | str | None = None, image_id: UUID | str | None = None) -> None:
    keys = []
    if product_id:
        keys.append(product_image_key(product_id))
    if image_id:
        keys.append(image_id_key(image_id))
    if keys:
        redis_client.delete(*keys)
