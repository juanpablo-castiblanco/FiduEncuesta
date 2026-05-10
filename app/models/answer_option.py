"""Modelo AnswerOption: opción elegible para una pregunta de selección."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.models.question import Question

if TYPE_CHECKING:
    from app.models.question_response import QuestionResponse


class AnswerOption(Base):
    """Una opción asociada a una pregunta; visibilidad y validación en capa de servicio."""

    __tablename__ = "answer_options"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    question_id: Mapped[int] = mapped_column(
        ForeignKey("questions.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    label: Mapped[str] = mapped_column(Text, nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    question: Mapped[Question] = relationship(back_populates="answer_options")
    question_responses: Mapped[list[QuestionResponse]] = relationship(
        "QuestionResponse",
        back_populates="answer_option",
    )
