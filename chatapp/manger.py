from datetime import datetime
from fastapi import WebSocket


class ConnectionManager:
    def __init__(self):
        # Maps user_id -> active WebSocket
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, user_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[user_id] = websocket
        await self.broadcast_system(f"{user_id} joined the chat")
        await self.broadcast_users()

    def disconnect(self, user_id: str):
        self.active_connections.pop(user_id, None)

    async def broadcast_chat(self, sender: str, text: str):
        payload = {
            "type": "chat",
            "sender": sender,
            "text": text,
            "time": datetime.now().strftime("%I:%M %p"),
        }
        await self._send_to_all(payload)

    async def broadcast_system(self, text: str):
        payload = {
            "type": "system",
            "text": text,
        }
        await self._send_to_all(payload)

    async def broadcast_users(self):
        payload = {
            "type": "users",
            "users": list(self.active_connections.keys()),
        }
        await self._send_to_all(payload)

    async def _send_to_all(self, payload: dict):
        # Iterate over a snapshot so disconnects mid-loop don't crash
        for uid, connection in list(self.active_connections.items()):
            try:
                await connection.send_json(payload)
            except Exception:
                self.disconnect(uid)

    async def send_personal_json(self, target_user: str, payload: dict) -> bool:
        websocket = self.active_connections.get(target_user)
        if not websocket:
            return False
        try:
            await websocket.send_json(payload)
            return True
        except Exception:
            self.disconnect(target_user)
            return False             