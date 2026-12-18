"""Точка входа API-сервера: uvicorn formcheck_api.main:app"""

from fastapi import FastAPI

from formcheck_api.api.errors import register_error_handlers
from formcheck_api.api.routers import analyses


def create_app() -> FastAPI:
    app = FastAPI(title="FormCheck API")
    app.include_router(analyses.router)
    register_error_handlers(app)
    return app


app = create_app()
