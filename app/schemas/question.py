"""Esquemas HTTP para preguntas."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class QuestionCreate(BaseModel):
    """Cuerpo para publicar una nueva pregunta en una encuesta."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "prompt": "¿Recomendarías este curso?",
                "position": 0,
            }
        },
    )

    prompt: str = Field(..., min_length=1, description="Texto de la pregunta.")
    position: int = Field(0, ge=0, description="Orden de visualización dentro de la encuesta.")
    # El modelo ORM solo soporta selección única por pregunta; el campo documenta el tipo para la UI.
    question_type: Literal["single_choice"] = Field(
        default="single_choice",
        description="Tipo de pregunta (actualmente solo selección única).",
    )


class QuestionUpdate(BaseModel):
    """Actualización parcial de pregunta."""

    prompt: str | None = Field(None, min_length=1)
    position: int | None = Field(None, ge=0)


class QuestionRead(BaseModel):
    """Pregunta tal como la devuelve la API."""

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 10,
                "survey_id": 1,
                "prompt": "¿Recomendarías este curso?",
                "position": 0,
                "question_type": "single_choice",
            }
        },
    )

    id: int
    survey_id: int
    prompt: str
    position: int
    question_type: Literal["single_choice"] = "single_choice"
