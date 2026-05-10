"""Routers FastAPI agregados en un único APIRouter."""

from fastapi import APIRouter

from app.routes import health, surveys

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(surveys.router)

__all__ = ["api_router"]
