"""Adaptador SQLAlchemy para `AnswerOption` (Answer repository)."""

from __future__ import annotations

from sqlalchemy import select

from app.models.answer_option import AnswerOption
from app.repositories.base import SessionBoundRepository


class AnswerRepository(SessionBoundRepository):
    """
    CRUD de opciones por pregunta.

    SRP: no verifica coherencia semántica (p. ej. que la opción corresponda a la encuesta);
    eso se centraliza en servicios para no duplicar reglas en rutas y repositorio (DRY).
    """

    def add(self, option: AnswerOption) -> AnswerOption:
        self._session.add(option)
        self._session.flush()
        return option

    def save(self, option: AnswerOption) -> AnswerOption:
        merged = self._session.merge(option)
        self._session.flush()
        return merged

    def get_by_id(self, option_id: int) -> AnswerOption | None:
        return self._session.get(AnswerOption, option_id)

    def list_for_question(self, question_id: int) -> list[AnswerOption]:
        stmt = (
            select(AnswerOption)
            .where(AnswerOption.question_id == question_id)
            .order_by(AnswerOption.position, AnswerOption.id)
        )
        return list(self._session.scalars(stmt).all())

    def delete_by_id(self, option_id: int) -> bool:
        entity = self.get_by_id(option_id)
        if entity is None:
            return False
        self._session.delete(entity)
        self._session.flush()
        return True
