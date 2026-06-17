<template>
  <div class="page-card" style="max-width:500px">
    <h3 style="margin-bottom:20px">个人设置</h3>
    <el-form label-width="100px">
      <el-form-item label="用户名"><el-input :model-value="authStore.user?.username" disabled /></el-form-item>
      <el-form-item label="显示名"><el-input :model-value="authStore.userName" disabled /></el-form-item>
      <el-form-item label="角色"><el-input :model-value="roleName" disabled /></el-form-item>
      <el-divider />
      <el-form-item label="原密码"><el-input v-model="oldPwd" type="password" show-password /></el-form-item>
      <el-form-item label="新密码"><el-input v-model="newPwd" type="password" show-password /></el-form-item>
      <el-form-item>
        <el-button type="primary" @click="changePwd">修改密码</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { changePassword } from '@/api/auth'
import { ElMessage } from 'element-plus'

const authStore = useAuthStore()
const oldPwd = ref('')
const newPwd = ref('')
const roleName = computed(() => ({ admin: '管理员', group_leader: '组长', project_manager: '项目经理' })[authStore.user?.role] || '')

const changePwd = async () => {
  if (!oldPwd.value || !newPwd.value) { ElMessage.warning('请填写完整'); return }
  await changePassword(oldPwd.value, newPwd.value)
  ElMessage.success('密码修改成功')
  oldPwd.value = ''
  newPwd.value = ''
}
</script>
