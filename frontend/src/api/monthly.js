import request from './request'
export const getMonthlySummary = (year, month) => request.get('/monthly/summary', { params: { year, month } })
