"""DTOs de salida para reportes de encuesta (sin lógica; solo contratos de datos)."""

from pydantic import BaseModel, ConfigDict, Field


class OptionResultDTO(BaseModel):
    answer_option_id: int
    label: str
    count: int
    percentage: float = Field(ge=0, le=100)


class QuestionResultDTO(BaseModel):
    question_id: int
    prompt: str
    options: list[OptionResultDTO]


class SurveyResultsDTO(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "survey_id": 1,
                "survey_title": "Encuesta demo",
                "total_submissions": 42,
                "questions": [
                    {
                        "question_id": 10,
                        "prompt": "¿Recomendarías el curso?",
                        "options": [
                            {
                                "answer_option_id": 100,
                                "label": "Sí",
                                "count": 30,
                                "percentage": 71.43,
                            },
                            {
                                "answer_option_id": 101,
                                "label": "No",
                                "count": 12,
                                "percentage": 28.57,
                            },
                        ],
                    }
                ],
            }
        },
    )

    survey_id: int
    survey_title: str
    total_submissions: int
    questions: list[QuestionResultDTO]
