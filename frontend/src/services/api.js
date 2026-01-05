/**
 * API client for communicating with backend.
 *
 * This is the ONLY place that knows about the backend API.
 * Components use this client without knowing backend implementation details.
 */

import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Search emails
 */
export const searchEmails = async (query, filters = null, topK = 10) => {
  const response = await api.post('/search', {
    query,
    filters,
    top_k: topK,
  });
  return response.data;
};

/**
 * Chat with email assistant
 */
export const chat = async (message, history = [], filters = null, topK = 10) => {
  const response = await api.post('/chat', {
    message,
    history,
    filters,
    top_k: topK,
  });
  return response.data;
};

/**
 * Get full email by ID
 */
export const getEmailById = async (emailId) => {
  const response = await api.get(`/email/${emailId}`);
  return response.data.email;
};

/**
 * Health check
 */
export const healthCheck = async () => {
  const response = await api.get('/health');
  return response.data;
};

export default api;
