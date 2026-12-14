from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict
from .state import ACCESS

router = APIRouter(prefix="/v1")


class DevTicketRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    user_id: str


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.post("/dev/ticket")
async def issue_dev_ticket(body: DevTicketRequest, request: Request):
    # 此接口没有密码验证，只能在明确启用的本地开发环境使用。
    if not request.app.state.dev_mode:
        raise HTTPException(404)
    if body.user_id not in ACCESS:
        raise HTTPException(404, "Unknown demo user")
    ticket = request.app.state.store.issue_ticket(body.user_id)
    return {"ws_ticket": ticket, "expires_in": 30}
