from connections import ConnectionManager
from fastapi import APIRouter, WebSocket, WebSocketDisconnect


router = APIRouter()

@router.websocket("/ws")    # 接受客户端发起的 WebSocket 握手请求，如果不允许客户端连接，可以调用 await ws.close() 拒绝握手
async def websocket_endpoint(ws: WebSocket):
    # await ws.accept()
    manager: ConnectionManager = ws.app.state.connections
    await manager.connect(ws)
    print("WebSocket connected")
    try:
        while True:
            data = await ws.receive_text()
            # 等待客户端发送一条完整的 WebSocket 文本消息
            # 如果客户端没有发送消息，当前协程就会挂起，直到收到消息或者连接断开
            print(f"Received: {data}")
            # await ws.send_text(data)
            # 向当前 WebSocket 连接发送一条文本消息
            await manager.broadcast(data)
    except WebSocketDisconnect: # 当客户端断开连接，服务端的接收操作检测到断开时，会抛出该异常
        print("WebSocket disconnected")
    # 连接结束时清理在线状态、加密会话、连接对象等运行资源，通常将清理操作放在 finally 中
    finally:
        manager.disconnect(ws)
"""
WebSocket 提供的数据收发方法
方法	用途
receive_text()	接收文本消息
receive_bytes()	接收二进制消息
receive_json()	接收并解析 JSON
receive()	接收底层 ASGI 消息
send_text()	发送文本消息
send_bytes()	发送二进制消息
send_json()	序列化并发送 JSON
send()	发送底层 ASGI 消息
close()	关闭连接
"""