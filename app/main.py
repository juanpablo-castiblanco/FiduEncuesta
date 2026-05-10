"""Punto de entrada ASGI: creación de la aplicación FastAPI."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config.settings import settings
from app.exceptions.handlers import register_exception_handlers
from app.routes import api_router
from app.routes.public_ui import router as public_ui_router


def create_app() -> FastAPI:
    """Factory de la app (útil para tests y para distintos entornos)."""
    application = FastAPI(
        title=settings.app_name,
        debug=settings.debug,
    )
    register_exception_handlers(application)
    # CORS: SPA React (Vite) en puerto 5173 consume la API sin proxy en desarrollo.
    application.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://127.0.0.1:5173",
            "http://localhost:5173",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.include_router(api_router, prefix="/api/v1")
    application.include_router(public_ui_router, prefix="/public")
    return application


app = create_app()
