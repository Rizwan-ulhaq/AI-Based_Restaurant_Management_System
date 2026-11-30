"""Application entry point: builds the FastAPI app, mounts the static
files, registers the route modules and seeds an empty database."""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .config import BASE_DIR
from .database import Base, SessionLocal, engine
from .routes import admin, auth, public
from .seed import seed


def create_app() -> FastAPI:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()

    app = FastAPI(title="Restaurant Management System")
    app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")),
              name="static")
    app.include_router(public.router)
    app.include_router(auth.router)
    app.include_router(admin.router)
    return app


app = create_app()
