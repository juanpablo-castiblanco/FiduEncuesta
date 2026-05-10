/**
 * Resultados agregados → GET .../results (ResultService / mismo contrato que panel HTML legacy).
 */
import { api } from './api.js';

export async function getSurveyResults(surveyId) {
  const { data } = await api.get(`/api/v1/surveys/${surveyId}/results`);
  return data;
}
