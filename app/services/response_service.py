"""
Procesamiento del flujo público “responder encuesta”.

SRP: validar integridad del intento de respuesta y persistir `SurveyResponse` + líneas.
DIP: todo acceso a datos vía interfaces de repositorio inyectadas (sin Session/engine aquí).
"""

from __future__ import annotations

from dataclasses import dataclass

from app.exceptions.domain import InvalidSurveySubmissionError
from app.models.question_response import QuestionResponse
from app.models.survey_response import SurveyResponse
from app.repositories.protocols import (
    IAnswerRepository,
    IQuestionRepository,
    IResponseRepository,
    ISurveyRepository,
)
from app.services.validation import (
    ensure_option_belongs_to_question,
    ensure_question_belongs_to_survey,
    require_answer_option,
    require_survey,
)


@dataclass(frozen=True)
class PublicAnswerSelection:
    """Un par pregunta-opción tal como lo envía el cliente público."""

    question_id: int
    answer_option_id: int


class ResponseService:
    """Orquesta la creación de un envío completo y sus respuestas por pregunta."""

    def __init__(
        self,
        surveys: ISurveyRepository,
        questions: IQuestionRepository,
        answers: IAnswerRepository,
        responses: IResponseRepository,
    ) -> None:
        self._surveys = surveys
        self._questions = questions
        self._answers = answers
        self._responses = responses

    def submit_public_response(
        self,
        survey_id: int,
        selections: list[PublicAnswerSelection],
    ) -> SurveyResponse:
        """
        Reglas:
        - existe la encuesta;
        - se responde exactamente el conjunto de preguntas definidas (ni más ni menos);
        - cada opción pertenece a su pregunta y la pregunta a la encuesta.
        """
        require_survey(self._surveys, survey_id)
        defined = self._questions.list_for_survey(survey_id)
        expected_ids = {q.id for q in defined}
        by_question = {sel.question_id: sel for sel in selections}
        if len(by_question) != len(selections):
            raise InvalidSurveySubmissionError("Hay preguntas repetidas en el envío.")
        submitted_ids = set(by_question.keys())
        if submitted_ids != expected_ids:
            missing = expected_ids - submitted_ids
            extra = submitted_ids - expected_ids
            raise InvalidSurveySubmissionError(
                f"El envío no coincide con las preguntas de la encuesta. "
                f"faltan={sorted(missing)} sobran={sorted(extra)}",
            )
        if not defined:
            raise InvalidSurveySubmissionError("La encuesta no tiene preguntas configuradas.")

        ordered_questions = sorted(defined, key=lambda q: (q.position, q.id))
        submission = SurveyResponse(survey_id=survey_id)
        self._responses.add_survey_response(submission)

        for question in ordered_questions:
            sel = by_question[question.id]
            ensure_question_belongs_to_survey(question, survey_id)
            opt = require_answer_option(self._answers, sel.answer_option_id)
            ensure_option_belongs_to_question(opt, question.id)
            row = QuestionResponse(
                survey_response_id=submission.id,
                question_id=question.id,
                answer_option_id=opt.id,
            )
            self._responses.add_question_response(row)

        return submission
