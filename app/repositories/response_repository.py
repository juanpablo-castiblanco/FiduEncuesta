"""
Adaptador SQLAlchemy para envíos (`SurveyResponse`) y líneas (`QuestionResponse`).

Agrupa ambos en un solo repositorio de infraestructura porque el caso de uso “responder encuesta”
los persiste en conjunto; los métodos siguen separados para mantener claridad (SRP por método).
"""

from __future__ import annotations

from sqlalchemy import select

from app.models.question_response import QuestionResponse
from app.models.survey_response import SurveyResponse
from app.repositories.base import SessionBoundRepository


class ResponseRepository(SessionBoundRepository):
    """Persistencia de respuestas de usuario; sin cálculo de estadísticas (eso es capa de servicio)."""

    # --- SurveyResponse ---

    def add_survey_response(self, response: SurveyResponse) -> SurveyResponse:
        self._session.add(response)
        self._session.flush()
        return response

    def save_survey_response(self, response: SurveyResponse) -> SurveyResponse:
        merged = self._session.merge(response)
        self._session.flush()
        return merged

    def get_survey_response_by_id(self, response_id: int) -> SurveyResponse | None:
        return self._session.get(SurveyResponse, response_id)

    def list_survey_responses_for_survey(self, survey_id: int) -> list[SurveyResponse]:
        stmt = (
            select(SurveyResponse)
            .where(SurveyResponse.survey_id == survey_id)
            .order_by(SurveyResponse.submitted_at.desc(), SurveyResponse.id.desc())
        )
        return list(self._session.scalars(stmt).all())

    def delete_survey_response_by_id(self, response_id: int) -> bool:
        entity = self.get_survey_response_by_id(response_id)
        if entity is None:
            return False
        self._session.delete(entity)
        self._session.flush()
        return True

    # --- QuestionResponse ---

    def add_question_response(self, row: QuestionResponse) -> QuestionResponse:
        self._session.add(row)
        self._session.flush()
        return row

    def save_question_response(self, row: QuestionResponse) -> QuestionResponse:
        merged = self._session.merge(row)
        self._session.flush()
        return merged

    def get_question_response_by_id(self, row_id: int) -> QuestionResponse | None:
        return self._session.get(QuestionResponse, row_id)

    def list_question_responses_for_survey_response(
        self,
        survey_response_id: int,
    ) -> list[QuestionResponse]:
        stmt = (
            select(QuestionResponse)
            .where(QuestionResponse.survey_response_id == survey_response_id)
            .order_by(QuestionResponse.question_id)
        )
        return list(self._session.scalars(stmt).all())

    def delete_question_response_by_id(self, row_id: int) -> bool:
        entity = self.get_question_response_by_id(row_id)
        if entity is None:
            return False
        self._session.delete(entity)
        self._session.flush()
        return True
