"""Registro centralizado de manejadores HTTP para errores de dominio (SRP)."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exceptions.domain import InvalidSurveySubmissionError, NotFoundError


def register_exception_handlers(app: FastAPI) -> None:
    """Mapea excepciones de negocio a respuestas coherentes (único punto de política HTTP)."""

    @app.exception_handler(NotFoundError)
    async def _handle_not_found(_request: Request, exc: NotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(InvalidSurveySubmissionError)
    async def _handle_invalid_submission(
        _request: Request,
        exc: InvalidSurveySubmissionError,
    ) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": str(exc)})
