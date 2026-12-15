# Swagger UI：http://127.0.0.1:8000/docs
# ReDoc：http://127.0.0.1:8000/redoc
# OpenAPI Schema：http://127.0.0.1:8000/openapi.json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    user_id: str = Field(min_length=1)
    password: str = Field(min_length=1)

app = FastAPI(
    title="Temp Server",
    version="0.1.0"
)

@app.get("/v1/health")
async def health():
    return {"status": "ok"}

@app.get("/test/{user_id}")
async def test(user_id: int, detail: bool = False):
    """
    :param user_id: 路径参数
    :param detail: 查询参数
    :return:
    """
    return {
        "user_id": user_id,
        "detail": detail
    }

@app.post("/v1/user/login")
async def login(body: LoginRequest):
    user_id = body.user_id
    password = body.password

    # TODO: 实现用户登录逻辑

    raise HTTPException(
        status_code=501,
        detail="Not implemented"
    )