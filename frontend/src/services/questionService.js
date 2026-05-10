/**
 * Preguntas y opciones: mapea 1:1 los endpoints añadidos en FastAPI sobre QuestionService.
 */
import { api } from './api.js';

const root = (surveyId) => `/api/v1/surveys/${surveyId}/questions`;

export async function listQuestions(surveyId) {
  const { data } = await api.get(root(surveyId));
  return data;
}

export async function createQuestion(surveyId, body) {
  const { data } = await api.post(root(surveyId), body);
  return data;
}

export async function updateQuestion(surveyId, questionId, body) {
  const { data } = await api.put(`${root(surveyId)}/${questionId}`, body);
  return data;
}

export async function deleteQuestion(surveyId, questionId) {
  await api.delete(`${root(surveyId)}/${questionId}`);
}

const optRoot = (surveyId, questionId) =>
  `/api/v1/surveys/${surveyId}/questions/${questionId}/options`;

export async function listOptions(surveyId, questionId) {
  const { data } = await api.get(optRoot(surveyId, questionId));
  return data;
}

export async function createOption(surveyId, questionId, body) {
  const { data } = await api.post(optRoot(surveyId, questionId), body);
  return data;
}

export async function updateOption(surveyId, questionId, optionId, body) {
  const { data } = await api.put(`${optRoot(surveyId, questionId)}/${optionId}`, body);
  return data;
}

export async function deleteOption(surveyId, questionId, optionId) {
  await api.delete(`${optRoot(surveyId, questionId)}/${optionId}`);
}
