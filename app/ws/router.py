from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from .dispatcher import dispatch
from .manager import Connection
from .protocol import event

router = APIRouter(prefix="/v1")


@router.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    store = ws.app.state.store
    manager = ws.app.state.connections

    # 桌面原生客户端可以设置 Authorization 请求头。
    auth = ws.headers.get("authorization", "")
    scheme, _, ticket = auth.partition(" ")
    user_id = store.consume_ticket(ticket) if scheme.lower() == "bearer" else None
    if user_id is None:
        await ws.close(code=1008)
        return

    await ws.accept()
    conn = Connection(ws, user_id)
    try:
        await conn.send(event("session.ready", {"user_id": user_id, "connection_id": conn.id}))
        manager.add(conn)
        while True:
            # 后续在此使用 receive_bytes 并完成 AES-GCM 验证及解密。
            frame = await ws.receive()
            if frame["type"] == "websocket.disconnect":
                break
            raw = frame.get("text")
            if raw is None:
                await ws.close(code=1003)
                break
            if len(raw.encode("utf-8")) > 65536:
                await ws.close(code=1009)
                break
            await dispatch(conn, raw, store, manager)
    except (WebSocketDisconnect, OSError, TimeoutError):
        pass
    finally:
        manager.remove(conn)
