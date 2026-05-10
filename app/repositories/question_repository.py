"""Adaptador SQLAlchemy para `Question`."""

from __future__ import annotations

from sqlalchemy import select

from app.models.question import Question
from app.repositories.base import SessionBoundRepository


class QuestionRepository(SessionBoundRepository):
    """Encapsula CRUD de preguntas; la validación “pertenece a encuesta” es responsabilidad del servicio."""

    def add(self, question: Question) -> Question:
        self._session.add(question)
        self._session.flush()
        return question

    def save(self, question: Question) -> Question:
        merged = self._session.merge(question)
        self._session.flush()
        return merged

    def get_by_id(self, question_id: int) -> Question | None:
        return self._session.get(Question, question_id)

    def list_for_survey(self, survey_id: int) -> list[Question]:
        stmt = (
            select(Question)
            .where(Question.survey_id == survey_id)
            .order_by(Question.position, Question.id)
        )
        return list(self._session.scalars(stmt).all())

    def delete_by_id(self, question_id: int) -> bool:
        entity = self.get_by_id(question_id)
        if entity is None:
            return False
        self._session.delete(entity)
        self._session.flush()
        return True
