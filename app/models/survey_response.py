"""Modelo SurveyResponse: un envío completo de encuesta por parte de un respondiente."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.models.survey import Survey

if TYPE_CHECKING:
    from app.models.question_response import QuestionResponse


class SurveyResponse(Base):
    """Representa una participación (instancia de respuesta) sobre una encuesta dada."""

    __tablename__ = "survey_responses"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    survey_id: Mapped[int] = mapped_column(
        ForeignKey("surveys.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    survey: Mapped[Survey] = relationship(back_populates="survey_responses")
    question_responses: Mapped[list[QuestionResponse]] = relationship(
        "QuestionResponse",
        back_populates="survey_response",
        cascade="all, delete-orphan",
    )
