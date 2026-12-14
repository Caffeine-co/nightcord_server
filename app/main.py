import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from .http import router as http_router
from .ws.router import router as ws_router
from .ws.manager import ConnectionManager
from .state import State


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.store = State()
    app.state.connections = ConnectionManager()
    app.state.dev_mode = os.getenv("CHAT_DEV_MODE") == "1"
    yield


app = FastAPI(title="Chat Server", version="0.1.0", lifespan=lifespan)
app.include_router(http_router)
app.include_router(ws_router)
