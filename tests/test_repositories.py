"""Pruebas de repositorios contra la BD de prueba (`db_session`)."""

from sqlalchemy.orm import Session

from app.models.answer_option import AnswerOption
from app.models.question import Question
from app.models.question_response import QuestionResponse
from app.models.survey import Survey
from app.models.survey_response import SurveyResponse
from app.repositories import (
    AnswerRepository,
    QuestionRepository,
    ResponseRepository,
    SurveyRepository,
)


def test_survey_repository_crud(db_session: Session):
    repo = SurveyRepository(db_session)
    s = Survey(title="T", description=None)
    repo.add(s)
    assert s.id is not None
    loaded = repo.get_by_id(s.id)
    assert loaded is not None and loaded.title == "T"
    assert repo.delete_by_id(s.id) is True
    assert repo.get_by_id(s.id) is None


def test_question_and_answer_repositories(db_session: Session):
    sr = SurveyRepository(db_session)
    qr = QuestionRepository(db_session)
    ar = AnswerRepository(db_session)
    survey = Survey(title="S", description=None)
    sr.add(survey)
    q = Question(survey_id=survey.id, prompt="Q?", position=0)
    qr.add(q)
    opt = AnswerOption(question_id=q.id, label="A", position=0)
    ar.add(opt)
    db_session.commit()

    assert len(qr.list_for_survey(survey.id)) == 1
    assert len(ar.list_for_question(q.id)) == 1
    assert qr.delete_by_id(q.id) is True
    db_session.commit()
    assert ar.get_by_id(opt.id) is None


def test_response_repository_survey_and_question_rows(db_session: Session):
    sr = SurveyRepository(db_session)
    qr = QuestionRepository(db_session)
    ar = AnswerRepository(db_session)
    rr = ResponseRepository(db_session)

    survey = Survey(title="Encuesta", description=None)
    sr.add(survey)
    q = Question(survey_id=survey.id, prompt="?", position=0)
    qr.add(q)
    opt = AnswerOption(question_id=q.id, label="Si", position=0)
    ar.add(opt)
    db_session.commit()

    sub = SurveyResponse(survey_id=survey.id)
    rr.add_survey_response(sub)
    row = QuestionResponse(
        survey_response_id=sub.id,
        question_id=q.id,
        answer_option_id=opt.id,
    )
    rr.add_question_response(row)
    db_session.commit()

    assert len(rr.list_survey_responses_for_survey(survey.id)) == 1
    lines = rr.list_question_responses_for_survey_response(sub.id)
    assert len(lines) == 1
    assert rr.delete_question_response_by_id(lines[0].id) is True
    db_session.commit()
    assert rr.delete_survey_response_by_id(sub.id) is True


def test_protocols_structural_subtyping(db_session: Session):
    """Las implementaciones satisfacen los Protocol sin herencia explícita (duck typing)."""

    from app.repositories.protocols import (
        IAnswerRepository,
        IQuestionRepository,
        IResponseRepository,
        ISurveyRepository,
    )

    s: ISurveyRepository = SurveyRepository(db_session)
    q: IQuestionRepository = QuestionRepository(db_session)
    a: IAnswerRepository = AnswerRepository(db_session)
    r: IResponseRepository = ResponseRepository(db_session)
    assert s.list_all(limit=1) == []
    assert q.list_for_survey(999) == []
    assert a.list_for_question(999) == []
    assert r.list_survey_responses_for_survey(999) == []
