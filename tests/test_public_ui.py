"""Humo de rutas HTML públicas."""

from app.database import get_db
from app.main import create_app


def test_public_index_returns_html(api_client):
    r = api_client.get("/public/")
    assert r.status_code == 200
    assert "/api/v1/surveys" in r.text
    assert "fetch" in r.text


def test_public_survey_page_404(api_client):
    r = api_client.get("/public/surveys/99999")
    assert r.status_code == 404
