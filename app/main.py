from fastapi import FastAPI

from app.api.v1.router import router as api_router
from app.dependencies import init_db

app = FastAPI(title="Advertisement Service", version="1.0.0")

app.include_router(api_router, prefix="/api/v1")

init_db()
