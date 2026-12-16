import asyncio
from fastapi import WebSocket, WebSocketDisconnect


class ConnectionManager:    # 管理连接对象
    def __init__(self):
        self.connections: dict[WebSocket, asyncio.Lock] = {}

    async def connect(self, ws: WebSocket): # 接受并记录连接
        await ws.accept()
        self.connections[ws] = asyncio.Lock()

    def disconnect(self, ws: WebSocket):    # 从管理器中移除连接记录
        self.connections.pop(ws, None)

    async def send_to(self, ws: WebSocket, data: str):  # 向指定连接发送消息
        lock = self.connections.get(ws)
        if lock is None:
            return
        async with lock:
            if ws not in self.connections:
                return
            await ws.send_text(data)

    async def broadcast(self, data: str):   # 向所有已登记的连接广播消息
        for ws in list(self.connections):
            try:
                await self.send_to(ws, data)
            except (WebSocketDisconnect, OSError):
                self.disconnect(ws)