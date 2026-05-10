"""Modelo Survey: metadatos de encuesta y relaciones ORM (SRP: solo persistencia de encuesta)."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.question import Question
    from app.models.survey_response import SurveyResponse


class Survey(Base):
    """Encuesta; las reglas de negocio (publicación, validez) se implementarán en servicios."""

    __tablename__ = "surveys"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        onupdate=func.now(),
        nullable=True,
    )

    # Relaciones con nombres de clase en string: evita importaciones circulares entre módulos ORM.
    questions: Mapped[list[Question]] = relationship(
        "Question",
        back_populates="survey",
        cascade="all, delete-orphan",
        order_by="Question.position",
    )
    survey_responses: Mapped[list[SurveyResponse]] = relationship(
        "SurveyResponse",
        back_populates="survey",
        cascade="all, delete-orphan",
    )
