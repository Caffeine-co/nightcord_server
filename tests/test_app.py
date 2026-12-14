import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect
from app.main import app


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("CHAT_DEV_MODE", "1")
    with TestClient(app) as c:
        yield c


def headers(client, user):
    ticket = client.post("/v1/dev/ticket", json={"user_id": user}).json()["ws_ticket"]
    return {"Authorization": f"Bearer {ticket}"}


def req(ws, action, data=None, rid="1"):
    ws.send_json({"type": "request", "action": action,
                  "request_id": rid, "data": data or {}})
    return ws.receive_json()


def test_health(client):
    assert client.get("/v1/health").json() == {"status": "ok"}


def test_ticket_is_single_use(client):
    h = headers(client, "alice")
    with client.websocket_connect("/v1/ws", headers=h) as ws:
        assert ws.receive_json()["action"] == "session.ready"
        assert req(ws, "ping")["data"] == {"pong": True}
    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/v1/ws", headers=h):
            pass


def test_events(client):
    with client.websocket_connect("/v1/ws", headers=headers(client, "alice")) as a:
        a.receive_json()
        with client.websocket_connect("/v1/ws", headers=headers(client, "bob")) as b:
            b.receive_json()
            assert len(req(a, "convo.list.get")["data"]["conversations"]) == 2
            assert len(req(b, "convo.list.get")["data"]["conversations"]) == 1
            assert req(b, "unknown")["code"] == 40401
            assert req(b, "msg.send", {"convo_id":"art","client_msg_id":"x","content":"hi"})["code"] == 40301
            assert req(b, "msg.send", {})["code"] == 40001
            body = {"convo_id":"general","client_msg_id":"x","content":"hello"}
            ack = req(a, "msg.send", body)
            push_a, push_b = a.receive_json(), b.receive_json()
            assert push_a == push_b
            assert push_a["data"]["msg_id"] == ack["data"]["msg_id"]
            assert req(a, "msg.send", body, "2")["data"] == ack["data"]
            assert req(a, "ping", rid="3")["action"] == "ping"
            assert req(a, "msg.send", dict(body, content="changed"))["code"] == 40901
            a.send_text("not JSON")
            assert a.receive_json()["action"] == "error"


def test_dev_disabled(monkeypatch):
    monkeypatch.delenv("CHAT_DEV_MODE", raising=False)
    with TestClient(app) as c:
        assert c.post("/v1/dev/ticket", json={"user_id": "alice"}).status_code == 404
