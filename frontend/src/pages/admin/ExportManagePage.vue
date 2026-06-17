<template>
  <div class="page-card">
    <h3 style="margin-bottom:20px">导出管理</h3>
    <el-card shadow="never" style="margin-bottom:20px">
      <el-form inline>
        <el-form-item label="年份"><el-select v-model="year" style="width:120px"><el-option label="2026" :value="2026" /></el-select></el-form-item>
        <el-form-item label="周次"><el-select v-model="weekNumber" style="width:120px"><el-option v-for="w in 53" :key="w" :label="'第'+w+'周'" :value="w" /></el-select></el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="xlLoading" @click="exportXl">导出 Excel</el-button>
          <el-button type="success" :loading="pptLoading" @click="handleExportPpt" style="margin-left:10px">导出 PPT</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <h4 style="margin-bottom:10px">导出历史</h4>
    <el-table :data="history" border>
      <el-table-column label="类型" width="80">
        <template #default="{ row }">{{ {excel:'Excel',ppt:'PPT'}[row.export_type] }}</template>
      </el-table-column>
      <el-table-column prop="year" label="年份" width="80" />
      <el-table-column prop="week_number" label="周次" width="80" />
      <el-table-column label="生成时间" width="180">
        <template #default="{ row }">{{ row.created_at?.slice(0,16) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="100">
        <template #default="{ row }">
          <el-button size="small" link @click="downloadFile(row)">下载</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { exportExcel, exportPpt, getExportHistory } from '@/api/export'
import { ElMessage } from 'element-plus'

const year = ref(2026)
const weekNumber = ref(25)
const xlLoading = ref(false)
const pptLoading = ref(false)
const history = ref([])

onMounted(async () => { history.value = await getExportHistory() })

const exportXl = async () => {
  xlLoading.value = true
  try {
    const res = await exportExcel({ year: year.value, week_number: weekNumber.value })
    ElMessage.success('Excel 生成成功')
    history.value = await getExportHistory()
    window.open(`/exports/excel/周报${year.value}-${String(weekNumber.value).padStart(2,'0')}.xlsx`, '_blank')
  } finally { xlLoading.value = false }
}

const handleExportPpt = async () => {
  pptLoading.value = true
  try {
    const res = await exportPpt({ year: year.value, week_number: weekNumber.value })
    ElMessage.success('PPT 生成成功')
    history.value = await getExportHistory()
    window.open(`/exports/ppt/项目状态报告_${year.value}_W${String(weekNumber.value).padStart(2,'0')}.pptx`, '_blank')
  } finally { pptLoading.value = false }
}

const downloadFile = (row) => {
  if (row.file_path) window.open(`/${row.file_path.replace(/^.*?exports\//, 'exports/')}`, '_blank')
}
</script>
