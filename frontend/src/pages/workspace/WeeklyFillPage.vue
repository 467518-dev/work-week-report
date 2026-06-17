<template>
  <div class="page-card">
    <div class="page-header">
      <h3>研发小组复盘与计划</h3>
      <div class="header-actions">
        <el-select v-model="year" style="width:120px;margin-right:10px">
          <el-option v-for="y in yearOptions" :key="y" :label="String(y)" :value="y" />
        </el-select>
        <el-select v-model="weekNumber" style="width:120px;margin-right:10px">
          <el-option v-for="w in 53" :key="w" :label="'第'+w+'周'" :value="w" />
        </el-select>
        <el-select v-if="authStore.isAdmin" v-model="currentGroupId" style="width:150px;margin-right:10px">
          <el-option v-for="g in groups" :key="g.id" :label="g.name" :value="g.id" />
        </el-select>
        <el-button type="primary" @click="loadReport">加载 / 创建</el-button>
      </div>
    </div>

    <el-alert v-if="report && report.status !== 'draft'" :title="statusText" :type="report.status==='approved'?'success':'warning'" show-icon style="margin-bottom:15px">
      <template #default>
        <span style="font-size:13px">已提交的周报不可修改，可在 <a href="/workspace/history" style="color:#409eff">历史周报</a> 中查看</span>
      </template>
    </el-alert>

    <el-table v-if="report" :data="displayItems" :span-method="spanMethod" :row-class-name="rowClassName" border style="width:100%" max-height="600">
      <el-table-column label="编号" width="60">
        <template #default="{ row }">
          <div v-if="isDivider(row)" class="divider-wrapper">
            <span class="divider-label left">{{ prevWeekLabel }}完成工作</span>
            <span class="divider-line"></span>
            <span class="divider-label right">{{ currentWeekLabel }}工作计划</span>
          </div>
          <span v-else>{{ itemNumber(row) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="归属" width="100">
        <template #default="{ row }">
          <el-tag v-if="!isDivider(row)" size="small" :type="row.category === 'this_week' ? 'primary' : 'success'">{{ row.category === 'this_week' ? currentWeekLabel : prevWeekLabel }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="重点任务" min-width="200">
        <template #default="{ row }">
          <el-input v-if="!isDivider(row)" v-model="row.task_name" size="small" placeholder="请输入任务名称" :disabled="report.status !== 'draft'" />
        </template>
      </el-table-column>
      <el-table-column label="行动计划" min-width="250">
        <template #default="{ row }">
          <el-input v-if="!isDivider(row)" v-model="row.action_plan" size="small" type="textarea" :rows="1" placeholder="谁,什么时间,完成什么事" :disabled="report.status !== 'draft'" />
        </template>
      </el-table-column>
      <el-table-column label="责任人" width="100">
        <template #default="{ row }">
          <el-input v-if="!isDivider(row)" v-model="row.responsible_person" size="small" />
        </template>
      </el-table-column>
      <el-table-column label="完成状态" width="120">
        <template #default="{ row }">
          <el-select v-if="!isDivider(row)" v-model="row.completion_status" size="small" :disabled="report.status !== 'draft'">
            <el-option label="待开始" value="pending" />
            <el-option label="进行中" value="in_progress" />
            <el-option label="已完成" value="completed" />
            <el-option label="未开展" value="not_started" />
          </el-select>
        </template>
      </el-table-column>
      <el-table-column label="自评分" width="80">
        <template #default="{ row }">
          <el-input-number v-if="!isDivider(row)" v-model="row.self_score" :min="0" :max="10" size="small" controls-position="right" :disabled="report.status !== 'draft'" />
        </template>
      </el-table-column>
      <el-table-column label="未完成原因" min-width="150">
        <template #default="{ row }">
          <el-input v-if="!isDivider(row)" v-model="row.incomplete_reason" size="small" placeholder="未完成说明" :disabled="report.status !== 'draft'" />
        </template>
      </el-table-column>
      <el-table-column label="操作" width="80" fixed="right">
        <template #default="{ row }">
          <el-button v-if="!isDivider(row) && report.status === 'draft'" type="danger" size="small" link @click="removeItem(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div v-if="report" style="margin-top: 15px; display: flex; gap: 10px; flex-wrap: wrap;">
      <el-button v-if="report.status === 'draft'" @click="addItem('this_week')"><el-icon><Plus /></el-icon> 添加{{ currentWeekLabel }}计划</el-button>
      <el-button v-if="report.status === 'draft'" @click="addItem('last_week')"><el-icon><Plus /></el-icon> 添加{{ prevWeekLabel }}完成</el-button>
      <el-button type="primary" :loading="saving" @click="handleSave" :disabled="report.status !== 'draft'">保存草稿</el-button>
      <el-button type="success" :loading="submitting" @click="handleSubmit" :disabled="report.status !== 'draft'">提交</el-button>
    </div>

    <el-empty v-if="!report" description="请先选择年份和周次，点击加载" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { listReports, createReport, getReport, saveItems, submitReport } from '@/api/weekly'
import { listGroups } from '@/api/groups'
import { ElMessage, ElMessageBox } from 'element-plus'

const authStore = useAuthStore()
const groups = ref([])

// Dynamic year options: current year +/- 1
const now = new Date()
const currentYear = now.getFullYear()
const yearOptions = [currentYear - 1, currentYear, currentYear + 1]
const year = ref(currentYear)

// Default to current ISO week
const getISOWeek = (d) => {
  const date = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()))
  const dayNum = date.getUTCDay() || 7
  date.setUTCDate(date.getUTCDate() + 4 - dayNum)
  const yearStart = new Date(Date.UTC(date.getUTCFullYear(), 0, 1))
  return Math.ceil((((date - yearStart) / 86400000) + 1) / 7)
}
const weekNumber = ref(getISOWeek(now))

const currentGroupId = ref(null)
const report = ref(null)
const items = ref([])
const saving = ref(false)
const submitting = ref(false)

const statusText = computed(() => {
  if (!report.value) return ''
  const map = { draft: '草稿', submitted: '已提交（待审批）', approved: '已审批通过' }
  return `当前状态：${map[report.value.status] || report.value.status}`
})

const currentWeekLabel = computed(() => `第${weekNumber.value}周`)
const prevWeekLabel = computed(() => weekNumber.value > 1 ? `第${weekNumber.value - 1}周` : '上周')

const loadGroups = async () => {
  groups.value = await listGroups()
  if (!authStore.isAdmin) {
    currentGroupId.value = authStore.userGroupId
  } else if (groups.value.length) {
    currentGroupId.value = groups.value[0].id
  }
}

const loadReport = async () => {
  if (!currentGroupId.value) { ElMessage.warning('请选择小组'); return }
  try {
    const existing = await listReports({
      group_id: currentGroupId.value,
      year: year.value,
      week_number: weekNumber.value
    })
    if (existing.length) {
      const r = existing[0]
      if (r.status !== 'draft') {
        report.value = { id: r.id, status: r.status, group_id: r.group_id, year: r.year, week_number: r.week_number, week_label: r.week_label }
        items.value = []
        ElMessage.warning(`该周周报已${r.status === 'submitted' ? '提交' : '审批通过'}，不可修改。请选择其他周次`)
        return
      }
      const detail = await getReport(r.id)
      report.value = detail
      items.value = detail.items || []
    } else {
      const created = await createReport(currentGroupId.value, year.value, weekNumber.value)
      const detail = await getReport(created.id)
      report.value = detail
      items.value = detail.items || []
      if (created.imported_count > 0) {
        ElMessage.success(`已从${prevWeekLabel.value}导入 ${created.imported_count} 项任务，请更新完成状态`)
      }
    }
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '加载失败')
  }
}

