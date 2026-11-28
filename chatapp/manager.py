from datetime import datetime
from fastapi import WebSocket


class ConnectionManager:
    # STEP 1: Manager ki state initialize karo (`__init__`)
    # `active_connections` = sirf IS worker se jude live users ka map.
    # `event_bus` = optional RedisEventBus (agar diya gaya hai toh multi-worker pub/sub chalega).
    def __init__(self, event_bus=None):
        self.active_connections: dict[str, WebSocket] = {}
        self.event_bus = event_bus

    # STEP 2: User Connect Aur Disconnect Lifecycle
    async def connect(self, user_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections[user_id] = websocket

    def disconnect(self, user_id: str) -> None:
        self.active_connections.pop(user_id, None)

    def get_local_users(self) -> list[str]:
        return list(self.active_connections.keys())

    # STEP 3: Local Delivery Helpers (Sirf Is Worker Ke Sockets Par Bhejna)
    async def _send_local_personal(self, user_id: str, payload: dict) -> None:
        ws = self.active_connections.get(user_id)
        if ws:
            await ws.send_json(payload)

    async def _send_local_all(self, payload: dict) -> None:
        for ws in list(self.active_connections.values()):
            await ws.send_json(payload)

    # STEP 4: Outbound Routing — Pehle Redis Publish (Agar Bus Hai), Warna Local Send
    # 4a. 1-to-1 signal/message (jaise WebRTC offer/answer/ICE)
    async def send_personal_json(self, user_id: str, payload: dict) -> None:
        if self.event_bus:
            await self.event_bus.publish({
                "scope": "user",
                "target": user_id,
                "payload": payload,
            })
        else:
            await self._send_local_personal(user_id, payload)

    # 4b. Chat broadcast
    async def broadcast_chat(self, sender_id: str, text: str) -> None:
        payload = {
            "type": "chat",
            "sender": sender_id,
            "text": text,
            "time": datetime.now().strftime("%H:%M"),
        }
        if self.event_bus:
            await self.event_bus.publish({
                "scope": "all",
                "payload": payload,
            })
        else:
            await self._send_local_all(payload)

    # 4c. System message broadcast
    async def broadcast_system(self, text: str) -> None:
        payload = {"type": "system", "text": text}
        if self.event_bus:
            await self.event_bus.publish({
                "scope": "all",
                "payload": payload,
            })
        else:
            await self._send_local_all(payload)

    # 4d. Online users list broadcast
    async def broadcast_users(self, users: list[str] | None = None) -> None:
        payload = {
            "type": "users",
            "users": users if users is not None else self.get_local_users(),
        }
        if self.event_bus:
            await self.event_bus.publish({
                "scope": "all",
                "payload": payload,
            })
        else:
            await self._send_local_all(payload)

    # STEP 5: Inbound Redis Event Handler
    # Jab Redis se koi event aata hai, toh scope dekh kar is worker ke users ko deliver karo.
    async def handle_redis_event(self, event: dict) -> None:
        scope = event.get("scope")
        payload = event.get("payload")
        if not payload:
            return

        if scope == "user":
            target = event.get("target")
            if target:
                await self._send_local_personal(target, payload)
        elif scope == "all":
            await self._send_local_all(payload)