"""Comprobaciones de metadatos ORM."""

from sqlalchemy import create_engine

from app.database import init_db
from app.models import Base


def test_metadata_contains_core_tables():
    import app.models  # noqa: F401 — registro de tablas en metadata.

    expected = {
        "surveys",
        "questions",
        "answer_options",
        "survey_responses",
        "question_responses",
    }
    assert expected.issubset(Base.metadata.tables.keys())


def test_init_db_with_memory_engine():
    """init_db(bind=...) no persiste en disco; útil para pruebas de esquema."""
    memory = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    init_db(bind=memory)
    with memory.connect() as conn:
        names = conn.exec_driver_sql(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        ).fetchall()
    flat = {row[0] for row in names if row[0] != "sqlite_sequence"}
    assert "surveys" in flat
    assert "question_responses" in flat
