"""Esquemas Pydantic (DTOs de entrada/salida de la API)."""

from app.schemas.question import QuestionCreate, QuestionRead
from app.schemas.results import OptionResultDTO, QuestionResultDTO, SurveyResultsDTO
from app.schemas.submission import AnswerItem, SurveySubmissionCreate, SurveySubmissionRead
from app.schemas.survey import SurveyCreate, SurveyRead, SurveyUpdate

__all__ = [
    "SurveyCreate",
    "SurveyUpdate",
    "SurveyRead",
    "QuestionCreate",
    "QuestionRead",
    "AnswerItem",
    "SurveySubmissionCreate",
    "SurveySubmissionRead",
    "OptionResultDTO",
    "QuestionResultDTO",
    "SurveyResultsDTO",
]
