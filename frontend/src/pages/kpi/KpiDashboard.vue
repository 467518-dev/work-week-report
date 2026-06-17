<template>
  <div class="page-card">
    <h3 style="margin-bottom:20px">KPI 考核看板</h3>
    <el-form inline>
      <el-form-item label="年份"><el-select v-model="year" style="width:120px"><el-option label="2026" :value="2026" /></el-select></el-form-item>
      <el-form-item label="月份"><el-select v-model="month" style="width:120px"><el-option v-for="m in 12" :key="m" :label="m+'月'" :value="m" /></el-select></el-form-item>
      <el-form-item>
        <el-button type="primary" @click="loadData">查询</el-button>
        <el-button type="success" :loading="calcLoading" @click="calculate">计算 KPI 分数</el-button>
      </el-form-item>
    </el-form>

    <el-row :gutter="20" style="margin-bottom:20px">
      <el-col :span="6" v-for="item in kpiData" :key="item.kpi_id">
        <el-card shadow="hover">
          <div class="kpi-card">
            <div class="kpi-name">{{ item.kpi_name }}</div>
            <div class="kpi-value">{{ item.actual ?? '-' }} <small>{{ item.unit }}</small></div>
            <div class="kpi-score">得分：<span :style="{color: item.score >= 80 ? '#67c23a' : '#f56c6c'}">{{ item.score ?? '-' }}</span></div>
            <div class="kpi-target">目标：{{ item.target }}{{ item.unit }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-table :data="kpiData" border>
      <el-table-column prop="kpi_name" label="KPI 指标" width="250" />
      <el-table-column prop="target" label="目标值" width="80" />
      <el-table-column label="实际值" width="100">
        <template #default="{ row }">
          <el-input v-model="row._editingActual" size="small" placeholder="输入实际值" clearable @keyup.enter="handleSaveScore(row)" />
        </template>
      </el-table-column>
      <el-table-column prop="score" label="得分" width="80">
        <template #default="{ row }">
          <el-tag :type="(row.score||0)>=80?'success':'danger'" size="small">{{ row.score ?? '-' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="weight_score" label="权重得分" width="80" />
      <el-table-column prop="unit" label="单位" width="60" />
      <el-table-column prop="frequency" label="频率" width="80" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">{{ row.status === 'calculated' ? '已计算' : '待计算' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="70" fixed="right">
        <template #default="{ row }">
          <el-button size="small" type="primary" link :loading="row._saving" @click="handleSaveScore(row)">保存</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getKpiDefinitions, getKpiScores, calculateKpi, updateKpiScore } from '@/api/kpi'
import { ElMessage } from 'element-plus'

const year = ref(2026)
const month = ref(new Date().getMonth() + 1)
const kpiData = ref([])
const calcLoading = ref(false)

const loadData = async () => {
  const defs = await getKpiDefinitions()
  const scores = await getKpiScores({ year: year.value, month: month.value })
  const scoreMap = {}
  scores.forEach(s => { scoreMap[s.kpi_id] = s })
  kpiData.value = defs.map(k => ({
    kpi_id: k.id, kpi_name: k.name, target: k.target_value, unit: k.unit,
    frequency: k.frequency,
    actual: scoreMap[k.id]?.actual_result,
    score: scoreMap[k.id]?.score,
    weight_score: scoreMap[k.id]?.weight_score,
    status: scoreMap[k.id] ? 'calculated' : 'pending',
    _editingActual: scoreMap[k.id]?.actual_result ?? null,
    _saving: false
  }))
}

const handleSaveScore = async (row) => {
  if (row._editingActual === '' || row._editingActual === null || row._editingActual === undefined) {
    ElMessage.warning('请输入实际值')
    return
  }
  row._saving = true
  try {
    const res = await updateKpiScore({
      kpi_id: row.kpi_id,
      year: year.value,
      month: month.value,
      actual_result: Number(row._editingActual)
    })
    row.actual = res.actual_result
    row.score = res.score
    row.weight_score = res.weight_score
    row.status = 'calculated'
    ElMessage.success(`${row.kpi_name} 保存成功`)
  } finally {
    row._saving = false
  }
}

const calculate = async () => {
  calcLoading.value = true
  try {
    await calculateKpi(year.value, month.value)
    ElMessage.success('KPI 分数计算完成')
    await loadData()
  } finally { calcLoading.value = false }
}

onMounted(loadData)
</script>

<style scoped>
.kpi-card { text-align: center; padding: 10px 0; }
.kpi-name { font-size: 13px; color: #666; margin-bottom: 8px; }
.kpi-value { font-size: 28px; font-weight: bold; color: #303133; }
.kpi-value small { font-size: 14px; color: #909399; }
.kpi-score { font-size: 14px; margin-top: 5px; }
.kpi-target { font-size: 12px; color: #909399; margin-top: 3px; }
</style>
