"""Pruebas HTTP de encuestas con BD en memoria y override de `get_db` (fixture `api_client`)."""

from app.models.answer_option import AnswerOption
from app.repositories.answer_repository import AnswerRepository
from app.schemas.submission import SurveySubmissionCreate


def test_survey_crud_and_results_flow(api_client, session_factory):
    client = api_client
    r = client.post("/api/v1/surveys", json={"title": "Demo", "description": "d"})
    assert r.status_code == 201
    sid = r.json()["id"]
    assert r.json()["title"] == "Demo"

    r_list = client.get("/api/v1/surveys")
    assert r_list.status_code == 200
    assert len(r_list.json()) >= 1

    r_q = client.post(
        f"/api/v1/surveys/{sid}/questions",
        json={"prompt": "¿Todo bien?", "position": 0},
    )
    assert r_q.status_code == 201
    qid = r_q.json()["id"]

    db = session_factory()
    try:
        opt = AnswerRepository(db).add(
            AnswerOption(question_id=qid, label="Sí", position=0),
        )
        db.commit()
        oid = opt.id
    finally:
        db.close()

    body = SurveySubmissionCreate(
        answers=[{"question_id": qid, "answer_option_id": oid}],
    )
    r_sub = client.post(f"/api/v1/surveys/{sid}/responses", json=body.model_dump())
    assert r_sub.status_code == 201
    assert r_sub.json()["survey_id"] == sid

    r_res = client.get(f"/api/v1/surveys/{sid}/results")
    assert r_res.status_code == 200
    data = r_res.json()
    assert data["total_submissions"] == 1
    assert data["questions"][0]["options"][0]["count"] == 1

    r_del = client.delete(f"/api/v1/surveys/{sid}")
    assert r_del.status_code == 204


def test_get_survey_404(api_client):
    r = api_client.get("/api/v1/surveys/9999")
    assert r.status_code == 404
    assert "detail" in r.json()


def test_validation_error_on_empty_title(api_client):
    r = api_client.post("/api/v1/surveys", json={"title": "", "description": None})
    assert r.status_code == 422


def test_survey_detail_and_dashboard(api_client, session_factory):
    """GET /detail y GET /stats/dashboard: DTO compuesto y métricas agregadas."""
    r = api_client.post("/api/v1/surveys", json={"title": "Dash test", "description": None})
    assert r.status_code == 201
    sid = r.json()["id"]
    r_q = api_client.post(
        f"/api/v1/surveys/{sid}/questions",
        json={"prompt": "¿Pregunta?", "position": 0},
    )
    assert r_q.status_code == 201
    qid = r_q.json()["id"]

    db = session_factory()
    try:
        AnswerRepository(db).add(AnswerOption(question_id=qid, label="Opción A", position=0))
        db.commit()
    finally:
        db.close()

    r_detail = api_client.get(f"/api/v1/surveys/{sid}/detail")
    assert r_detail.status_code == 200
    detail = r_detail.json()
    assert detail["survey"]["id"] == sid
    assert len(detail["questions"]) == 1
    assert detail["questions"][0]["question"]["prompt"] == "¿Pregunta?"
    assert len(detail["questions"][0]["options"]) == 1

    r_dash = api_client.get("/api/v1/surveys/stats/dashboard")
    assert r_dash.status_code == 200
    dash = r_dash.json()
    assert dash["total_surveys"] >= 1
    assert dash["total_submissions"] >= 0
    assert any(row["survey_id"] == sid for row in dash["surveys"])