const addItem = (category) => {
  items.value.push({ category, task_name: '', action_plan: '', responsible_person: authStore.userName,
    completion_status: 'pending', self_score: 0, incomplete_reason: '' })
}

const removeItem = (row) => {
  const idx = items.value.findIndex(i => i === row)
  if (idx !== -1) items.value.splice(idx, 1)
}

const displayItems = computed(() => {
  const lastWeek = items.value.filter(i => i.category === 'last_week')
  const thisWeek = items.value.filter(i => i.category === 'this_week')
  if (lastWeek.length && thisWeek.length) {
    return [...lastWeek, { _divider: true }, ...thisWeek]
  }
  return [...lastWeek, ...thisWeek]
})

const isDivider = (row) => row._divider === true

const itemNumber = (row) => {
  const sorted = displayItems.value.filter(i => !i._divider)
  return sorted.findIndex(i => i === row) + 1
}

const spanMethod = ({ row, columnIndex }) => {
  if (row._divider) {
    if (columnIndex === 0) return { rowspan: 1, colspan: 9 }
    return { rowspan: 0, colspan: 0 }
  }
}

const rowClassName = ({ row }) => row._divider ? 'divider-row' : ''

const handleSave = async () => {
  if (!report.value) return
  saving.value = true
  try {
    await saveItems(report.value.id, items.value)
    ElMessage.success('保存成功')
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '保存失败')
  } finally { saving.value = false }
}

const handleSubmit = async () => {
  if (!items.value.length) { ElMessage.warning('请先填写条目'); return }
  submitting.value = true
  try {
    await ElMessageBox.confirm('确认提交本周报？提交后不可修改', '确认')
    await saveItems(report.value.id, items.value)
    await submitReport(report.value.id)
    ElMessage.success('提交成功')
    report.value.status = 'submitted'
  } catch (e) {
    if (e !== 'cancel' && !e?.toString().includes('cancel')) {
      ElMessage.error(e?.response?.data?.detail || e?.message || '提交失败')
    }
  } finally {
    submitting.value = false
  }
}

onMounted(loadGroups)
</script>

<style scoped>
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-header h3 { margin: 0; }
.header-actions { display: flex; align-items: center; }
</style>

<style>
.divider-row td {
  padding: 0 !important;
  height: 40px;
  background: #f5f7fa;
}
.divider-wrapper {
  display: flex;
  align-items: center;
  width: 100%;
  height: 100%;
  padding: 0 12px;
  gap: 12px;
}
.divider-label {
  font-size: 13px;
  font-weight: 600;
  white-space: nowrap;
  color: #606266;
}
.divider-label.left { color: #67c23a; }
.divider-label.right { color: #409eff; }
.divider-line {
  flex: 1;
  height: 0;
  border-top: 2px dashed #dcdfe6;
}
</style>
