import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: { 'Content-Type': 'application/json' },
});

// ─── Projects ────────────────────────────────────────────────────────────────
export const getProjects = () => api.get('/api/projects');
export const getProject = (id) => api.get(`/api/projects/${id}`);
export const createProject = (data) => api.post('/api/projects', data);
export const updateProject = (id, data) => api.put(`/api/projects/${id}`, data);
export const deleteProject = (id) => api.delete(`/api/projects/${id}`);
export const getDashboardStats = () => api.get('/api/dashboard/stats');

// ─── Documents ───────────────────────────────────────────────────────────────
export const getDocuments = (projectId) => api.get(`/api/projects/${projectId}/documents`);
export const getDocument = (docId) => api.get(`/api/documents/${docId}`);
export const deleteDocument = (docId) => api.delete(`/api/documents/${docId}`);

export const uploadDocument = (projectId, file, reportingWeek) => {
  const formData = new FormData();
  formData.append('file', file);
  if (reportingWeek) formData.append('reporting_week', reportingWeek);
  return api.post(`/api/projects/${projectId}/documents`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
};

// ─── Updates ─────────────────────────────────────────────────────────────────
export const getProjectUpdates = (projectId, reportingWeek) =>
  api.get(`/api/projects/${projectId}/updates`, {
    params: reportingWeek ? { reporting_week: reportingWeek } : {},
  });

export const getProjectChanges = (projectId, currentWeek) =>
  api.get(`/api/projects/${projectId}/changes`, {
    params: currentWeek ? { current_week: currentWeek } : {},
  });

// ─── Digests ─────────────────────────────────────────────────────────────────
export const getDigests = (projectId) => api.get(`/api/projects/${projectId}/digests`);
export const getDigest = (projectId, digestId) => api.get(`/api/projects/${projectId}/digests/${digestId}`);

export const generateDigest = (projectId, data) =>
  api.post(`/api/projects/${projectId}/digests/generate`, data);

export const compareDigests = (projectId, digestIdA, digestIdB) =>
  api.post(`/api/projects/${projectId}/digests/compare`, {
    digest_id_a: digestIdA,
    digest_id_b: digestIdB,
  });

export const getDigestDownloadUrl = (digestId) =>
  `${API_URL}/api/digests/${digestId}/download`;

export default api;
