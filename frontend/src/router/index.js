import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  {
    path: '/login',
    component: () => import('@/layouts/AuthLayout.vue'),
    children: [{ path: '', component: () => import('@/pages/login/LoginPage.vue') }]
  },
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    meta: { requiresAuth: true },
    redirect: '/workspace',
    children: [
      { path: 'workspace', component: () => import('@/pages/workspace/WorkspacePage.vue'), redirect: '/workspace/fill' },
      { path: 'workspace/fill', component: () => import('@/pages/workspace/WeeklyFillPage.vue') },
      { path: 'workspace/history', component: () => import('@/pages/workspace/WeeklyHistoryPage.vue') },
      { path: 'admin/users', component: () => import('@/pages/admin/UserManagement.vue'), meta: { roles: ['admin'] } },
      { path: 'admin/groups', component: () => import('@/pages/admin/GroupManagement.vue'), meta: { roles: ['admin'] } },
      { path: 'admin/company-tasks', component: () => import('@/pages/admin/CompanyTasksPage.vue'), meta: { roles: ['admin'] } },
      { path: 'admin/reports', component: () => import('@/pages/admin/AllReportsPage.vue'), meta: { roles: ['admin'] } },
      { path: 'admin/export', component: () => import('@/pages/admin/ExportManagePage.vue'), meta: { roles: ['admin'] } },
      { path: 'projects', component: () => import('@/pages/projects/ProjectList.vue') },
      { path: 'projects/status', component: () => import('@/pages/projects/ProjectStatusFill.vue') },
      { path: 'kpi', component: () => import('@/pages/kpi/KpiDashboard.vue') },
      { path: 'dashboard', component: () => import('@/pages/dashboard/DashboardOverview.vue') },
      { path: 'monthly', component: () => import('@/pages/monthly/MonthlyList.vue') },
      { path: 'settings', component: () => import('@/pages/settings/ProfilePage.vue') },
    ]
  }
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  if (to.meta.requiresAuth && !token) return next('/login')
  if (to.path === '/login' && token) return next('/workspace')

  // Role-based route guard
  if (to.meta.roles && to.meta.roles.length > 0) {
    const user = JSON.parse(localStorage.getItem('user') || 'null')
    if (!user || !to.meta.roles.includes(user.role)) {
      return next('/workspace')
    }
  }

  next()
})

export default router
