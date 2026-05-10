/**
 * Gráficos de resultados (Chart.js). Componente reutilizable: recibe el JSON del endpoint GET .../results.
 * Registro Chart.js una vez en este módulo (DRY frente a repetir register en cada página).
 */
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { Bar } from 'react-chartjs-2';

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend);

export function QuestionBarChart({ question }) {
  const labels = question.options.map((o) => o.label);
  const counts = question.options.map((o) => o.count);
  const percentages = question.options.map((o) => o.percentage);

  const data = {
    labels,
    datasets: [
      {
        label: 'Respuestas',
        data: counts,
        backgroundColor: '#E4002B',
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: false },
      tooltip: {
        callbacks: {
          label: (ctx) => {
            const i = ctx.dataIndex;
            return `${counts[i]} resp. (${percentages[i].toFixed(2)}%)`;
          },
        },
      },
    },
    scales: {
      y: { beginAtZero: true, ticks: { precision: 0 } },
    },
  };

  return (
    <div className="h-64">
      <Bar data={data} options={options} />
    </div>
  );
}

export function SurveyResultsCharts({ results }) {
  if (!results?.questions?.length) {
    return <p className="text-sm text-slate-500">No hay preguntas configuradas.</p>;
  }
  return (
    <div className="space-y-10">
      {results.questions.map((q) => (
        <section key={q.question_id}>
          <h3 className="mb-2 text-base font-semibold text-slate-900">{q.prompt}</h3>
          <ul className="mb-3 space-y-1 text-sm text-slate-600">
            {q.options.map((o) => (
              <li key={o.answer_option_id}>
                <strong>{o.label}</strong>: {o.count} ({o.percentage.toFixed(2)}%)
              </li>
            ))}
          </ul>
          <QuestionBarChart question={q} />
        </section>
      ))}
    </div>
  );
}
