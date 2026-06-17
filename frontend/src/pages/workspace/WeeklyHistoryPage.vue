<template>
  <div class="page-card">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:16px">
      <h3 style="margin:0">历史周报</h3>
    </div>

    <!-- 查询条件 -->
    <el-form :inline="true" style="margin-bottom:16px">
      <el-form-item label="年份">
        <el-select v-model="query.year" clearable placeholder="全部" style="width:110px">
          <el-option v-for="y in yearOptions" :key="y" :label="String(y)" :value="y" />
        </el-select>
      </el-form-item>
      <el-form-item label="周次">
        <el-select v-model="query.week_number" clearable filterable placeholder="全部" style="width:120px">
          <el-option v-for="w in 53" :key="w" :label="'第'+w+'周'" :value="w" />
        </el-select>
      </el-form-item>
      <el-form-item v-if="authStore.isAdmin" label="小组">
        <el-select v-model="query.group_id" clearable placeholder="全部" style="width:160px">
          <el-option v-for="g in groups" :key="g.id" :label="g.name" :value="g.id" />
        </el-select>
      </el-form-item>
      <el-form-item label="状态">
        <el-select v-model="query.status" clearable placeholder="全部" style="width:120px">
          <el-option label="草稿" value="draft" />
          <el-option label="已提交" value="submitted" />
          <el-option label="已通过" value="approved" />
        </el-select>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="handleSearch">查询</el-button>
        <el-button @click="handleReset">重置</el-button>
      </el-form-item>
    </el-form>

    <el-table :data="reports" border stripe v-loading="loading">
      <el-table-column prop="year" label="年份" width="80" />
      <el-table-column prop="week_label" label="周次" width="80" />
      <el-table-column prop="group_name" label="小组" width="150" />
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status==='approved'?'success':row.status==='submitted'?'warning':'info'" size="small">
            {{ {draft:'草稿',submitted:'已提交',approved:'已通过'}[row.status] || row.status }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="item_count" label="条目数" width="80" />
      <el-table-column label="提交时间" width="180">
        <template #default="{ row }">{{ row.submitted_at ? row.submitted_at.slice(0,16) : '-' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="100">
        <template #default="{ row }">
          <el-button type="primary" size="small" link @click="viewReport(row)">查看</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 周报详情弹窗 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="85%" top="5vh">
      <el-alert v-if="viewingReport" :title="statusText" :type="viewingReport.status==='approved'?'success':'warning'" show-icon style="margin-bottom:12px" />
      <el-table :data="detailItems" border size="small" max-height="500">
        <el-table-column label="编号" width="55">
          <template #default="{ $index }">{{ $index+1 }}</template>
        </el-table-column>
        <el-table-column label="归属" width="80">
          <template #default="{ row }">
            <el-tag size="small" :type="row.category==='this_week'?'primary':'success'">
              {{ row.category === 'this_week' ? curLabel : prevLabel }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="task_name" label="重点任务" min-width="180" />
        <el-table-column prop="action_plan" label="行动计划" min-width="200" show-overflow-tooltip />
        <el-table-column prop="output_doc" label="输出资料" width="120" show-overflow-tooltip />
        <el-table-column prop="responsible_person" label="责任人" width="80" />
        <el-table-column prop="weight" label="权重" width="60" />
        <el-table-column prop="self_score" label="自评" width="60" />
        <el-table-column label="完成状态" width="90">
          <template #default="{ row }">
            <el-tag size="small" :type="completionTagType(row.completion_status)">
              {{ {pending:'待开始',in_progress:'进行中',completed:'已完成',not_started:'未开展'}[row.completion_status] || row.completion_status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="incomplete_reason" label="未完成原因" min-width="150" show-overflow-tooltip />
        <el-table-column prop="remark" label="备注" width="120" show-overflow-tooltip />
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { listReports, getReport } from '@/api/weekly'
import { listGroups } from '@/api/groups'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
const reports = ref([])
const groups = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const detailItems = ref([])
const viewingReport = ref(null)

const now = new Date()
const currentYear = now.getFullYear()
const yearOptions = [currentYear - 1, currentYear, currentYear + 1]

const getISOWeek = (d) => {
  const date = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()))
  const dayNum = date.getUTCDay() || 7
  date.setUTCDate(date.getUTCDate() + 4 - dayNum)
  const yearStart = new Date(Date.UTC(date.getUTCFullYear(), 0, 1))
  return Math.ceil((((date - yearStart) / 86400000) + 1) / 7)
}

const query = ref({
  year: currentYear,
  week_number: null,
  group_id: authStore.isAdmin ? null : authStore.userGroupId,
  status: null,
})

const curLabel = computed(() => viewingReport.value ? `第${viewingReport.value.week_number}周` : '本周')
const prevLabel = computed(() => {
  if (!viewingReport.value) return '上周'
  const w = viewingReport.value.week_number
  return w > 1 ? `第${w - 1}周` : '上周'
})

const dialogTitle = computed(() => {
  if (!viewingReport.value) return '周报详情'
  return `${viewingReport.value.group_name} ${viewingReport.value.year}年${viewingReport.value.week_label}`
})

const statusText = computed(() => {
  if (!viewingReport.value) return ''
  const map = { draft: '草稿', submitted: '已提交（待审批）', approved: '已审批通过' }
  return `当前状态：${map[viewingReport.value.status] || viewingReport.value.status}`
})

const completionTagType = (s) => {
  const map = { completed: 'success', in_progress: '', pending: 'info', not_started: 'danger' }
  return map[s] || 'info'
}

onMounted(async () => {
  if (authStore.isAdmin) {
    groups.value = await listGroups()
  }
  await handleSearch()
})

const handleSearch = async () => {
  loading.value = true
  try {
    const params = {}
    if (query.value.year) params.year = query.value.year
    if (query.value.week_number) params.week_number = query.value.week_number
    if (query.value.group_id) params.group_id = query.value.group_id
    if (query.value.status) params.status = query.value.status
    reports.value = await listReports(params)
  } finally {
    loading.value = false
  }
}

const handleReset = () => {
  query.value = {
    year: currentYear,
    week_number: null,
    group_id: authStore.isAdmin ? null : authStore.userGroupId,
    status: null,
  }
  handleSearch()
}

const viewReport = async (row) => {
  const detail = await getReport(row.id)
  viewingReport.value = { ...row, items: detail.items }
  detailItems.value = detail.items || []
  dialogVisible.value = true
}
</script>
