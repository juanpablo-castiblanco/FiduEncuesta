"""Esquemas HTTP para opciones de respuesta."""

from pydantic import BaseModel, ConfigDict, Field


class AnswerOptionCreate(BaseModel):
    """Alta de opción para una pregunta de selección única."""

    label: str = Field(..., min_length=1)
    position: int = Field(0, ge=0)


class AnswerOptionUpdate(BaseModel):
    """Actualización parcial de opción."""

    label: str | None = Field(None, min_length=1)
    position: int | None = Field(None, ge=0)


class AnswerOptionRead(BaseModel):
    """Opción persistida."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    question_id: int
    label: str
    position: int
