<template>
  <div class="page-card">
    <div style="display:flex;justify-content:space-between;margin-bottom:15px">
      <h3>用户管理</h3>
      <el-button type="primary" @click="showDialog=true">添加用户</el-button>
    </div>
    <el-table :data="users" border stripe>
      <el-table-column prop="username" label="用户名" width="120" />
      <el-table-column prop="display_name" label="显示名" width="120" />
      <el-table-column prop="role" label="角色" width="120">
        <template #default="{ row }">{{ {admin:'管理员',group_leader:'组长',project_manager:'项目经理'}[row.role] }}</template>
      </el-table-column>
      <el-table-column label="所属组" width="120">
        <template #default="{ row }">{{ getGroupName(row.group_id) }}</template>
      </el-table-column>
      <el-table-column prop="is_active" label="状态" width="80">
        <template #default="{ row }">{{ row.is_active ? '启用' : '禁用' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="150">
        <template #default="{ row }">
          <el-button size="small" link @click="editUser(row)">编辑</el-button>
          <el-button size="small" link type="danger" @click="delUser(row.id)">禁用</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showDialog" :title="editing?'编辑用户':'添加用户'" width="400px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="用户名"><el-input v-model="form.username" /></el-form-item>
        <el-form-item label="密码"><el-input v-model="form.password" type="password" /></el-form-item>
        <el-form-item label="显示名"><el-input v-model="form.display_name" /></el-form-item>
        <el-form-item label="角色">
          <el-select v-model="form.role">
            <el-option value="group_leader" label="组长" />
            <el-option value="project_manager" label="项目经理" />
            <el-option value="admin" label="管理员" />
          </el-select>
        </el-form-item>
        <el-form-item label="所属组">
          <el-select v-model="form.group_id" clearable>
            <el-option v-for="g in groups" :key="g.id" :label="g.name" :value="g.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDialog=false">取消</el-button>
        <el-button type="primary" @click="saveUser">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { listUsers, createUser, updateUser, deleteUser } from '@/api/users'
import { listGroups } from '@/api/groups'
import { ElMessage } from 'element-plus'

const users = ref([])
const groups = ref([])
const showDialog = ref(false)
const editing = ref(false)
const form = ref({ username: '', password: '', display_name: '', role: 'group_leader', group_id: null })

const getGroupName = (id) => groups.value.find(g => g.id === id)?.name || '-'

const loadUsers = async () => {
  const res = await listUsers()
  users.value = res.items || res
}

onMounted(async () => {
  await loadUsers()
  groups.value = await listGroups()
})

const editUser = (row) => {
  editing.value = true
  form.value = { ...row, password: '' }
  showDialog.value = true
}

const saveUser = async () => {
  if (editing.value) {
    await updateUser(form.value.id, form.value)
  } else {
    await createUser(form.value)
  }
  ElMessage.success('保存成功')
  showDialog.value = false
  await loadUsers()
}

const delUser = async (id) => {
  await deleteUser(id)
  ElMessage.success('已禁用')
  await loadUsers()
}
</script>
