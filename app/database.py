"""Infraestructura SQLAlchemy: motor y sesión (SRP: solo conectividad y ciclo de vida de sesión)."""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.config.settings import settings
from app.models.base import Base

_connect_args: dict[str, bool | str] = {}
if settings.database_url.startswith("sqlite"):
    # SQLite en modo threaded (FastAPI): permitir uso desde hilos distintos al de creación.
    _connect_args = {"check_same_thread": False}

# URL tomada de entorno vía Settings (DRY: misma fuente para app y scripts).
engine = create_engine(settings.database_url, connect_args=_connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """Dependencia FastAPI: una sesión por request; revierte ante errores no capturados."""
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def init_db(*, bind: Engine | None = None) -> None:
    """
    Crea tablas según modelos ORM.

    `bind` opcional permite tests en SQLite :memory: sin tocar el archivo de desarrollo (SRP en tests).
    """
    import app.models  # noqa: F401 — efecto lateral: registra modelos en Base.metadata.

    Base.metadata.create_all(bind=bind or engine)
