"""Modelo QuestionResponse: respuesta a una pregunta dentro de un envío (SurveyResponse)."""

from __future__ import annotations

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.models.answer_option import AnswerOption
from app.models.question import Question
from app.models.survey_response import SurveyResponse


class QuestionResponse(Base):
    """Vincula envío + pregunta + opción elegida; la unicidad evita duplicar respuestas (DRY en integridad)."""

    __tablename__ = "question_responses"
    __table_args__ = (
        UniqueConstraint(
            "survey_response_id",
            "question_id",
            name="uq_question_response_per_question",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    survey_response_id: Mapped[int] = mapped_column(
        ForeignKey("survey_responses.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    question_id: Mapped[int] = mapped_column(
        ForeignKey("questions.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    answer_option_id: Mapped[int] = mapped_column(
        ForeignKey("answer_options.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )

    survey_response: Mapped[SurveyResponse] = relationship(back_populates="question_responses")
    question: Mapped[Question] = relationship(back_populates="question_responses")
    answer_option: Mapped[AnswerOption] = relationship(back_populates="question_responses")
