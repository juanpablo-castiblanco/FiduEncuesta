"""Pruebas unitarias de servicios con repositorios simulados (mocking)."""

from unittest.mock import MagicMock

import pytest

from app.exceptions.domain import SurveyNotFoundError
from app.services.survey_service import SurveyService


def test_delete_survey_raises_when_repository_reports_no_row():
    """Si el repo no borró filas, el servicio traduce a error de dominio (sin BD)."""
    repo = MagicMock()
    repo.delete_by_id.return_value = False
    svc = SurveyService(repo)

    with pytest.raises(SurveyNotFoundError) as exc_info:
        svc.delete_survey(42)

    assert exc_info.value.survey_id == 42
    repo.delete_by_id.assert_called_once_with(42)


def test_create_survey_delegates_add_on_repository():
    repo = MagicMock()
    from app.models.survey import Survey

    captured: dict[str, object] = {}

    def capture_add(s: Survey) -> Survey:
        captured["title"] = s.title
        s.id = 7
        return s

    repo.add.side_effect = capture_add
    svc = SurveyService(repo)

    out = svc.create(title="X", description="Y")

    assert out.id == 7
    assert captured["title"] == "X"
    repo.add.assert_called_once()
