import request from './request'

export const listReports = (params) => request.get('/weekly-reports', { params })
export const getCurrentWeek = () => request.get('/weekly-reports/current')
export const createReport = (group_id, year, week_number) =>
  request.post('/weekly-reports', { group_id, year, week_number })
export const getReport = (id) => request.get(`/weekly-reports/${id}`)
export const saveItems = (report_id, items) => request.put(`/weekly-reports/${report_id}/items`, items)
export const submitReport = (report_id) => request.post(`/weekly-reports/${report_id}/submit`)
export const approveReport = (report_id) => request.post(`/weekly-reports/${report_id}/approve`)
