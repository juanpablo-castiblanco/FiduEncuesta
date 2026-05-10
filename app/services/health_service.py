"""Servicio mínimo de comprobación de vida (placeholder de la capa de aplicación)."""


def get_health_payload() -> dict[str, str]:
    """Respuesta estable para /health; aquí podrían sumarse chequeos de BD en el futuro."""
    return {"status": "ok"}
