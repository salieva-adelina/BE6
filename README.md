# ShopAPI Events — RabbitMQ + WebSocket + SSE + Redis

Проект для блока про брокеры сообщений, WebSockets, SSE и Redis.

## Что реализовано

- **Gateway / API** на FastAPI.
- **PostgreSQL** для товаров и изображений.
- **RabbitMQ** как брокер сообщений.
- **Worker** — по таймеру выбирает случайный товар, меняет цену и остаток, отправляет событие в RabbitMQ.
- **Gateway consumer** — слушает RabbitMQ, обновляет товар в PostgreSQL и рассылает событие клиентам через WebSocket и SSE.
- **Redis** — кэширует фотографии товаров.
- **JS echo-клиенты** для WebSocket и SSE, которые выводят обновления в консоль браузера.

## Запуск

```bash
docker compose up --build -d
```

Swagger:

```text
http://localhost:8000/swagger/index.html
```

Главная страница с echo-клиентами:

```text
http://localhost:8000/
```

RabbitMQ Management UI:

```text
http://localhost:15672
login: guest
password: guest
```

## Как проверить

1. Открой Swagger: `http://localhost:8000/swagger/index.html`.
2. Создай поставщика через `POST /api/v1/suppliers`.
3. Создай товар через `POST /api/v1/products`.
4. Открой `http://localhost:8000/` и консоль браузера.
5. Worker каждые несколько секунд будет генерировать обновления товара.
6. Обновления появятся в консоли через WebSocket и SSE.

## Основной flow

```text
Worker
  -> RabbitMQ exchange product_events
  -> queue product_updates
  -> Gateway consumer
  -> PostgreSQL update products
  -> WebSocket clients
  -> SSE clients
```

## Redis cache flow для изображений

```text
GET /api/v1/images/product/{product_id}
  -> Gateway ищет image:product:{product_id} в Redis
  -> если есть, отдаёт из Redis
  -> если нет, читает PostgreSQL, кладёт в Redis и отдаёт клиенту
```
