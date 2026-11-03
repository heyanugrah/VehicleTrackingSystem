from fastapi import APIRouter
from fastapi import WebSocket, WebSocketDisconnect
from ui.services.websocket_service import manager


router = APIRouter(prefix="/ws",tags=["websocket"])

@router.websocket("/track/{mac_address}")
async def websocket_tracking_endpoint(websocket: WebSocket, mac_address: str):
    """Frontend connects here to watch a specific vehicle on the map."""
    await manager.connect(websocket, mac_address)
    try:
        while True:
            # Keep connection open. We don't expect the browser to send data, just receive it.
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket, mac_address)