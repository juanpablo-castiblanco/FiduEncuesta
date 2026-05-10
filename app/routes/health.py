"""Rutas HTTP de salud (sin lógica de negocio en el router)."""

from fastapi import APIRouter

from app.controllers import health_controller

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    """Endpoint de comprobación de que la API está arriba."""
    return health_controller.health_check()
