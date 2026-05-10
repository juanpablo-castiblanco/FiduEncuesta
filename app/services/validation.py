"""
Reglas de existencia y pertenencia reutilizables entre servicios.

DRY: un solo lugar para “cargar o fallar”, evitando copiar `get_by_id` + `if None`
en cada método de aplicación.
"""

from __future__ import annotations

from app.exceptions.domain import (
    AnswerOptionNotFoundError,
    InvalidSurveySubmissionError,
    QuestionNotFoundError,
    SurveyNotFoundError,
)
from app.models.answer_option import AnswerOption
from app.models.question import Question
from app.models.survey import Survey
from app.repositories.protocols import IAnswerRepository, IQuestionRepository, ISurveyRepository


def require_survey(surveys: ISurveyRepository, survey_id: int) -> Survey:
    entity = surveys.get_by_id(survey_id)
    if entity is None:
        raise SurveyNotFoundError(survey_id)
    return entity


def require_question(questions: IQuestionRepository, question_id: int) -> Question:
    entity = questions.get_by_id(question_id)
    if entity is None:
        raise QuestionNotFoundError(question_id)
    return entity


def require_answer_option(answers: IAnswerRepository, option_id: int) -> AnswerOption:
    entity = answers.get_by_id(option_id)
    if entity is None:
        raise AnswerOptionNotFoundError(option_id)
    return entity


def ensure_question_belongs_to_survey(question: Question, survey_id: int) -> None:
    """Invariante de consistencia entre agregados (falla rápido antes de persistir)."""
    if question.survey_id != survey_id:
        raise InvalidSurveySubmissionError(
            f"La pregunta {question.id} no pertenece a la encuesta {survey_id}.",
        )


def ensure_option_belongs_to_question(option: AnswerOption, question_id: int) -> None:
    if option.question_id != question_id:
        raise InvalidSurveySubmissionError(
            f"La opción {option.id} no pertenece a la pregunta {question_id}.",
        )
