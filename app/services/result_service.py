"""
Agregación de resultados (conteos y porcentajes) para una encuesta.

SRP: solo calcula estadísticas a partir de datos ya persistidos; no escribe ni define rutas HTTP.
DRY: reutiliza listados de repos y una rutina única de agregación por `(question_id, answer_option_id)`.

DIP: depende únicamente de puertos de lectura de las mismas fuentes que el resto de la app.
"""

from __future__ import annotations

from collections import defaultdict

from app.repositories.protocols import (
    IAnswerRepository,
    IQuestionRepository,
    IResponseRepository,
    ISurveyRepository,
)
from app.schemas.results import OptionResultDTO, QuestionResultDTO, SurveyResultsDTO
from app.services.validation import require_survey


class ResultService:
    """Construye reportes agregados para dashboard / API de analítica."""

    def __init__(
        self,
        surveys: ISurveyRepository,
        questions: IQuestionRepository,
        answers: IAnswerRepository,
        responses: IResponseRepository,
    ) -> None:
        self._surveys = surveys
        self._questions = questions
        self._answers = answers
        self._responses = responses

    def get_survey_results(self, survey_id: int) -> SurveyResultsDTO:
        survey = require_survey(self._surveys, survey_id)
        submissions = self._responses.list_survey_responses_for_survey(survey_id)
        total_submissions = len(submissions)

        counts: dict[tuple[int, int], int] = defaultdict(int)
        for sub in submissions:
            rows = self._responses.list_question_responses_for_survey_response(sub.id)
            for row in rows:
                counts[(row.question_id, row.answer_option_id)] += 1

        question_models = self._questions.list_for_survey(survey_id)
        question_models.sort(key=lambda q: (q.position, q.id))

        questions_out: list[QuestionResultDTO] = []
        for q in question_models:
            options = self._answers.list_for_question(q.id)
            options.sort(key=lambda o: (o.position, o.id))
            option_rows: list[OptionResultDTO] = []
            for opt in options:
                c = counts.get((q.id, opt.id), 0)
                pct = (c / total_submissions * 100.0) if total_submissions else 0.0
                option_rows.append(
                    OptionResultDTO(
                        answer_option_id=opt.id,
                        label=opt.label,
                        count=c,
                        percentage=round(pct, 2),
                    ),
                )
            questions_out.append(
                QuestionResultDTO(
                    question_id=q.id,
                    prompt=q.prompt,
                    options=option_rows,
                ),
            )

        return SurveyResultsDTO(
            survey_id=survey.id,
            survey_title=survey.title,
            total_submissions=total_submissions,
            questions=questions_out,
        )
