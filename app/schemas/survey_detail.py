"""DTO agregado para UI: encuesta + preguntas + opciones (sin lógica nueva en servicios)."""

from pydantic import BaseModel

from app.schemas.answer_option import AnswerOptionRead
from app.schemas.question import QuestionRead
from app.schemas.survey import SurveyRead


class QuestionWithOptionsRead(BaseModel):
    """Una pregunta con sus opciones (respuesta de selección única)."""

    question: QuestionRead
    options: list[AnswerOptionRead]


class SurveyDetailRead(BaseModel):
    """Vista compuesta consumida por el frontend público/admin para montar formularios."""

    survey: SurveyRead
    questions: list[QuestionWithOptionsRead]
