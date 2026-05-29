from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/shopapi"
    rabbitmq_url: str = "amqp://guest:guest@localhost:5672/"
    redis_url: str = "redis://localhost:6379/0"

    rabbitmq_exchange: str = "product_events"
    rabbitmq_queue: str = "product_updates"
    rabbitmq_routing_key: str = "product.updated"


settings = Settings()
