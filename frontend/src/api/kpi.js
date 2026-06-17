import request from './request'
export const getKpiDefinitions = () => request.get('/kpi/definitions')
export const getKpiScores = (params) => request.get('/kpi/scores', { params })
export const calculateKpi = (year, month) => request.post('/kpi/calculate', null, { params: { year, month } })
export const updateKpiScore = (data) => request.put('/kpi/scores', data)
