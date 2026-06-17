import request from './request'
export const exportExcel = (params) => request.post('/export/excel', null, { params })
export const exportPpt = (params) => request.post('/export/ppt', null, { params })
export const getExportHistory = () => request.get('/export/history')
