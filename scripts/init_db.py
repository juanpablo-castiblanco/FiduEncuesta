"""
Script de inicialización del esquema (sin Alembic).

Ejecutar desde la raíz del proyecto:

    python scripts/init_db.py

Usa la misma `DATABASE_URL` que la aplicación (variables de entorno / `.env`).
"""

from __future__ import annotations

import sys
from pathlib import Path

# Permite `python scripts/init_db.py` sin instalar el paquete (DRY con pytest.ini / PYTHONPATH).
_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from app.database import init_db  # noqa: E402


def main() -> None:
    """Crea tablas si no existen (`create_all` es idempotente para tablas ya creadas)."""
    init_db()
    print("Base de datos inicializada (tablas registradas en metadata aplicadas al motor).")


if __name__ == "__main__":
    main()
