from dependencies import ConfigsDep, UnverifyTimeoutDep
from fastapi import APIRouter, HTTPException, status, Request
from pydantic import BaseModel, Field


router = APIRouter(
    prefix="/user", # 为集合内所有路由添加路径模块前缀
    tags=["User"]   # 将接口归类到 Swagger 文档中的 User 分组
)

class LoginRequest(BaseModel):
    user_id: str = Field(min_length=1)
    password: str = Field(min_length=1)

def get_configs(request: Request):
    return request.app.state.configs

@router.post("/login")  # 接口路径
async def login(
    body: LoginRequest,
    # request: Request
    configs: ConfigsDep,
    timeout: UnverifyTimeoutDep
):
    # configs = request.app.state.configs
    print(configs["unverify_timeout"])
    print(timeout)

    user_id = body.user_id
    password = body.password

    # todo: 实现用户登录逻辑

    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,    # 501,
        detail="Not implemented"
    )