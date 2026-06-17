import request from './request'

export const uploadFile = (formData) => request.post('/attachments/upload', formData, {
  headers: { 'Content-Type': 'multipart/form-data' }
})
export const listAttachments = (params) => request.get('/attachments', { params })
export const deleteAttachment = (id) => request.delete(`/attachments/${id}`)
export const downloadAttachment = (id) => `/api/v1/attachments/${id}/download`
