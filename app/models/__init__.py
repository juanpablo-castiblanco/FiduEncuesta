"""
Modelos ORM (capa de persistencia).

Importar este paquete registra todas las tablas en Base.metadata (DRY: un solo punto de registro).
"""

from app.models.answer_option import AnswerOption
from app.models.base import Base
from app.models.question import Question
from app.models.question_response import QuestionResponse
from app.models.survey import Survey
from app.models.survey_response import SurveyResponse

__all__ = [
    "Base",
    "Survey",
    "Question",
    "AnswerOption",
    "SurveyResponse",
    "QuestionResponse",
]
