/**
 * Métricas panel admin → GET /surveys/stats/dashboard (agrega ResultService por encuesta).
 */
import { api } from './api.js';

export async function getDashboardMetrics() {
  const { data } = await api.get('/api/v1/surveys/stats/dashboard');
  return data;
}
