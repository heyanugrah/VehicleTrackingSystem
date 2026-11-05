from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict, List

class ConnectionManager:
    def __init__(self):
        # Maps a device's mac_address to a list of open browser connections
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, mac_address: str):
        await websocket.accept()
        if mac_address not in self.active_connections:
            self.active_connections[mac_address] = []
        self.active_connections[mac_address].append(websocket)

    def disconnect(self, websocket: WebSocket, mac_address: str):
        if mac_address in self.active_connections:
            if websocket in self.active_connections[mac_address]:
                self.active_connections[mac_address].remove(websocket)
            if not self.active_connections[mac_address]:
                del self.active_connections[mac_address]

    async def broadcast_to_device(self, mac_address: str, message: dict):
        if mac_address in self.active_connections:
            for connection in self.active_connections[mac_address]:
                await connection.send_json(message)

manager = ConnectionManager()