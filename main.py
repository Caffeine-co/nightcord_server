# Swagger UI：http://127.0.0.1:8000/docs
# ReDoc：http://127.0.0.1:8000/redoc
# OpenAPI Schema：http://127.0.0.1:8000/openapi.json
from fastapi import FastAPI

app = FastAPI(
    title="Temp Server",
    version="0.1.0"
)

@app.get("/v1/health")
async def health():
    return {"status": "ok"}