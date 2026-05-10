/**
 * CRUD preguntas y opciones: delegación 1:1 en questionService → endpoints FastAPI.
 * Tipo de pregunta fijo single_choice (backend); la UI lo muestra como solo lectura.
 */
import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import * as surveyService from '../../services/surveyService.js';
import * as questionService from '../../services/questionService.js';
import { Card } from '../../components/ui/Card.jsx';
import { Button } from '../../components/ui/Button.jsx';
import { Input } from '../../components/ui/Input.jsx';
import { Modal } from '../../components/ui/Modal.jsx';
import { Alert } from '../../components/ui/Alert.jsx';
import { Spinner } from '../../components/ui/Spinner.jsx';

export function SurveyQuestionsPage() {
  const { id } = useParams();
  const surveyId = Number(id);
  const [detail, setDetail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const [qModal, setQModal] = useState(null);
  const [qForm, setQForm] = useState({ prompt: '', position: 0 });

  const [oModal, setOModal] = useState(null);
  const [oForm, setOForm] = useState({ label: '', position: 0 });

  const reload = useCallback(async () => {
    const d = await surveyService.getSurveyDetail(surveyId);
    setDetail(d);
  }, [surveyId]);

  useEffect(() => {
    let cancel = false;
    (async () => {
      try {
        setLoading(true);
        await reload();
      } catch (e) {
        if (!cancel) setError(e.message);
      } finally {
        if (!cancel) setLoading(false);
      }
    })();
    return () => {
      cancel = true;
    };
  }, [reload]);

  const saveQuestion = async () => {
    setError(null);
    try {
      if (qModal === 'new') {
        await questionService.createQuestion(surveyId, {
          prompt: qForm.prompt,
          position: Number(qForm.position) || 0,
          question_type: 'single_choice',
        });
      } else if (qModal?.startsWith('edit:')) {
        const qid = Number(qModal.split(':')[1]);
        await questionService.updateQuestion(surveyId, qid, {
          prompt: qForm.prompt,
          position: qForm.position != null ? Number(qForm.position) : undefined,
        });
      }
      setQModal(null);
      await reload();
    } catch (e) {
      setError(e.message);
    }
  };

  const delQuestion = async (qid) => {
    if (!window.confirm('¿Eliminar pregunta y opciones?')) return;
    setError(null);
    try {
      await questionService.deleteQuestion(surveyId, qid);
      await reload();
    } catch (e) {
      setError(e.message);
    }
  };

  const saveOption = async () => {
    if (!oModal) return;
    const parts = oModal.split(':');
    const action = parts[0];
    setError(null);
    try {
      if (action === 'newopt') {
        const qid = Number(parts[1]);
        await questionService.createOption(surveyId, qid, {
          label: oForm.label,
          position: Number(oForm.position) || 0,
        });
      } else if (action === 'editopt') {
        const qid = Number(parts[1]);
        const optionId = Number(parts[2]);
        await questionService.updateOption(surveyId, qid, optionId, {
          label: oForm.label,
          position: oForm.position != null ? Number(oForm.position) : undefined,
        });
      }
      setOModal(null);
      await reload();
    } catch (e) {
      setError(e.message);
    }
  };

  const delOption = async (qid, oid) => {
    if (!window.confirm('¿Eliminar esta opción?')) return;
    setError(null);
    try {
      await questionService.deleteOption(surveyId, qid, oid);
      await reload();
    } catch (e) {
      setError(e.message);
    }
  };

  if (loading) return <Spinner />;
  if (!detail) return <Alert type="error">{error || 'No encontrado'}</Alert>;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-semibold text-slate-900">{detail.survey.title}</h2>
          <p className="text-sm text-slate-600">{detail.survey.description || '—'}</p>
        </div>
        <div className="flex gap-2">
          <Link to="/admin/surveys">
            <Button variant="secondary" type="button">
              Volver
            </Button>
          </Link>
          <Button
            type="button"
            onClick={() => {
              setQForm({ prompt: '', position: detail.questions.length });
              setQModal('new');
            }}
          >
            Nueva pregunta
          </Button>
        </div>
      </div>

      {error && <Alert type="error">{error}</Alert>}

      <div className="space-y-6">
        {detail.questions.map(({ question, options }) => (
          <Card
            key={question.id}
            title={`#${question.position} · ${question.prompt}`}
            subtitle={`Tipo: ${question.question_type}`}
          >
            <div className="mb-4 flex flex-wrap gap-2">
              <Button
                type="button"
                variant="secondary"
                onClick={() => {
                  setQForm({ prompt: question.prompt, position: question.position });
                  setQModal(`edit:${question.id}`);
                }}
              >
                Editar pregunta
              </Button>
              <Button type="button" variant="danger" onClick={() => delQuestion(question.id)}>
                Eliminar pregunta
              </Button>
              <Button
                type="button"
                onClick={() => {
                  setOForm({ label: '', position: options.length });
                  setOModal(`newopt:${question.id}`);
                }}
              >
                Añadir opción
              </Button>
            </div>
            <div className="overflow-x-auto">
              <table className="min-w-full text-left text-sm">
                <thead>
                  <tr className="border-b border-slate-200 text-slate-500">
                    <th className="py-2 pr-4">Opción</th>
                    <th className="py-2 pr-4">Pos.</th>
                    <th className="py-2 text-right">Acciones</th>
                  </tr>
                </thead>
                <tbody>
                  {options.map((o) => (
                    <tr key={o.id} className="border-b border-slate-100">
                      <td className="py-2 pr-4">{o.label}</td>
                      <td className="py-2 pr-4">{o.position}</td>
                      <td className="py-2 text-right">
                        <Button
                          type="button"
                          variant="ghost"
                          className="mr-2"
                          onClick={() => {
                            setOForm({ label: o.label, position: o.position });
                            setOModal(`editopt:${question.id}:${o.id}`);
                          }}
                        >
                          Editar
                        </Button>
                        <Button type="button" variant="danger" onClick={() => delOption(question.id, o.id)}>
                          Eliminar
                        </Button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        ))}
      </div>

      <Modal
        open={!!qModal && (qModal === 'new' || qModal.startsWith('edit:'))}
        title={qModal === 'new' ? 'Nueva pregunta' : 'Editar pregunta'}
        onClose={() => setQModal(null)}
      >
        <div className="space-y-4">
          <Input
            label="Texto"
            value={qForm.prompt}
            onChange={(e) => setQForm({ ...qForm, prompt: e.target.value })}
          />
          <Input
            label="Posición"
            type="number"
            min={0}
            value={qForm.position}
            onChange={(e) => setQForm({ ...qForm, position: e.target.value })}
          />
          <p className="text-xs text-slate-500">Tipo fijado en backend a selección única por pregunta.</p>
          <div className="flex justify-end gap-2">
            <Button variant="secondary" type="button" onClick={() => setQModal(null)}>
              Cancelar
            </Button>
            <Button type="button" onClick={saveQuestion}>
              Guardar
            </Button>
          </div>
        </div>
      </Modal>

      <Modal
        open={!!oModal && (oModal.startsWith('newopt:') || oModal.startsWith('editopt:'))}
        title={oModal?.startsWith('newopt') ? 'Nueva opción' : 'Editar opción'}
        onClose={() => setOModal(null)}
      >
        <div className="space-y-4">
          <Input label="Etiqueta" value={oForm.label} onChange={(e) => setOForm({ ...oForm, label: e.target.value })} />
          <Input
            label="Posición"
            type="number"
            min={0}
            value={oForm.position}
            onChange={(e) => setOForm({ ...oForm, position: e.target.value })}
          />
          <div className="flex justify-end gap-2">
            <Button variant="secondary" type="button" onClick={() => setOModal(null)}>
              Cancelar
            </Button>
            <Button type="button" onClick={saveOption}>
              Guardar
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  );
}
