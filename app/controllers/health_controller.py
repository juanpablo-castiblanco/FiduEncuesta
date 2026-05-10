"""Controlador de ejemplo: sin reglas de negocio; solo delegación hacia el servicio."""

from app.services.health_service import get_health_payload


def health_check() -> dict[str, str]:
    """Expone el caso de uso de salud para las rutas."""
    return get_health_payload()
