from dataclasses import dataclass
from uuid import uuid4
from datetime import datetime, timezone
from pydantic import BaseModel, ConfigDict, Field
from ..state import ACCESS, CONVOS, State
from .manager import Connection
from .protocol import BusinessError, event


@dataclass
class Result:
    data: dict
    # 可选：操作成功后产生的主动推送 (convo_id, payload)。
    push: tuple[str, dict] | None = None


async def ping(conn: Connection, data: dict, store: State) -> Result:
    return Result({"pong": True})


async def convo_list_get(conn: Connection, data: dict, store: State) -> Result:
    return Result({"conversations": [
        {"convo_id": cid, "name": CONVOS[cid]}
        for cid in sorted(ACCESS.get(conn.user_id, set()))
    ]})


class SendMessage(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    convo_id: str = Field(min_length=1, max_length=80)
    client_msg_id: str = Field(min_length=1, max_length=128)
    content: str = Field(min_length=1, max_length=4000)


async def msg_send(conn: Connection, data: dict, store: State) -> Result:
    body = SendMessage.model_validate(data)
    if body.convo_id not in ACCESS.get(conn.user_id, set()):
        raise BusinessError(40301, "Conversation access denied")

    key = (conn.user_id, body.client_msg_id)
    old = store.dedup.get(key)
    if old is not None:
        if (old["convo_id"], old["content"]) != (body.convo_id, body.content):
            raise BusinessError(40901, "client_msg_id already used")
        return Result({"msg_id": old["msg_id"], "seq": old["seq"]})

    # 内存演示：这里没有 await，单事件循环内不会交错修改状态。
    # 正式版用数据库事务和唯一约束替代，提交后才返回成功。
    history = store.messages.setdefault(body.convo_id, [])
    msg = {"msg_id": uuid4().hex, "seq": len(history) + 1,
           "convo_id": body.convo_id, "user_id": conn.user_id,
           "client_msg_id": body.client_msg_id, "content": body.content,
           "created_at": datetime.now(timezone.utc).isoformat()}
    history.append(msg)
    store.dedup[key] = msg
    return Result({"msg_id": msg["msg_id"], "seq": msg["seq"]},
                  (body.convo_id, event("msg.created", msg)))


# 新增或调整事件时，只需修改此映射及其处理函数。
HANDLERS = {
    "ping": ping,
    "convo.list.get": convo_list_get,
    "msg.send": msg_send,
}
