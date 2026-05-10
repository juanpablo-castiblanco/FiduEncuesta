"""
Repositorios: encapsulan acceso a datos (adaptadores de persistencia).

Los servicios deben tiparse contra `protocols.*` (ports) y recibir estas implementaciones por DI.
"""

from app.repositories.answer_repository import AnswerRepository
from app.repositories.base import SessionBoundRepository
from app.repositories.protocols import (
    IAnswerRepository,
    IQuestionRepository,
    IResponseRepository,
    ISurveyRepository,
)
from app.repositories.question_repository import QuestionRepository
from app.repositories.response_repository import ResponseRepository
from app.repositories.survey_repository import SurveyRepository

__all__ = [
    "SessionBoundRepository",
    "ISurveyRepository",
    "IQuestionRepository",
    "IAnswerRepository",
    "IResponseRepository",
    "SurveyRepository",
    "QuestionRepository",
    "AnswerRepository",
    "ResponseRepository",
]
