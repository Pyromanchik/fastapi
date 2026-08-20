from fastapi import FastAPI

from app.api.v1.router import router as api_router
from app.database import engine
from app.models import Advertisement, User


app = FastAPI(title="Advertisement Service", version="1.0.0")

app.include_router(api_router)


@app.on_event("startup")
def on_startup():
    from sqlalchemy import inspect
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    if "users" not in tables:
        User.__table__.create(bind=engine)
    if "advertisements" not in tables:
        Advertisement.__table__.create(bind=engine)
