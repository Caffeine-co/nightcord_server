# Swagger UI：http://127.0.0.1:8000/docs
# ReDoc：http://127.0.0.1:8000/redoc
# OpenAPI Schema：http://127.0.0.1:8000/openapi.json
from fastapi import FastAPI
from pydantic import BaseModel
from routers import user


class HealthResponse(BaseModel):
    status: str

app = FastAPI(
    title="Temp Server",
    version="0.1.0"
)

app.include_router(
    user.router,
    prefix="/v1"    # 应用层前缀
)

@app.get("/v1/health", response_model=HealthResponse)
async def health():
    return {"status": "ok"}