"""
Casos de uso sobre encuestas.

SRP: solo coordina reglas del ciclo de vida de `Survey`; la persistencia está encapsulada en el repo.
DIP: depende de `ISurveyRepository`, no del adaptador SQLAlchemy concreto.
"""

from __future__ import annotations

from app.exceptions.domain import SurveyNotFoundError
from app.models.survey import Survey
from app.repositories.protocols import ISurveyRepository
from app.services.validation import require_survey


class SurveyService:
    """Orquestación de alta/listado/edición/borrado de encuestas."""

    def __init__(self, surveys: ISurveyRepository) -> None:
        self._surveys = surveys

    def create(self, *, title: str, description: str | None = None) -> Survey:
        survey = Survey(title=title, description=description)
        return self._surveys.add(survey)

    def get_by_id(self, survey_id: int) -> Survey:
        """Lectura que falla si no existe (validación explícita para capas superiores)."""
        return require_survey(self._surveys, survey_id)

    def list_surveys(self, *, offset: int = 0, limit: int = 100) -> list[Survey]:
        return self._surveys.list_all(offset=offset, limit=limit)

    def update_survey(
        self,
        survey_id: int,
        *,
        title: str | None = None,
        description: str | None = None,
    ) -> Survey:
        survey = require_survey(self._surveys, survey_id)
        if title is not None:
            survey.title = title
        if description is not None:
            survey.description = description
        return self._surveys.save(survey)

    def delete_survey(self, survey_id: int) -> None:
        """Borra por id; 404 de dominio si no hay filas."""
        if not self._surveys.delete_by_id(survey_id):
            raise SurveyNotFoundError(survey_id)
