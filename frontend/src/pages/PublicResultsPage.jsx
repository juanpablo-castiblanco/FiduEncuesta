/**
 * Resultados públicos en tiempo real: GET /surveys/:id/results + gráficos Chart.js.
 * Reutiliza `usePolling` + `resultsService` (sin duplicar lógica de refresco).
 */
import { Link, useParams } from 'react-router-dom';
import * as resultsService from '../services/resultsService.js';
import { Card } from '../components/ui/Card.jsx';
import { Spinner } from '../components/ui/Spinner.jsx';
import { Alert } from '../components/ui/Alert.jsx';
import { SurveyResultsCharts } from '../components/charts/ResultsCharts.jsx';
import { usePolling } from '../hooks/usePolling.js';

export function PublicResultsPage() {
  const { id } = useParams();
  const sid = Number(id);
  const { data, loading, error } = usePolling(
    () => resultsService.getSurveyResults(sid),
    [sid],
    8000,
  );

  if (loading && !data) return <Spinner />;
  if (error) return <Alert type="error">{error}</Alert>;
  if (!data) return null;

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">{data.survey_title}</h1>
          <p className="text-sm text-slate-600">
            Total de envíos: <strong>{data.total_submissions}</strong> · Actualización periódica cada 8s
          </p>
        </div>
        <Link to={`/survey/${id}`} className="text-sm font-medium text-brand-700 hover:underline">
          ← Responder encuesta
        </Link>
      </div>
      <Card title="Distribución por pregunta">
        <SurveyResultsCharts results={data} />
      </Card>
    </div>
  );
}
