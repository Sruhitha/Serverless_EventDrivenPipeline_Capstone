from fastapi import FastAPI

from auth.router import router as auth_router
from database import engine, init_db
from middlewares.cors import apply_cors_middleware
from routers import api_router


def create_app() -> FastAPI:
    app = FastAPI()
    init_db()

    app = apply_cors_middleware(app)
    app.include_router(api_router)
    app.include_router(auth_router)

    @app.get("/internal/diagnostics/pool")
    async def pool_diagnostics():
        pool = engine.pool
        return {
            "pool_size": pool.size(),
            "checked_in": pool.checkedin(),
            "checked_out": pool.checkedout(),
            "overflow": pool.overflow(),
            "pool_status": pool.status(),
        }

    return app