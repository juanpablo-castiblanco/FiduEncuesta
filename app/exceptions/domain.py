"""Errores de dominio (sin detalles HTTP: el mapeo a status codes vive en `handlers`)."""


class DomainError(Exception):
    """Raíz de errores de negocio."""

    pass


class NotFoundError(DomainError):
    """Recurso referenciado no existe."""

    pass


class SurveyNotFoundError(NotFoundError):
    def __init__(self, survey_id: int) -> None:
        self.survey_id = survey_id
        super().__init__(f"Encuesta no encontrada: id={survey_id}")


class QuestionNotFoundError(NotFoundError):
    def __init__(self, question_id: int) -> None:
        self.question_id = question_id
        super().__init__(f"Pregunta no encontrada: id={question_id}")


class AnswerOptionNotFoundError(NotFoundError):
    def __init__(self, option_id: int) -> None:
        self.option_id = option_id
        super().__init__(f"Opción de respuesta no encontrada: id={option_id}")


class InvalidSurveySubmissionError(DomainError):
    """Payload público de respuestas inconsistente con la encuesta."""

    pass
