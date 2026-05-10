/**
 * CRUD encuestas: métodos surveyService → endpoints REST reales.
 */
import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import * as surveyService from '../../services/surveyService.js';
import { Card } from '../../components/ui/Card.jsx';
import { Button } from '../../components/ui/Button.jsx';
import { Input } from '../../components/ui/Input.jsx';
import { Modal } from '../../components/ui/Modal.jsx';
import { Alert } from '../../components/ui/Alert.jsx';
import { Spinner } from '../../components/ui/Spinner.jsx';

export function SurveysPage() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [filter, setFilter] = useState('');
  const [modal, setModal] = useState(null);
  const [form, setForm] = useState({ title: '', description: '' });

  const load = async () => {
    const data = await surveyService.listSurveys();
    setRows(data);
  };

  useEffect(() => {
    let cancel = false;
    (async () => {
      try {
        setLoading(true);
        await load();
      } catch (e) {
        if (!cancel) setError(e.message);
      } finally {
        if (!cancel) setLoading(false);
      }
    })();
    return () => {
      cancel = true;
    };
  }, []);

  const filtered = useMemo(() => {
    const s = filter.trim().toLowerCase();
    if (!s) return rows;
    return rows.filter((r) => r.title.toLowerCase().includes(s));
  }, [rows, filter]);

  const openCreate = () => {
    setForm({ title: '', description: '' });
    setModal('create');
  };

  const openEdit = (row) => {
    setForm({ title: row.title, description: row.description || '' });
    setModal(`edit:${row.id}`);
  };

  const save = async () => {
    setError(null);
    try {
      if (modal === 'create') {
        await surveyService.createSurvey({ title: form.title, description: form.description || null });
      } else if (modal?.startsWith('edit:')) {
        const id = Number(modal.split(':')[1]);
        await surveyService.updateSurvey(id, { title: form.title, description: form.description || null });
      }
      setModal(null);
      await load();
    } catch (e) {
      setError(e.message);
    }
  };

  const remove = async (id) => {
    if (!window.confirm('¿Eliminar esta encuesta y datos relacionados?')) return;
    setError(null);
    try {
      await surveyService.deleteSurvey(id);
      await load();
    } catch (e) {
      setError(e.message);
    }
  };

  if (loading) return <Spinner />;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h2 className="text-xl font-semibold text-slate-900">Encuestas</h2>
        <Button onClick={openCreate}>Nueva encuesta</Button>
      </div>

      <div className="max-w-sm">
        <Input label="Filtrar" value={filter} onChange={(e) => setFilter(e.target.value)} />
      </div>

      {error && <Alert type="error">{error}</Alert>}

      <Card>
        <div className="overflow-x-auto">
          <table className="min-w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-slate-500">
                <th className="py-2 pr-4">ID</th>
                <th className="py-2 pr-4">Título</th>
                <th className="py-2 pr-4">Descripción</th>
                <th className="py-2 text-right">Acciones</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((r) => (
                <tr key={r.id} className="border-b border-slate-100">
                  <td className="py-3 pr-4">{r.id}</td>
                  <td className="py-3 pr-4 font-medium">{r.title}</td>
                  <td className="py-3 pr-4 text-slate-600">{r.description || '—'}</td>
                  <td className="py-3 text-right">
                    <div className="flex justify-end gap-2 flex-wrap">
                      <Link to={`/admin/surveys/${r.id}/questions`}>
                        <Button variant="secondary" type="button">
                          Preguntas
                        </Button>
                      </Link>
                      <Link to={`/admin/surveys/${r.id}/results`}>
                        <Button variant="secondary" type="button">
                          Resultados
                        </Button>
                      </Link>
                      <Button type="button" variant="ghost" onClick={() => openEdit(r)}>
                        Editar
                      </Button>
                      <Button type="button" variant="danger" onClick={() => remove(r.id)}>
                        Eliminar
                      </Button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>

      <Modal
        open={modal === 'create' || (modal || '').startsWith('edit:')}
        title={modal === 'create' ? 'Nueva encuesta' : 'Editar encuesta'}
        onClose={() => setModal(null)}
      >
        <div className="space-y-4">
          <Input label="Título" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
          <label className="block">
            <span className="mb-1 block text-sm font-medium text-slate-700">Descripción</span>
            <textarea
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              rows={3}
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
            />
          </label>
          <div className="flex justify-end gap-2">
            <Button variant="secondary" type="button" onClick={() => setModal(null)}>
              Cancelar
            </Button>
            <Button type="button" onClick={save}>
              Guardar
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  );
}
