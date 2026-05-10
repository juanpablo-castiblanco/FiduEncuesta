/**
 * Dashboard administrativo: consume GET /surveys/stats/dashboard (sin lógica propia).
 */
import { useEffect, useState } from 'react';
import * as dashboardService from '../../services/dashboardService.js';
import { Card } from '../../components/ui/Card.jsx';
import { Spinner } from '../../components/ui/Spinner.jsx';
import { Alert } from '../../components/ui/Alert.jsx';
import { Link } from 'react-router-dom';

export function DashboardPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancel = false;
    (async () => {
      try {
        const d = await dashboardService.getDashboardMetrics();
        if (!cancel) setData(d);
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

  if (loading) return <Spinner />;
  if (error) return <Alert type="error">{error}</Alert>;

  return (
    <div className="space-y-8">
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <Card title="Encuestas" subtitle="Total registradas">
          <p className="text-4xl font-bold text-brand-700">{data.total_surveys}</p>
        </Card>
        <Card title="Envíos" subtitle="Respuestas acumuladas (todas las encuestas)">
          <p className="text-4xl font-bold text-brand-800">{data.total_submissions}</p>
        </Card>
        <Card title="Acciones rápidas">
          <Link
            to="/admin/surveys"
            className="text-sm font-medium text-brand-700 hover:underline"
          >
            Gestionar encuestas →
          </Link>
        </Card>
      </div>

      <Card title="Resumen por encuesta">
        <div className="overflow-x-auto">
          <table className="min-w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-slate-500">
                <th className="py-2 pr-4">ID</th>
                <th className="py-2 pr-4">Título</th>
                <th className="py-2">Envíos</th>
              </tr>
            </thead>
            <tbody>
              {data.surveys.map((row) => (
                <tr key={row.survey_id} className="border-b border-slate-100">
                  <td className="py-2 pr-4">{row.survey_id}</td>
                  <td className="py-2 pr-4">{row.title}</td>
                  <td className="py-2">{row.submissions}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
}
