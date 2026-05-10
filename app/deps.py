"""
Factores de dependencias FastAPI (DIP).

Las rutas solicitan servicios y sesión sin instanciar adaptadores SQLAlchemy manualmente.
"""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories import AnswerRepository, QuestionRepository, ResponseRepository, SurveyRepository
from app.services import QuestionService, ResponseService, ResultService, SurveyService


def get_survey_service(db: Session = Depends(get_db)) -> SurveyService:
    return SurveyService(SurveyRepository(db))


def get_question_service(db: Session = Depends(get_db)) -> QuestionService:
    return QuestionService(SurveyRepository(db), QuestionRepository(db), AnswerRepository(db))


def get_response_service(db: Session = Depends(get_db)) -> ResponseService:
    return ResponseService(
        SurveyRepository(db),
        QuestionRepository(db),
        AnswerRepository(db),
        ResponseRepository(db),
    )


def get_result_service(db: Session = Depends(get_db)) -> ResultService:
    return ResultService(
        SurveyRepository(db),
        QuestionRepository(db),
        AnswerRepository(db),
        ResponseRepository(db),
    )


SurveyServiceDep = Annotated[SurveyService, Depends(get_survey_service)]
QuestionServiceDep = Annotated[QuestionService, Depends(get_question_service)]
ResponseServiceDep = Annotated[ResponseService, Depends(get_response_service)]
ResultServiceDep = Annotated[ResultService, Depends(get_result_service)]
DbSessionDep = Annotated[Session, Depends(get_db)]
