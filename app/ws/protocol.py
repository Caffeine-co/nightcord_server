from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field


class EventRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    type: Literal["request"]
    action: str = Field(min_length=1, max_length=80)
    request_id: str = Field(min_length=1, max_length=128)
    data: dict[str, Any] = Field(default_factory=dict)


def response(req: EventRequest, data=None, code=0, message="ok") -> dict:
    return {"type": "response", "action": req.action,
            "request_id": req.request_id, "code": code,
            "message": message, "data": data}


def event(action: str, data: dict) -> dict:
    return {"type": "event", "action": action, "data": data}


class BusinessError(Exception):
    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
