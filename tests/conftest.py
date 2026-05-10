"""
Configuración compartida de pytest.

Base de datos de pruebas:
- Motor SQLite en memoria con `StaticPool` para que TestClient y varias conexiones
  compartan el mismo esquema (evita `no such table` al mezclar hilos/conexiones).

Fixtures principales:
- `memory_engine` / `db_session`: pruebas de repositorios y servicios sin tocar `surveys.db`.
- `api_client`: FastAPI con `get_db` sobrescrito hacia esa misma BD.
- `client`: app por defecto (p. ej. humo de `/health` sin override).
"""

from __future__ import annotations

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import get_db, init_db
from app.main import create_app


@pytest.fixture
def memory_engine():
    """Un motor SQLite en RAM por test; `StaticPool` comparte una sola BD entre conexiones."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    init_db(bind=engine)
    return engine


@pytest.fixture
def session_factory(memory_engine):
    return sessionmaker(autocommit=False, autoflush=False, bind=memory_engine)


@pytest.fixture
def db_session(session_factory):
    """Sesión SQLAlchemy acotada al test."""
    db = session_factory()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def app_with_test_db(memory_engine):
    """App FastAPI con `Depends(get_db)` apuntando al motor de prueba."""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=memory_engine)

    def override_get_db():
        db = SessionLocal()
        try:
            yield db
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    application = create_app()
    application.dependency_overrides[get_db] = override_get_db
    yield application
    application.dependency_overrides.clear()


@pytest.fixture
def api_client(app_with_test_db):
    """Cliente HTTP para tests de endpoints con BD aislada."""
    from fastapi.testclient import TestClient

    with TestClient(app_with_test_db) as client:
        yield client


@pytest.fixture
def client():
    """Cliente sobre la app estándar (sin override); la BD es la del `.env` si existe."""
    from fastapi.testclient import TestClient

    return TestClient(create_app())
