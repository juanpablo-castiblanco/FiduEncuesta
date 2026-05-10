"""
Infraestructura compartida de repositorios SQLAlchemy.

DRY: centraliza la dependencia `Session` para no repetir `__init__` en cada adaptador.
DIP: la sesión se inyecta desde fuera (p. ej. `get_db` en FastAPI), no se crea aquí.
"""

from __future__ import annotations

from sqlalchemy.orm import Session


class SessionBoundRepository:
    """
    Repositorio acoplado a una `Session` del mismo unit-of-work.

    SRP: solo conserva la referencia a sesión; las consultas viven en subclases concretas.
    """

    __slots__ = ("_session",)

    def __init__(self, session: Session) -> None:
        self._session = session
