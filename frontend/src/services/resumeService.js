import api from './api';

export const resumeService = {
  uploadResume(file, title = '', autoAddSkills = true) {
    const fd = new FormData();
    fd.append('file', file);
    if (title.trim()) fd.append('title', title.trim());
    fd.append('auto_add_skills', String(autoAddSkills));
    return api.post('/api/resumes/upload', fd, { headers: { 'Content-Type': 'multipart/form-data' } }).then((r) => r.data);
  },
  listResumes: () => api.get('/api/resumes').then((r) => r.data),
  updateResume: (id, payload) => api.put(`/api/resumes/${id}`, payload).then((r) => r.data),
  deleteResume: (id) => api.delete(`/api/resumes/${id}`).then((r) => r.data),
  listSkills: () => api.get('/api/skills').then((r) => r.data),
  addSkill: (payload) => api.post('/api/skills', payload).then((r) => r.data),
  updateSkill: (id, payload) => api.put(`/api/skills/${id}`, payload).then((r) => r.data),
  deleteSkill: (id) => api.delete(`/api/skills/${id}`).then((r) => r.data),
  listExperiences: () => api.get('/api/experiences').then((r) => r.data),
  addExperience: (payload) => api.post('/api/experiences', payload).then((r) => r.data),
  updateExperience: (id, payload) => api.put(`/api/experiences/${id}`, payload).then((r) => r.data),
  deleteExperience: (id) => api.delete(`/api/experiences/${id}`).then((r) => r.data),
};
