# Swagger UI：http://127.0.0.1:8000/docs
# ReDoc：http://127.0.0.1:8000/redoc
# OpenAPI Schema：http://127.0.0.1:8000/openapi.json
import json
from contextlib import asynccontextmanager
from fastapi import FastAPI
from pathlib import Path
from pydantic import BaseModel
from routers import user


class HealthResponse(BaseModel):
    status: str

@asynccontextmanager
async def lifespan(_app: FastAPI):
    config_path = Path(__file__).parent / "_configs.json"
    with config_path.open("r", encoding="utf-8") as f:
        _app.state.configs = json.load(f)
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

app.include_router(
    user.router,
    prefix="/v1"    # 应用层前缀
)

@app.get("/v1/health", response_model=HealthResponse)
async def health():
    return {"status": "ok"}