"""Base declarativa compartida por todos los modelos SQLAlchemy."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Clase base ORM; los modelos concretos heredarán de ella."""
