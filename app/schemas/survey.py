"""Esquemas HTTP para encuestas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class SurveyCreate(BaseModel):
    """Cuerpo para crear una encuesta."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Encuesta de satisfacción — curso Python",
                "description": "Respuestas anónimas; solo estadísticas agregadas.",
            }
        },
    )

    title: str = Field(..., min_length=1, max_length=255, description="Título visible de la encuesta.")
    description: str | None = Field(None, description="Descripción opcional.")


class SurveyUpdate(BaseModel):
    """Cuerpo para actualización parcial (campos omitidos no se modifican)."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Encuesta de satisfacción (edición)",
                "description": "Actualización de texto introductorio.",
            }
        },
    )

    title: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = None


class SurveyRead(BaseModel):
    """Representación de encuesta devuelta por la API."""

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "title": "Encuesta de satisfacción — curso Python",
                "description": "Respuestas anónimas.",
                "created_at": "2026-05-09T12:00:00Z",
                "updated_at": None,
            }
        },
    )

    id: int
    title: str
    description: str | None
    created_at: datetime
    updated_at: datetime | None
