"""
Casos de uso sobre preguntas y opciones asociadas a una encuesta.

SRP: decisiones sobre pertenencia pregunta↔encuesta y opción↔pregunta;
no ejecuta SQL ni conoce detalles del motor (delegado a repos).
DIP: composición exclusiva de puertos `ISurveyRepository`, `IQuestionRepository`, `IAnswerRepository`.
"""

from __future__ import annotations

from app.exceptions.domain import AnswerOptionNotFoundError, QuestionNotFoundError
from app.models.answer_option import AnswerOption
from app.models.question import Question
from app.repositories.protocols import IAnswerRepository, IQuestionRepository, ISurveyRepository
from app.services.validation import (
    ensure_option_belongs_to_question,
    ensure_question_belongs_to_survey,
    require_answer_option,
    require_question,
    require_survey,
)


class QuestionService:
    """Gestión de preguntas y opciones dentro del contexto de una encuesta existente."""

    def __init__(
        self,
        surveys: ISurveyRepository,
        questions: IQuestionRepository,
        answers: IAnswerRepository,
    ) -> None:
        self._surveys = surveys
        self._questions = questions
        self._answers = answers

    # --- Preguntas ---

    def add_question(
        self,
        survey_id: int,
        *,
        prompt: str,
        position: int = 0,
    ) -> Question:
        require_survey(self._surveys, survey_id)
        question = Question(survey_id=survey_id, prompt=prompt, position=position)
        return self._questions.add(question)

    def get_question(self, question_id: int) -> Question:
        return require_question(self._questions, question_id)

    def list_questions(self, survey_id: int) -> list[Question]:
        require_survey(self._surveys, survey_id)
        return self._questions.list_for_survey(survey_id)

    def update_question(
        self,
        survey_id: int,
        question_id: int,
        *,
        prompt: str | None = None,
        position: int | None = None,
    ) -> Question:
        require_survey(self._surveys, survey_id)
        question = require_question(self._questions, question_id)
        ensure_question_belongs_to_survey(question, survey_id)
        if prompt is not None:
            question.prompt = prompt
        if position is not None:
            question.position = position
        return self._questions.save(question)

    def delete_question(self, survey_id: int, question_id: int) -> None:
        require_survey(self._surveys, survey_id)
        question = require_question(self._questions, question_id)
        ensure_question_belongs_to_survey(question, survey_id)
        if not self._questions.delete_by_id(question_id):
            raise QuestionNotFoundError(question_id)

    # --- Opciones de respuesta ---

    def add_answer_option(
        self,
        survey_id: int,
        question_id: int,
        *,
        label: str,
        position: int = 0,
    ) -> AnswerOption:
        require_survey(self._surveys, survey_id)
        question = require_question(self._questions, question_id)
        ensure_question_belongs_to_survey(question, survey_id)
        option = AnswerOption(question_id=question_id, label=label, position=position)
        return self._answers.add(option)

    def list_answer_options(self, survey_id: int, question_id: int) -> list[AnswerOption]:
        require_survey(self._surveys, survey_id)
        question = require_question(self._questions, question_id)
        ensure_question_belongs_to_survey(question, survey_id)
        return self._answers.list_for_question(question_id)

    def update_answer_option(
        self,
        survey_id: int,
        question_id: int,
        option_id: int,
        *,
        label: str | None = None,
        position: int | None = None,
    ) -> AnswerOption:
        require_survey(self._surveys, survey_id)
        question = require_question(self._questions, question_id)
        ensure_question_belongs_to_survey(question, survey_id)
        option = require_answer_option(self._answers, option_id)
        ensure_option_belongs_to_question(option, question_id)
        if label is not None:
            option.label = label
        if position is not None:
            option.position = position
        return self._answers.save(option)

    def delete_answer_option(self, survey_id: int, question_id: int, option_id: int) -> None:
        require_survey(self._surveys, survey_id)
        question = require_question(self._questions, question_id)
        ensure_question_belongs_to_survey(question, survey_id)
        option = require_answer_option(self._answers, option_id)
        ensure_option_belongs_to_question(option, question_id)
        if not self._answers.delete_by_id(option_id):
            raise AnswerOptionNotFoundError(option_id)
