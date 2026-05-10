/**
 * Vista pública de encuesta: GET /surveys/:id/detail + POST /surveys/:id/responses.
 * Estado local solo para selección; validación visual antes de enviar.
 */
import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import * as surveyService from '../services/surveyService.js';
import * as responseService from '../services/responseService.js';
import { Card } from '../components/ui/Card.jsx';
import { Button } from '../components/ui/Button.jsx';
import { Alert } from '../components/ui/Alert.jsx';
import { Spinner } from '../components/ui/Spinner.jsx';

export function SurveyTakePage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [detail, setDetail] = useState(null);
  const [answers, setAnswers] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    let cancel = false;
    (async () => {
      try {
        setLoading(true);
        const d = await surveyService.getSurveyDetail(Number(id));
        if (!cancel) setDetail(d);
      } catch (e) {
        if (!cancel) setError(e.message);
      } finally {
        if (!cancel) setLoading(false);
      }
    })();
    return () => {
      cancel = true;
    };
  }, [id]);

  const onPick = (questionId, optionId) => {
    setAnswers((prev) => ({ ...prev, [questionId]: optionId }));
  };

  const onSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    const blocks = detail?.questions || [];
    const missing = blocks.filter((b) => !answers[b.question.id]);
    if (missing.length) {
      setError('Debes responder todas las preguntas.');
      return;
    }
    const payload = blocks.map((b) => ({
      question_id: b.question.id,
      answer_option_id: answers[b.question.id],
    }));
    try {
      setSubmitting(true);
      await responseService.submitResponses(Number(id), payload);
      navigate(`/survey/${id}/results`, { replace: true });
    } catch (e) {
      setError(e.message);
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <Spinner />;
  if (!detail) return error ? <Alert type="error">{error}</Alert> : null;

  return (
    <div className="mx-auto max-w-2xl">
      <Card title={detail.survey.title} subtitle={detail.survey.description || undefined}>
        <form onSubmit={onSubmit} className="space-y-8">
          {detail.questions.length === 0 && (
            <Alert type="info">Esta encuesta aún no tiene preguntas configuradas.</Alert>
          )}
          {detail.questions.map(({ question, options }) => (
            <fieldset key={question.id} className="rounded-lg border border-slate-200 p-4">
              <legend className="px-1 text-sm font-semibold text-slate-800">{question.prompt}</legend>
              <p className="mb-3 text-xs text-slate-500">Tipo: {question.question_type}</p>
              <div className="space-y-2">
                {options.map((o) => (
                  <label key={o.id} className="flex cursor-pointer items-center gap-2 text-sm">
                    <input
                      type="radio"
                      name={`q-${question.id}`}
                      checked={answers[question.id] === o.id}
                      onChange={() => onPick(question.id, o.id)}
                    />
                    {o.label}
                  </label>
                ))}
              </div>
            </fieldset>
          ))}
          {error && <Alert type="error">{error}</Alert>}
          <div className="flex flex-wrap gap-3">
            <Button type="submit" disabled={submitting}>
              {submitting ? 'Enviando…' : 'Enviar respuestas'}
            </Button>
            <Link to={`/survey/${id}/results`}>
              <Button type="button" variant="secondary">
                Ver resultados actuales
              </Button>
            </Link>
          </div>
        </form>
      </Card>
    </div>
  );
}
