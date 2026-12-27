import api from './api';

export const matchingService = {
  getDashboard: () => api.get('/api/matching/dashboard').then((r) => r.data),
  listJobs: () => api.get('/api/jobs').then((r) => r.data),
  createJob: (payload) => api.post('/api/jobs', payload).then((r) => r.data),
  deleteJob: (id) => api.delete(`/api/jobs/${id}`).then((r) => r.data),
  analyzeMatch: (resume_id, job_id) => api.post('/api/matching/analyze', { resume_id: Number(resume_id), job_id: Number(job_id) }).then((r) => r.data),
  quickAnalyze: (payload) => api.post('/api/matching/quick-analyze', payload).then((r) => r.data),
  listResults: () => api.get('/api/matching/results').then((r) => r.data),
  deleteResult: (id) => api.delete(`/api/matching/results/${id}`).then((r) => r.data),
};
