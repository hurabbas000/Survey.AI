import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authApi = {
  login: (credentials: { email: string; password: string }) =>
    api.post('/auth/login', credentials),
  
  register: (userData: { email: string; password: string; name: string; role: string }) =>
    api.post('/auth/register', userData),
  
  getMe: () => api.get('/auth/me'),
  
  logout: () => api.post('/auth/logout'),
};

// Surveys API
export const surveysApi = {
  getSurveys: () => api.get('/surveys/'),
  
  getSurvey: (id: string) => api.get(`/surveys/${id}`),
  
  createSurvey: (survey: any) => api.post('/surveys/', survey),
  
  updateSurvey: (id: string, survey: any) => api.patch(`/surveys/${id}`, survey),
  
  activateSurvey: (id: string) => api.post(`/surveys/${id}/activate`),
};

// Responses API
export const responsesApi = {
  submitResponse: (surveyId: string, response: any) =>
    api.post(`/responses/surveys/${surveyId}/responses`, response),
  
  getResponses: (surveyId: string) =>
    api.get(`/responses/surveys/${surveyId}/responses`),
};

// AI API
export const aiApi = {
  generateQuestions: (goal: string, numQuestions: number = 5) =>
    api.post('/ai/generate-questions', null, {
      params: { goal, num_questions: numQuestions }
    }),
  
  analyzeSurvey: (surveyId: string) =>
    api.post(`/ai/surveys/${surveyId}/analyze`),
  
  getInsights: (surveyId: string) =>
    api.get(`/ai/surveys/${surveyId}/insights`),
};

export default api;
