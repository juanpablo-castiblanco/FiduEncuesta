"""Modelo Question: pertenece a una encuesta y agrupa opciones de respuesta."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.models.survey import Survey

if TYPE_CHECKING:
    from app.models.answer_option import AnswerOption
    from app.models.question_response import QuestionResponse


class Question(Base):
    """Pregunta de una encuesta; el orden dentro de la encuesta usa `position`."""

    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    survey_id: Mapped[int] = mapped_column(
        ForeignKey("surveys.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    survey: Mapped[Survey] = relationship(back_populates="questions")
    answer_options: Mapped[list[AnswerOption]] = relationship(
        "AnswerOption",
        back_populates="question",
        cascade="all, delete-orphan",
        order_by="AnswerOption.position",
    )
    question_responses: Mapped[list[QuestionResponse]] = relationship(
        "QuestionResponse",
        back_populates="question",
        cascade="all, delete-orphan",
    )
