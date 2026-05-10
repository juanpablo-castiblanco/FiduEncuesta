"""
Vistas HTML públicas (Jinja2) para responder encuestas y ver resultados.

Separación: aquí solo HTTP + plantillas; la lógica sigue en servicios inyectados (misma idea que `/api/v1`).
Las rutas HTML no aparecen en OpenAPI (`include_in_schema=False`) para mantener la doc JSON enfocada en la API REST.
"""

from __future__ import annotations

import json
from pathlib import Path as FsPath

from fastapi import APIRouter, Path, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.deps import DbSessionDep, QuestionServiceDep, ResponseServiceDep, ResultServiceDep, SurveyServiceDep
from app.exceptions.domain import InvalidSurveySubmissionError
from app.services.question_service import QuestionService
from app.services.response_service import PublicAnswerSelection
from app.services.survey_service import SurveyService

_TEMPLATES_DIR = FsPath(__file__).resolve().parent.parent / "templates"
templates = Jinja2Templates(directory=str(_TEMPLATES_DIR))

router = APIRouter(include_in_schema=False)


@router.get(
    "/",
    response_class=HTMLResponse,
    summary="[HTML] Guía de la vista pública y ejemplo JSON",
)
async def public_portal(request: Request):
    """Página estática con enlaces y ejemplo académico de consumo del endpoint de resultados."""
    return templates.TemplateResponse(request, "public_index.html", {"request": request})


def _survey_answer_context(
    request: Request,
    survey_svc: SurveyService,
    question_svc: QuestionService,
    survey_id: int,
    *,
    error: str | None = None,
) -> dict[str, object]:
    survey = survey_svc.get_by_id(survey_id)
    raw_questions = question_svc.list_questions(survey_id)
    raw_questions.sort(key=lambda q: (q.position, q.id))
    questions_out: list[dict[str, object]] = []
    for q in raw_questions:
        questions_out.append(
            {
                "id": q.id,
                "prompt": q.prompt,
                "options": [
                    {"id": o.id, "label": o.label}
                    for o in question_svc.list_answer_options(survey_id, q.id)
                ],
            },
        )
    return {
        "request": request,
        "survey": survey,
        "questions": questions_out,
        "error": error,
    }


@router.get(
    "/surveys/{survey_id}",
    response_class=HTMLResponse,
    name="survey_answer_public",
    summary="[HTML] Formulario público para responder una encuesta",
)
async def survey_answer_public(
    request: Request,
    survey_svc: SurveyServiceDep,
    question_svc: QuestionServiceDep,
    survey_id: int = Path(..., gt=0),
):
    ctx = _survey_answer_context(request, survey_svc, question_svc, survey_id)
    return templates.TemplateResponse(request, "survey_answer.html", ctx)


@router.post(
    "/surveys/{survey_id}/submit",
    name="submit_survey_public_form",
    summary="[HTML] Recibe el formulario y delega en ResponseService",
)
async def submit_survey_public_form(
    request: Request,
    db: DbSessionDep,
    survey_svc: SurveyServiceDep,
    question_svc: QuestionServiceDep,
    response_svc: ResponseServiceDep,
    survey_id: int = Path(..., gt=0),
):
    form = await request.form()
    selections: list[PublicAnswerSelection] = []
    for key, value in form.items():
        if isinstance(key, str) and key.startswith("q_"):
            qid = int(key.split("_", 1)[1])
            selections.append(
                PublicAnswerSelection(question_id=qid, answer_option_id=int(str(value))),
            )

    try:
        response_svc.submit_public_response(survey_id, selections)
        db.commit()
    except InvalidSurveySubmissionError as exc:
        db.rollback()
        ctx = _survey_answer_context(
            request,
            survey_svc,
            question_svc,
            survey_id,
            error=str(exc),
        )
        return templates.TemplateResponse(
            request,
            "survey_answer.html",
            ctx,
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    url = request.url_for("survey_results_public", survey_id=survey_id)
    return RedirectResponse(url=url, status_code=status.HTTP_303_SEE_OTHER)


@router.get(
    "/surveys/{survey_id}/results",
    response_class=HTMLResponse,
    name="survey_results_public",
    summary="[HTML] Resultados con gráficos Chart.js",
)
async def survey_results_public(
    request: Request,
    result_svc: ResultServiceDep,
    survey_id: int = Path(..., gt=0),
):
    dto = result_svc.get_survey_results(survey_id)
    sections: list[dict[str, object]] = []
    for q in dto.questions:
        labels = [o.label for o in q.options]
        counts = [o.count for o in q.options]
        percentages = [o.percentage for o in q.options]
        sections.append(
            {
                "question_id": q.question_id,
                "prompt": q.prompt,
                "options": [
                    {"label": o.label, "count": o.count, "percentage": o.percentage}
                    for o in q.options
                ],
                "labels_json": json.dumps(labels),
                "counts_json": json.dumps(counts),
                "percentages_json": json.dumps(percentages),
            },
        )
    return templates.TemplateResponse(
        request,
        "survey_results.html",
        {
            "request": request,
            "results": dto,
            "sections": sections,
        },
    )
