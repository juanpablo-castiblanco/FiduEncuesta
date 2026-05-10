"""Endpoints REST: validaciones HTTP y errores de dominio (404/400/422)."""

from app.models.answer_option import AnswerOption
from app.repositories.answer_repository import AnswerRepository
from app.schemas.submission import SurveySubmissionCreate


def test_put_survey_404(api_client):
    r = api_client.put(
        "/api/v1/surveys/99999",
        json={"title": "Nope", "description": None},
    )
    assert r.status_code == 404


def test_delete_survey_404(api_client):
    r = api_client.delete("/api/v1/surveys/99999")
    assert r.status_code == 404


def test_post_question_survey_not_found(api_client):
    r = api_client.post(
        "/api/v1/surveys/88888/questions",
        json={"prompt": "?", "position": 0},
    )
    assert r.status_code == 404


def test_get_results_survey_not_found(api_client):
    r = api_client.get("/api/v1/surveys/77777/results")
    assert r.status_code == 404


def test_post_responses_invalid_submission_returns_400(api_client, session_factory):
    """Faltan respuestas para alguna pregunta → InvalidSurveySubmissionError → 400."""
    # crear encuesta + 2 preguntas pero solo enviar 1 respuesta
    r = api_client.post("/api/v1/surveys", json={"title": "T", "description": None})
    sid = r.json()["id"]
    q1 = api_client.post(
        f"/api/v1/surveys/{sid}/questions",
        json={"prompt": "P1", "position": 0},
    ).json()["id"]
    q2 = api_client.post(
        f"/api/v1/surveys/{sid}/questions",
        json={"prompt": "P2", "position": 1},
    ).json()["id"]

    db = session_factory()
    try:
        ar = AnswerRepository(db)
        o1 = ar.add(AnswerOption(question_id=q1, label="a", position=0))
        ar.add(AnswerOption(question_id=q2, label="b", position=0))
        db.commit()
        oid1 = o1.id
    finally:
        db.close()

    body = SurveySubmissionCreate(
        answers=[{"question_id": q1, "answer_option_id": oid1}],
    )
    r_sub = api_client.post(
        f"/api/v1/surveys/{sid}/responses",
        json=body.model_dump(),
    )
    assert r_sub.status_code == 400
    assert "detail" in r_sub.json()


def test_list_surveys_pagination_query(api_client):
    api_client.post("/api/v1/surveys", json={"title": "One", "description": None})
    r = api_client.get("/api/v1/surveys", params={"skip": 0, "limit": 1})
    assert r.status_code == 200
    assert isinstance(r.json(), list)
