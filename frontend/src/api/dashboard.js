import request from './request'
export const getDashboardSummary = (params) => request.get('/dashboard/summary', { params })
export const getKpiOverview = (params) => request.get('/dashboard/kpi-overview', { params })
export const getTrend = (params) => request.get('/dashboard/trend', { params })
export const getGroupDashboard = (params) => request.get('/dashboard/group', { params })
