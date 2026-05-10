/**
 * Envío público de respuestas → POST /surveys/{id}/responses (ResponseService en backend).
 */
import { api } from './api.js';

export async function submitResponses(surveyId, answers) {
  const { data } = await api.post(`/api/v1/surveys/${surveyId}/responses`, {
    answers,
  });
  return data;
}
