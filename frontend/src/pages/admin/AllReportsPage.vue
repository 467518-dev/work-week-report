<template>
  <div class="page-card">
    <h3 style="margin-bottom:15px">全部周报</h3>
    <el-table :data="reports" border stripe>
      <el-table-column prop="group_name" label="小组" width="120" />
      <el-table-column prop="week_label" label="周次" width="80" />
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status==='approved'?'success':row.status==='submitted'?'warning':'info'" size="small">
            {{ {draft:'草稿',submitted:'已提交',approved:'已通过'}[row.status] }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="item_count" label="条目数" width="80" />
      <el-table-column label="操作" width="150">
        <template #default="{ row }">
          <el-button size="small" link @click="viewDetail(row.id)">查看</el-button>
          <el-button v-if="row.status==='submitted'" size="small" link type="success" @click="handleApprove(row.id)">审批通过</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { listReports, getReport, approveReport } from '@/api/weekly'
import { ElMessage } from 'element-plus'

const reports = ref([])

onMounted(async () => { reports.value = await listReports({}) })

const viewDetail = async (id) => {
  const detail = await getReport(id)
  ElMessage.info(`共 ${detail.items?.length || 0} 条任务`)
}

const handleApprove = async (id) => {
  await approveReport(id)
  ElMessage.success('已审批通过')
  reports.value = await listReports({})
}
</script>
