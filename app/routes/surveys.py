"""
Endpoints REST de encuestas.

La capa HTTP solo valida entrada/salida y delega en servicios (sin reglas de negocio aquí).
Los errores de dominio se traducen a HTTP vía `register_exception_handlers`.
"""

from __future__ import annotations

from fastapi import APIRouter, Path, Query, status

from app.deps import (
    DbSessionDep,
    QuestionServiceDep,
    ResponseServiceDep,
    ResultServiceDep,
    SurveyServiceDep,
)
from app.models.answer_option import AnswerOption
from app.models.question import Question
from app.models.survey import Survey
from app.models.survey_response import SurveyResponse
from app.schemas.answer_option import AnswerOptionCreate, AnswerOptionRead, AnswerOptionUpdate
from app.schemas.dashboard import DashboardRead, SurveyBriefMetrics
from app.schemas.question import QuestionCreate, QuestionRead, QuestionUpdate
from app.schemas.results import SurveyResultsDTO
from app.schemas.submission import SurveySubmissionCreate, SurveySubmissionRead
from app.schemas.survey import SurveyCreate, SurveyRead, SurveyUpdate
from app.schemas.survey_detail import QuestionWithOptionsRead, SurveyDetailRead
from app.services.question_service import QuestionService
from app.services.response_service import PublicAnswerSelection
from app.services.survey_service import SurveyService

router = APIRouter(prefix="/surveys", tags=["surveys"])


def _build_survey_detail(survey_svc: SurveyService, question_svc: QuestionService, survey_id: int) -> SurveyDetailRead:
    """Ensambla DTO compuesto usando solo casos de uso existentes (sin duplicar reglas)."""
    survey = survey_svc.get_by_id(survey_id)
    raw_qs = question_svc.list_questions(survey_id)
    raw_qs.sort(key=lambda q: (q.position, q.id))
    blocks: list[QuestionWithOptionsRead] = []
    for q in raw_qs:
        opts = question_svc.list_answer_options(survey_id, q.id)
        opts.sort(key=lambda o: (o.position, o.id))
        blocks.append(
            QuestionWithOptionsRead(
                question=QuestionRead.model_validate(q),
                options=[AnswerOptionRead.model_validate(o) for o in opts],
            ),
        )
    return SurveyDetailRead(survey=SurveyRead.model_validate(survey), questions=blocks)


@router.post(
    "",
    response_model=SurveyRead,
    status_code=status.HTTP_201_CREATED,
    summary="Crear encuesta",
)
def create_survey(
    payload: SurveyCreate,
    db: DbSessionDep,
    svc: SurveyServiceDep,
) -> Survey:
    survey = svc.create(title=payload.title, description=payload.description)
    db.commit()
    db.refresh(survey)
    return survey


@router.get(
    "",
    response_model=list[SurveyRead],
    summary="Listar encuestas",
)
def list_surveys(
    svc: SurveyServiceDep,
    skip: int = Query(0, ge=0, description="Desplazamiento para paginación."),
    limit: int = Query(100, ge=1, le=500, description="Número máximo de ítems."),
) -> list[Survey]:
    return svc.list_surveys(offset=skip, limit=limit)


@router.get(
    "/stats/dashboard",
    response_model=DashboardRead,
    summary="Métricas globales para panel admin (encuestas + envíos)",
)
def get_dashboard_metrics(
    survey_svc: SurveyServiceDep,
    result_svc: ResultServiceDep,
) -> DashboardRead:
    """Agrega resultados ya existentes por encuesta; sin duplicar lógica estadística."""
    surveys = survey_svc.list_surveys(offset=0, limit=500)
    briefs: list[SurveyBriefMetrics] = []
    total_sub = 0
    for s in surveys:
        res = result_svc.get_survey_results(s.id)
        total_sub += res.total_submissions
        briefs.append(
            SurveyBriefMetrics(survey_id=s.id, title=s.title, submissions=res.total_submissions),
        )
    return DashboardRead(total_surveys=len(surveys), total_submissions=total_sub, surveys=briefs)


@router.get(
    "/{survey_id}/detail",
    response_model=SurveyDetailRead,
    summary="Encuesta con preguntas y opciones (para UI)",
)
def get_survey_detail(
    survey_svc: SurveyServiceDep,
    question_svc: QuestionServiceDep,
    survey_id: int = Path(..., gt=0),
) -> SurveyDetailRead:
    return _build_survey_detail(survey_svc, question_svc, survey_id)


@router.get(
    "/{survey_id}",
    response_model=SurveyRead,
    summary="Obtener encuesta por id",
)
def get_survey(
    svc: SurveyServiceDep,
    survey_id: int = Path(..., gt=0),
) -> Survey:
    return svc.get_by_id(survey_id)


@router.put(
    "/{survey_id}",
    response_model=SurveyRead,
    summary="Actualizar encuesta",
)
def update_survey(
    payload: SurveyUpdate,
    db: DbSessionDep,
    svc: SurveyServiceDep,
    survey_id: int = Path(..., gt=0),
) -> Survey:
    survey = svc.update_survey(
        survey_id,
        title=payload.title,
        description=payload.description,
    )
    db.commit()
    db.refresh(survey)
    return survey


