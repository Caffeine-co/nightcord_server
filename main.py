# Swagger UI：http://127.0.0.1:8000/docs
# ReDoc：http://127.0.0.1:8000/redoc
# OpenAPI Schema：http://127.0.0.1:8000/openapi.json
import json
from connections import ConnectionManager
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from middleware import request_logger
from pathlib import Path
from pydantic import BaseModel
from routers import user, ws


class HealthResponse(BaseModel):
    status: str

@asynccontextmanager
async def lifespan(_app: FastAPI):
    config_path = Path(__file__).parent / "_configs.json"
    with config_path.open("r", encoding="utf-8") as f:
        _app.state.configs = json.load(f)   # type: ignore
    _app.state.connections = ConnectionManager()    # type: ignore
    print("Startup")
    try:
        yield
    finally:
        print("Shutdown")

app = FastAPI(
    title="Temp Server",
    version="0.1.0",
    lifespan=lifespan,
)

@app.middleware("http")
async def middleware(request: Request, call_next):
    print("Before")
    response = await call_next(request)
    print("After")
    return response

app.middleware("http")(request_logger)
"""
后注册的中间件位于外层，执行顺序如下
app.middleware("http")(middleware_a)
app.middleware("http")(middleware_b)
B → A → Endpoint → A → B
"""

app.include_router(
    user.router,
    prefix="/v1"    # 应用层前缀
)
app.include_router(ws.router, prefix="/v1")

@app.get("/v1/health", response_model=HealthResponse)
async def health():
    print("Health")
    return {"status": "ok"}