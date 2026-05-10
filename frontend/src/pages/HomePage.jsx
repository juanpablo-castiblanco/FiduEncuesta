/**
 * Página principal: lista dinámica desde GET /surveys (surveyService).
 * Filtro local (DRY mínimo en UI): búsqueda sin duplicar llamadas al backend.
 */
import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import * as surveyService from '../services/surveyService.js';
import { Card } from '../components/ui/Card.jsx';
import { Input } from '../components/ui/Input.jsx';
import { Spinner } from '../components/ui/Spinner.jsx';
import { Alert } from '../components/ui/Alert.jsx';
import { Button } from '../components/ui/Button.jsx';

export function HomePage() {
  const [surveys, setSurveys] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [q, setQ] = useState('');

  useEffect(() => {
    let cancel = false;
    (async () => {
      try {
        setLoading(true);
        const data = await surveyService.listSurveys();
        if (!cancel) setSurveys(data);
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
    const s = q.trim().toLowerCase();
    if (!s) return surveys;
    return surveys.filter((x) => x.title.toLowerCase().includes(s));
  }, [surveys, q]);

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold tracking-tight text-slate-900">Encuestas disponibles</h1>
        <p className="mt-2 max-w-2xl text-slate-600">
          Elige una encuesta para responder. Los datos provienen en tiempo real de la API REST del backend.
        </p>
      </div>

      <div className="mb-6 max-w-md">
        <Input label="Buscar por título" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Ej. satisfacción" />
      </div>

      {loading && <Spinner />}
      {error && <Alert type="error">{error}</Alert>}

      {!loading && !error && (
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {filtered.map((s) => (
            <Card key={s.id} title={s.title} subtitle={s.description || 'Sin descripción'}>
              <div className="flex flex-wrap gap-2">
                <Link to={`/survey/${s.id}`}>
                  <Button variant="primary">Responder</Button>
                </Link>
                <Link to={`/survey/${s.id}/results`}>
                  <Button variant="secondary">Ver resultados</Button>
                </Link>
              </div>
            </Card>
          ))}
          {filtered.length === 0 && (
            <p className="col-span-full text-center text-slate-500">No hay encuestas que coincidan.</p>
          )}
        </div>
      )}
    </div>
  );
}
