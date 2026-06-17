<template>
  <div class="app-container">
    <div class="sidebar">
      <div class="sidebar-header">📋 研发小组复盘与计划</div>
      <div class="sidebar-menu">
        <el-menu :default-active="activeMenu" background-color="#304156" text-color="#bfcbd9"
                 active-text-color="#409eff" router @select="handleSelect">
          <el-menu-item index="/workspace/fill">
            <el-icon><Document /></el-icon><span>研发小组复盘与计划</span>
          </el-menu-item>
          <el-menu-item index="/workspace/history">
            <el-icon><Clock /></el-icon><span>历史周报</span>
          </el-menu-item>
          <el-menu-item index="/projects">
            <el-icon><Folder /></el-icon><span>项目管理</span>
          </el-menu-item>
          <el-menu-item index="/projects/status">
            <el-icon><DataAnalysis /></el-icon><span>项目状态</span>
          </el-menu-item>
          <el-menu-item index="/kpi">
            <el-icon><TrendCharts /></el-icon><span>KPI 看板</span>
          </el-menu-item>
          <el-menu-item index="/dashboard">
            <el-icon><DataBoard /></el-icon><span>数据仪表盘</span>
          </el-menu-item>
          <el-menu-item index="/monthly">
            <el-icon><Calendar /></el-icon><span>月汇总</span>
          </el-menu-item>
          <el-sub-menu index="/admin" v-if="authStore.isAdmin">
            <template #title><el-icon><Setting /></el-icon><span>系统管理</span></template>
            <el-menu-item index="/admin/users">用户管理</el-menu-item>
            <el-menu-item index="/admin/groups">小组管理</el-menu-item>
            <el-menu-item index="/admin/company-tasks">公司任务</el-menu-item>
            <el-menu-item index="/admin/reports">全部周报</el-menu-item>
            <el-menu-item index="/admin/export">导出管理</el-menu-item>
          </el-sub-menu>
        </el-menu>
      </div>
    </div>
    <div class="main-area">
      <div class="navbar">
        <div class="navbar-title">{{ pageTitle }}</div>
        <div class="navbar-right">
          <el-dropdown @command="handleCommand">
            <span class="user-info">
              {{ authStore.userName }}
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="settings">个人设置</el-dropdown-item>
                <el-dropdown-item command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
      <div class="content">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const activeMenu = computed(() => route.path)

const pageTitle = computed(() => {
  const map = {
    '/workspace/fill': '研发小组复盘与计划',
    '/workspace/history': '历史周报',
    '/admin/users': '用户管理',
    '/admin/groups': '小组管理',
    '/admin/company-tasks': '公司任务分配',
    '/admin/reports': '全部周报',
    '/admin/export': '导出管理',
    '/projects': '项目管理',
    '/projects/status': '项目状态填写',
    '/kpi': 'KPI 看板',
    '/dashboard': '数据仪表盘',
    '/monthly': '月汇总',
    '/settings': '个人设置',
  }
  return map[route.path] || '研发小组复盘与计划'
})

const handleCommand = (cmd) => {
  if (cmd === 'logout') {
    authStore.logout()
    router.push('/login')
  } else if (cmd === 'settings') {
    router.push('/settings')
  }
}
</script>

<style scoped>
.navbar-title { font-size: 16px; font-weight: 600; color: #333; }
.user-info { cursor: pointer; display: flex; align-items: center; gap: 4px; color: #666; }
.user-info:hover { color: #409eff; }
</style>
