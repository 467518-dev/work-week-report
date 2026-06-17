import { defineStore } from 'pinia'
import { login as loginApi, getMe } from '@/api/auth'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    user: JSON.parse(localStorage.getItem('user') || 'null'),
  }),
  getters: {
    isLoggedIn: (state) => !!state.token,
    isAdmin: (state) => state.user?.role === 'admin',
    isGroupLeader: (state) => state.user?.role === 'group_leader',
    isProjectManager: (state) => state.user?.role === 'project_manager',
    userName: (state) => state.user?.display_name || '',
    userGroupId: (state) => state.user?.group_id,
    userRole: (state) => state.user?.role || '',
  },
  actions: {
    async login(username, password) {
      const res = await loginApi(username, password)
      this.token = res.access_token
      this.user = res.user
      localStorage.setItem('token', res.access_token)
      localStorage.setItem('user', JSON.stringify(res.user))
    },
    logout() {
      this.token = ''
      this.user = null
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    },
  }
})
