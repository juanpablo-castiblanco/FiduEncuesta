/**
 * Dashboard de resultados (admin): mismo contrato JSON que la vista pública.
 * Hook `usePolling` compartido con la página pública de resultados (DRY).
 */
import { Link, useParams } from 'react-router-dom';
import * as resultsService from '../../services/resultsService.js';
import { Card } from '../../components/ui/Card.jsx';
import { Spinner } from '../../components/ui/Spinner.jsx';
import { Alert } from '../../components/ui/Alert.jsx';
import { SurveyResultsCharts } from '../../components/charts/ResultsCharts.jsx';
import { usePolling } from '../../hooks/usePolling.js';

export function SurveyResultsPage() {
  const { id } = useParams();
  const sid = Number(id);
  const { data, loading, error } = usePolling(
    () => resultsService.getSurveyResults(sid),
    [sid],
    6000,
  );

  if (loading && !data) return <Spinner />;
  if (error) return <Alert type="error">{error}</Alert>;
  if (!data) return null;

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-semibold text-slate-900">{data.survey_title}</h2>
          <p className="text-sm text-slate-600">
            Total envíos: <strong>{data.total_submissions}</strong> · Actualización cada 6s
          </p>
        </div>
        <Link to={`/admin/surveys/${id}/questions`} className="text-sm font-medium text-brand-700 hover:underline">
          ← Editar preguntas
        </Link>
      </div>
      <Card title="Métricas por pregunta">
        <SurveyResultsCharts results={data} />
      </Card>
    </div>
  );
}
