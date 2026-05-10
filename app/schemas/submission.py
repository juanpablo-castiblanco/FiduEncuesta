"""Esquema del envío público de respuestas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AnswerItem(BaseModel):
    """Una elección: pregunta y opción elegida."""

    model_config = ConfigDict(
        json_schema_extra={"example": {"question_id": 10, "answer_option_id": 100}},
    )

    question_id: int = Field(..., gt=0)
    answer_option_id: int = Field(..., gt=0)


class SurveySubmissionCreate(BaseModel):
    """
    Lista de respuestas para todas las preguntas de la encuesta.

    La regla de negocio (conjunto exacto de preguntas) la valida `ResponseService`.
    """

    answers: list[AnswerItem] = Field(
        default_factory=list,
        description="Un elemento por cada pregunta de la encuesta.",
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "answers": [
                    {"question_id": 10, "answer_option_id": 100},
                    {"question_id": 11, "answer_option_id": 105},
                ]
            }
        },
    )


class SurveySubmissionRead(BaseModel):
    """Confirmación del envío registrado."""

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 500,
                "survey_id": 1,
                "submitted_at": "2026-05-09T14:30:00Z",
            }
        },
    )

    id: int
    survey_id: int
    submitted_at: datetime
