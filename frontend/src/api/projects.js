import request from './request'
export const listProjects = () => request.get('/projects')
export const createProject = (data) => request.post('/projects', data)
export const updateProject = (id, data) => request.put(`/projects/${id}`, data)
export const batchImportProjects = (data) => request.post('/projects/batch-import', data)
export const importProjectsExcel = (formData) => request.post('/projects/import-excel', formData, {
  headers: { 'Content-Type': 'multipart/form-data' }
})
export const listStatusReports = (params) => request.get('/projects/status-reports', { params })
export const createStatusReport = (project_id, data) => request.post(`/projects/${project_id}/status-reports`, data)
export const updateStatusReport = (id, data) => request.put(`/projects/status-reports/${id}`, data)
