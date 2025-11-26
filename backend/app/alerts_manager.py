# backend/app/alerts_manager.py
from typing import List
from fastapi import WebSocket

class AlertsConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        # שולח את ההודעה לכל הקליינטים המחוברים
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(connection)

        # מנקה חיבורים שבורים
        for conn in disconnected:
            self.disconnect(conn)
