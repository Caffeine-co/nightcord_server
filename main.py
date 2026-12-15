# Swagger UI：http://127.0.0.1:8000/docs
# ReDoc：http://127.0.0.1:8000/redoc
# OpenAPI Schema：http://127.0.0.1:8000/openapi.json
from fastapi import FastAPI
from pydantic import BaseModel, Field
from routers import user


class LoginRequest(BaseModel):
    user_id: str = Field(min_length=1)
    password: str = Field(min_length=1)

app = FastAPI(
    title="Temp Server",
    version="0.1.0"
)

app.include_router(
    user.router,
    prefix="/v1"    # 应用层前缀
)

@app.get("/v1/health")
async def health():
    return {"status": "ok"}