# Chat Server Demo

仅供本地开发学习：单进程、内存状态、明文 JSON。开发凭证接口没有身份认证，禁止对公网开放。没有实现正式登录、注册、RSA/AES、数据库、完整同步、在线状态和生产级流控。未开启 CHAT_DEV_MODE 时开发凭证接口返回 404，因没有正式认证，无法建立正常连接。

## Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:CHAT_DEV_MODE = "1"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload --ws-max-size 65536
```

HTTP 文档： http://127.0.0.1:8000/docs
WebSocket： ws://127.0.0.1:8000/v1/ws

POST `/v1/dev/ticket` JSON `{"user_id":"alice"}` 或 `{"user_id":"bob"}`，返回 30 秒有效、一次性的 `ws_ticket`。在 WebSocket 握手中加入 `Authorization: Bearer <ws_ticket>`。浏览器原生 WebSocket API 不支持任意握手头；此例针对可控制请求头的原生客户端或测试工具。

连接成功首先收到 `session.ready`。发送：

```json
{"type":"request","action":"ping","request_id":"1","data":{}}
```

```json
{"type":"request","action":"convo.list.get","request_id":"2","data":{}}
```

```json
{"type":"request","action":"msg.send","request_id":"3","data":{"convo_id":"general","client_msg_id":"m1","content":"hello"}}
```

alice 有 general 和 art 的权限；bob 只有 general 的权限。两端同时连接时，发送 general 消息后，两端都会收到 msg.created。消息及去重记录在重启后消失。ping 使用统一 response，不另设 pong action。客户端须按 request_id 关联响应，不能假定下一帧就是响应。

## Test

```powershell
python -m pytest -q
```

## Module map

- app/main.py: lifespan, 路由注册
- app/http.py: HTTP 路由
- app/state.py: 演示数据、一次性 ticket
- app/ws/router.py: 握手、连接生命周期、接收循环
- app/ws/protocol.py: WebSocket 协议结构
- app/ws/manager.py: 在线连接、单播与广播
- app/ws/dispatcher.py: 校验、分发、响应和错误
- app/ws/handlers.py: 事件处理函数

正式版需要 HTTPS/WSS、身份验证、权限检查、会话生命周期与密钥管理、AES-GCM 二进制编解码、持久化事务、重连同步、有界发送队列等。加密时收发方向分别派生密钥，nonce 不得在同一密钥下重用，并设计重放保护。不要直接将此 demo 部署到公网。当前代码依赖单进程共享内存，不能直接使用多个 workers。并发广播可能乱序，客户端应按 seq 排序；没有断线补偿机制。
