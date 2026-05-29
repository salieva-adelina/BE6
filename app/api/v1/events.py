import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
from app.services.realtime import manager

router = APIRouter(tags=["events"])


@router.websocket("/ws/products")
async def product_updates_websocket(websocket: WebSocket):
    await manager.connect_websocket(websocket)
    try:
        while True:
            # Echo-client can send anything; server keeps connection alive.
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect_websocket(websocket)


@router.get("/events/products")
async def product_updates_sse():
    queue = manager.add_sse_client()

    async def event_generator():
        try:
            while True:
                try:
                    message = await asyncio.wait_for(queue.get(), timeout=20)
                    yield f"event: product_updated\ndata: {message}\n\n"
                except asyncio.TimeoutError:
                    yield ": keep-alive\n\n"
        finally:
            manager.remove_sse_client(queue)

    return StreamingResponse(event_generator(), media_type="text/event-stream")
