from fastapi import FastAPI

from auth.router import router as auth_router
from database import init_db
from middlewares.cors import apply_cors_middleware
from routers import api_router


def create_app() -> FastAPI:
    app = FastAPI()
    init_db()

    app = apply_cors_middleware(app)
    app.include_router(api_router)
    app.include_router(auth_router)
    return app