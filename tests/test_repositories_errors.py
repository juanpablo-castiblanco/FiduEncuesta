"""Casos límite y errores silenciosos en repositorios (sin excepciones de SQLAlchemy esperadas)."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import init_db
from app.models.survey import Survey
from app.repositories import AnswerRepository, QuestionRepository, SurveyRepository


def _engine():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    init_db(bind=engine)
    return engine


def test_survey_delete_missing_returns_false():
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine())
    db = SessionLocal()
    try:
        repo = SurveyRepository(db)
        assert repo.delete_by_id(999_999) is False
    finally:
        db.close()


def test_answer_delete_missing_returns_false():
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine())
    db = SessionLocal()
    try:
        repo = AnswerRepository(db)
        assert repo.delete_by_id(999_999) is False
    finally:
        db.close()


def test_list_survey_empty_database():
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine())
    db = SessionLocal()
    try:
        repo = SurveyRepository(db)
        assert repo.list_all(limit=10) == []
    finally:
        db.close()


def test_save_roundtrip_survey():
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine())
    db = SessionLocal()
    try:
        repo = SurveyRepository(db)
        s = Survey(title="A", description=None)
        repo.add(s)
        db.commit()
        s.title = "B"
        saved = repo.save(s)
        assert saved.title == "B"
    finally:
        db.close()
