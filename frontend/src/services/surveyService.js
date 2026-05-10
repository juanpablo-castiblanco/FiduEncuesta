/**
 * Encuestas: llama exclusivamente a endpoints REST `/api/v1/surveys` (sin lógica duplicada).
 */
import { api } from './api.js';

const BASE = '/api/v1/surveys';

export async function listSurveys(params = {}) {
  const { data } = await api.get(BASE, { params: { skip: 0, limit: 100, ...params } });
  return data;
}

export async function getSurvey(id) {
  const { data } = await api.get(`${BASE}/${id}`);
  return data;
}

/** Vista compuesta survey + preguntas + opciones (backend arma DTO con servicios existentes). */
export async function getSurveyDetail(id) {
  const { data } = await api.get(`${BASE}/${id}/detail`);
  return data;
}

export async function createSurvey(body) {
  const { data } = await api.post(BASE, body);
  return data;
}

export async function updateSurvey(id, body) {
  const { data } = await api.put(`${BASE}/${id}`, body);
  return data;
}

export async function deleteSurvey(id) {
  await api.delete(`${BASE}/${id}`);
}
