import asyncio
import json
from typing import Any
from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        self.active_websockets: list[WebSocket] = []
        self.sse_queues: list[asyncio.Queue[str]] = []

    async def connect_websocket(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_websockets.append(websocket)

    def disconnect_websocket(self, websocket: WebSocket) -> None:
        if websocket in self.active_websockets:
            self.active_websockets.remove(websocket)

    def add_sse_client(self) -> asyncio.Queue[str]:
        queue: asyncio.Queue[str] = asyncio.Queue()
        self.sse_queues.append(queue)
        return queue

    def remove_sse_client(self, queue: asyncio.Queue[str]) -> None:
        if queue in self.sse_queues:
            self.sse_queues.remove(queue)

    async def broadcast_product_update(self, event: dict[str, Any]) -> None:
        message = json.dumps(event, default=str)

        disconnected = []
        for websocket in self.active_websockets:
            try:
                await websocket.send_text(message)
            except Exception:
                disconnected.append(websocket)
        for websocket in disconnected:
            self.disconnect_websocket(websocket)

        for queue in list(self.sse_queues):
            await queue.put(message)


manager = ConnectionManager()
