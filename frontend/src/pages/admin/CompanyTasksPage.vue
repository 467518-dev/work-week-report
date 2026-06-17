<template>
  <div class="page-card">
    <div style="display:flex;justify-content:space-between;margin-bottom:15px">
      <h3>公司任务分配</h3>
      <div>
        <el-select v-model="filterYear" style="width:100px;margin-right:10px">
          <el-option label="2026" :value="2026" />
        </el-select>
        <el-button type="primary" @click="showForm=true">添加任务</el-button>
      </div>
    </div>
    <el-table :data="tasks" border stripe>
      <el-table-column prop="strategy_level" label="战略层面" width="120" />
      <el-table-column prop="strategy_map" label="战略地图" width="150" show-overflow-tooltip />
      <el-table-column prop="strategy_code" label="策略编号" width="100" />
      <el-table-column prop="company_action" label="公司行动计划" width="200" show-overflow-tooltip />
      <el-table-column prop="dept_action" label="部门行动计划" width="200" show-overflow-tooltip />
      <el-table-column prop="responsible_person" label="负责人" width="80" />
      <el-table-column prop="group_name" label="所属组" width="100" />
      <el-table-column label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.status==='completed'?'success':row.status==='in_progress'?'warning':'info'" size="small">
            {{ {pending:'待开始',in_progress:'进行中',completed:'已完成'}[row.status] }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button size="small" link @click="editTask(row)">编辑</el-button>
          <el-button size="small" link type="danger" @click="delTask(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showForm" :title="editing?'编辑任务':'添加任务'" width="600px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="战略层面"><el-input v-model="form.strategy_level" /></el-form-item>
        <el-form-item label="战略地图"><el-input v-model="form.strategy_map" type="textarea" /></el-form-item>
        <el-form-item label="策略编号"><el-input v-model="form.strategy_code" /></el-form-item>
        <el-form-item label="公司行动计划"><el-input v-model="form.company_action" type="textarea" /></el-form-item>
        <el-form-item label="部门行动计划"><el-input v-model="form.dept_action" type="textarea" /></el-form-item>
        <el-form-item label="负责人"><el-input v-model="form.responsible_person" /></el-form-item>
        <el-form-item label="所属组">
          <el-select v-model="form.group_id" clearable style="width:100%">
            <el-option v-for="g in groups" :key="g.id" :label="g.name" :value="g.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="form.status">
            <el-option label="待开始" value="pending" />
            <el-option label="进行中" value="in_progress" />
            <el-option label="已完成" value="completed" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showForm=false">取消</el-button>
        <el-button type="primary" @click="saveTask">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { listCompanyTasks, createCompanyTask, updateCompanyTask, deleteCompanyTask } from '@/api/company_tasks'
import { listGroups } from '@/api/groups'
import { ElMessage } from 'element-plus'

const tasks = ref([])
const groups = ref([])
const showForm = ref(false)
const editing = ref(false)
const filterYear = ref(2026)
const form = ref({ year: 2026, strategy_level: '', strategy_map: '', strategy_code: '',
  company_action: '', dept_action: '', responsible_person: '', group_id: null, status: 'pending' })

const loadTasks = async () => {
  tasks.value = await listCompanyTasks({ year: filterYear.value })
}

onMounted(async () => {
  groups.value = await listGroups()
  await loadTasks()
})

const editTask = (row) => {
  editing.value = true; form.value = { ...row }; showForm.value = true
}

const saveTask = async () => {
  form.value.year = filterYear.value
  if (editing.value) await updateCompanyTask(form.value.id, form.value)
  else await createCompanyTask(form.value)
  ElMessage.success('保存成功'); showForm.value = false
  await loadTasks()
}

const delTask = async (id) => {
  await deleteCompanyTask(id)
  ElMessage.success('删除成功'); await loadTasks()
}
</script>
