import request from './request'
export const listCompanyTasks = (params) => request.get('/company-tasks', { params })
export const createCompanyTask = (data) => request.post('/company-tasks', data)
export const updateCompanyTask = (id, data) => request.put(`/company-tasks/${id}`, data)
export const updateTaskStatus = (id, status) => request.put(`/company-tasks/${id}/status`, null, { params: { status } })
export const deleteCompanyTask = (id) => request.delete(`/company-tasks/${id}`)
