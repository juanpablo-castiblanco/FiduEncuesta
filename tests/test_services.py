"""Pruebas de servicios con repos reales sobre la BD de prueba (`db_session`)."""

import pytest

from app.exceptions.domain import InvalidSurveySubmissionError, SurveyNotFoundError
from app.repositories import (
    AnswerRepository,
    QuestionRepository,
    ResponseRepository,
    SurveyRepository,
)
from app.services import (
    PublicAnswerSelection,
    QuestionService,
    ResponseService,
    ResultService,
    SurveyService,
)


def _wire(db):
    surveys_r = SurveyRepository(db)
    questions_r = QuestionRepository(db)
    answers_r = AnswerRepository(db)
    responses_r = ResponseRepository(db)
    return (
        SurveyService(surveys_r),
        QuestionService(surveys_r, questions_r, answers_r),
        ResponseService(surveys_r, questions_r, answers_r, responses_r),
        ResultService(surveys_r, questions_r, answers_r, responses_r),
    )


def test_survey_service_get_raises_when_missing(db_session):
    survey_svc, *_ = _wire(db_session)
    with pytest.raises(SurveyNotFoundError):
        survey_svc.get_by_id(999)


def test_full_survey_flow_submit_and_results(db_session):
    survey_svc, question_svc, response_svc, result_svc = _wire(db_session)
    s = survey_svc.create(title="Test", description=None)
    db_session.commit()
    q = question_svc.add_question(s.id, prompt="Q1?", position=0)
    o1 = question_svc.add_answer_option(s.id, q.id, label="A", position=0)
    o2 = question_svc.add_answer_option(s.id, q.id, label="B", position=1)
    db_session.commit()

    sub = response_svc.submit_public_response(
        s.id,
        [PublicAnswerSelection(question_id=q.id, answer_option_id=o1.id)],
    )
    db_session.commit()

    assert sub.id is not None
    results = result_svc.get_survey_results(s.id)
    assert results.total_submissions == 1
    assert results.questions[0].options[0].count == 1
    assert results.questions[0].options[0].percentage == 100.0
    assert results.questions[0].options[1].count == 0
    assert results.questions[0].options[1].percentage == 0.0

    response_svc.submit_public_response(
        s.id,
        [PublicAnswerSelection(question_id=q.id, answer_option_id=o2.id)],
    )
    db_session.commit()
    results2 = result_svc.get_survey_results(s.id)
    assert results2.total_submissions == 2
    assert results2.questions[0].options[0].count == 1
    assert results2.questions[0].options[0].percentage == 50.0
    assert results2.questions[0].options[1].percentage == 50.0


def test_submit_rejects_wrong_option_for_question(db_session):
    survey_svc, question_svc, response_svc, _ = _wire(db_session)
    s = survey_svc.create(title="T", description=None)
    q1 = question_svc.add_question(s.id, prompt="Q1", position=0)
    q2 = question_svc.add_question(s.id, prompt="Q2", position=1)
    question_svc.add_answer_option(s.id, q1.id, label="x", position=0)
    o_q2 = question_svc.add_answer_option(s.id, q2.id, label="y", position=0)
    db_session.commit()

    with pytest.raises(InvalidSurveySubmissionError):
        response_svc.submit_public_response(
            s.id,
            [
                PublicAnswerSelection(question_id=q1.id, answer_option_id=o_q2.id),
                PublicAnswerSelection(question_id=q2.id, answer_option_id=o_q2.id),
            ],
        )


def test_submit_requires_all_questions(db_session):
    survey_svc, question_svc, response_svc, _ = _wire(db_session)
    s = survey_svc.create(title="T", description=None)
    q1 = question_svc.add_question(s.id, prompt="Q1", position=0)
    question_svc.add_question(s.id, prompt="Q2", position=1)
    o1 = question_svc.add_answer_option(s.id, q1.id, label="x", position=0)
    db_session.commit()

    with pytest.raises(InvalidSurveySubmissionError):
        response_svc.submit_public_response(
            s.id,
            [PublicAnswerSelection(question_id=q1.id, answer_option_id=o1.id)],
        )
