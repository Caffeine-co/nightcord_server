import logging
from pydantic import ValidationError
from ..state import State
from .handlers import HANDLERS
from .manager import Connection, ConnectionManager
from .protocol import BusinessError, EventRequest, event, response

logger = logging.getLogger(__name__)


async def dispatch(conn: Connection, raw: str, store: State, manager: ConnectionManager):
    try:
        req = EventRequest.model_validate_json(raw)
    except ValidationError:
        await conn.send(event("error", {"code": 40000, "message": "Invalid request"}))
        return

    handler = HANDLERS.get(req.action)
    if handler is None:
        await conn.send(response(req, code=40401, message="Unknown action"))
        return

    try:
        result = await handler(conn, req.data, store)
    except ValidationError:
        await conn.send(response(req, code=40001, message="Invalid data"))
        return
    except BusinessError as exc:
        await conn.send(response(req, code=exc.code, message=exc.message))
        return
    except Exception:
        logger.exception("Handler failed: %s", req.action)
        await conn.send(response(req, code=50000, message="Internal error"))
        return

    try:
        await conn.send(response(req, data=result.data))
    finally:
        # 即使发送者断线，也尝试推送已写入的消息。
        if result.push is not None:
            await manager.broadcast(*result.push)
