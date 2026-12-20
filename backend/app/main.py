from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.common.responses import success_response
from app.core.config import settings
from app.core.database import get_db
from app.core.exceptions import ServiceUnavailableError, register_exception_handlers
from app.core.logging import setup_logging

@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    yield


app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)
register_exception_handlers(app)

from app.routes import auth as auth_routes
app.include_router(auth_routes.router)

from app.routes import catalog as catalog_routes
app.include_router(auth_routes.router)
app.include_router(catalog_routes.router)

from app.routes import assets as asset_routes
app.include_router(catalog_routes.router)
app.include_router(asset_routes.router)

@app.post("/api/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise ServiceUnavailableError("Database unavailable")
    return success_response({"status": "ok", "database": "connected"})