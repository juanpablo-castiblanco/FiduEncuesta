"""Adaptador SQLAlchemy para `Survey` (implementa el port `ISurveyRepository`)."""

from __future__ import annotations

from sqlalchemy import select

from app.models.survey import Survey
from app.repositories.base import SessionBoundRepository


class SurveyRepository(SessionBoundRepository):
    """
    Acceso a datos de encuestas; sin reglas de negocio (SRP del repositorio: solo persistencia).

    OCP: nuevas formas de consulta se añaden aquí sin modificar entidades de dominio/ORM más allá
    de usar sus campos.
    """

    def add(self, survey: Survey) -> Survey:
        self._session.add(survey)
        self._session.flush()
        return survey

    def save(self, survey: Survey) -> Survey:
        # merge tolera instancias desacopladas de la sesión (DRY con un único método de “upsert” ligero).
        merged = self._session.merge(survey)
        self._session.flush()
        return merged

    def get_by_id(self, survey_id: int) -> Survey | None:
        return self._session.get(Survey, survey_id)

    def list_all(self, *, offset: int = 0, limit: int = 100) -> list[Survey]:
        stmt = (
            select(Survey)
            .order_by(Survey.id)
            .offset(offset)
            .limit(limit)
        )
        return list(self._session.scalars(stmt).all())

    def delete_by_id(self, survey_id: int) -> bool:
        entity = self.get_by_id(survey_id)
        if entity is None:
            return False
        self._session.delete(entity)
        self._session.flush()
        return True
