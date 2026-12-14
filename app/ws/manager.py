import asyncio
from dataclasses import dataclass, field
from uuid import uuid4
from fastapi import WebSocket, WebSocketDisconnect
from ..state import ACCESS


@dataclass
class Connection:
    websocket: WebSocket
    user_id: str
    id: str = field(default_factory=lambda: uuid4().hex)
    send_lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    async def send(self, payload: dict):
        # 后续只需在此处将 JSON 序列化、加密，并改用 send_bytes。
        async with self.send_lock:
            await asyncio.wait_for(self.websocket.send_json(payload), timeout=5)


class ConnectionManager:
    def __init__(self):
        self.connections: dict[str, Connection] = {}

    def add(self, conn: Connection):
        self.connections[conn.id] = conn

    def remove(self, conn: Connection):
        self.connections.pop(conn.id, None)

    async def broadcast(self, convo_id: str, payload: dict):
        # 快照防止遍历时连接表发生变化；按对话访问权限推送。
        targets = [c for c in self.connections.values()
                   if convo_id in ACCESS.get(c.user_id, set())]
        await asyncio.gather(*(self._safe_send(c, payload) for c in targets))

    async def _safe_send(self, conn: Connection, payload: dict):
        try:
            await conn.send(payload)
        except (WebSocketDisconnect, OSError, RuntimeError, TimeoutError):
            self.remove(conn)
            try:
                async with conn.send_lock:
                    await asyncio.wait_for(conn.websocket.close(code=1011), timeout=2)
            except (WebSocketDisconnect, OSError, RuntimeError, TimeoutError):
                pass