@router.delete(
    "/{survey_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar encuesta",
)
def delete_survey_endpoint(
    db: DbSessionDep,
    svc: SurveyServiceDep,
    survey_id: int = Path(..., gt=0),
) -> None:
    svc.delete_survey(survey_id)
    db.commit()


@router.get(
    "/{survey_id}/questions",
    response_model=list[QuestionRead],
    summary="Listar preguntas de la encuesta",
)
def list_questions_endpoint(
    svc: QuestionServiceDep,
    survey_id: int = Path(..., gt=0),
) -> list[Question]:
    return svc.list_questions(survey_id)


@router.post(
    "/{survey_id}/questions",
    response_model=QuestionRead,
    status_code=status.HTTP_201_CREATED,
    summary="Añadir pregunta a una encuesta",
)
def create_question(
    payload: QuestionCreate,
    db: DbSessionDep,
    svc: QuestionServiceDep,
    survey_id: int = Path(..., gt=0),
) -> Question:
    question = svc.add_question(survey_id, prompt=payload.prompt, position=payload.position)
    db.commit()
    db.refresh(question)
    return question


@router.put(
    "/{survey_id}/questions/{question_id}",
    response_model=QuestionRead,
    summary="Actualizar pregunta",
)
def update_question_endpoint(
    payload: QuestionUpdate,
    db: DbSessionDep,
    svc: QuestionServiceDep,
    survey_id: int = Path(..., gt=0),
    question_id: int = Path(..., gt=0),
) -> Question:
    q = svc.update_question(
        survey_id,
        question_id,
        prompt=payload.prompt,
        position=payload.position,
    )
    db.commit()
    db.refresh(q)
    return q


@router.delete(
    "/{survey_id}/questions/{question_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar pregunta",
)
def delete_question_endpoint(
    db: DbSessionDep,
    svc: QuestionServiceDep,
    survey_id: int = Path(..., gt=0),
    question_id: int = Path(..., gt=0),
) -> None:
    svc.delete_question(survey_id, question_id)
    db.commit()


@router.get(
    "/{survey_id}/questions/{question_id}/options",
    response_model=list[AnswerOptionRead],
    summary="Listar opciones de una pregunta",
)
def list_options_endpoint(
    svc: QuestionServiceDep,
    survey_id: int = Path(..., gt=0),
    question_id: int = Path(..., gt=0),
) -> list[AnswerOption]:
    return svc.list_answer_options(survey_id, question_id)


@router.post(
    "/{survey_id}/questions/{question_id}/options",
    response_model=AnswerOptionRead,
    status_code=status.HTTP_201_CREATED,
    summary="Añadir opción de respuesta",
)
def create_option_endpoint(
    payload: AnswerOptionCreate,
    db: DbSessionDep,
    svc: QuestionServiceDep,
    survey_id: int = Path(..., gt=0),
    question_id: int = Path(..., gt=0),
) -> AnswerOption:
    opt = svc.add_answer_option(survey_id, question_id, label=payload.label, position=payload.position)
    db.commit()
    db.refresh(opt)
    return opt


@router.put(
    "/{survey_id}/questions/{question_id}/options/{option_id}",
    response_model=AnswerOptionRead,
    summary="Actualizar opción",
)
def update_option_endpoint(
    payload: AnswerOptionUpdate,
    db: DbSessionDep,
    svc: QuestionServiceDep,
    survey_id: int = Path(..., gt=0),
    question_id: int = Path(..., gt=0),
    option_id: int = Path(..., gt=0),
) -> AnswerOption:
    opt = svc.update_answer_option(
        survey_id,
        question_id,
        option_id,
        label=payload.label,
        position=payload.position,
    )
    db.commit()
    db.refresh(opt)
    return opt


@router.delete(
    "/{survey_id}/questions/{question_id}/options/{option_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar opción",
)
def delete_option_endpoint(
    db: DbSessionDep,
    svc: QuestionServiceDep,
    survey_id: int = Path(..., gt=0),
    question_id: int = Path(..., gt=0),
    option_id: int = Path(..., gt=0),
) -> None:
    svc.delete_answer_option(survey_id, question_id, option_id)
    db.commit()


@router.post(
    "/{survey_id}/responses",
    response_model=SurveySubmissionRead,
    status_code=status.HTTP_201_CREATED,
    summary="Enviar respuestas (endpoint público)",
)
def submit_survey_responses(
    payload: SurveySubmissionCreate,
    db: DbSessionDep,
    svc: ResponseServiceDep,
    survey_id: int = Path(..., gt=0),
) -> SurveyResponse:
    selections = [
        PublicAnswerSelection(question_id=a.question_id, answer_option_id=a.answer_option_id)
        for a in payload.answers
    ]
    submission = svc.submit_public_response(survey_id, selections)
    db.commit()
    db.refresh(submission)
    return submission


@router.get(
    "/{survey_id}/results",
    response_model=SurveyResultsDTO,
    summary="Resultados agregados (conteos y porcentajes)",
)
def get_survey_results(
    svc: ResultServiceDep,
    survey_id: int = Path(..., gt=0),
) -> SurveyResultsDTO:
    return svc.get_survey_results(survey_id)
