<template>
  <div class="page-card">
    <h3 style="margin-bottom:20px">月汇总</h3>
    <el-form inline>
      <el-form-item label="年份"><el-select v-model="year" style="width:120px"><el-option label="2026" :value="2026" /></el-select></el-form-item>
      <el-form-item label="月份"><el-select v-model="month" style="width:120px"><el-option v-for="m in 12" :key="m" :label="m+'月'" :value="m" /></el-select></el-form-item>
      <el-form-item><el-button type="primary" @click="loadData">查询</el-button></el-form-item>
    </el-form>

    <el-card v-if="monthlyData" shadow="hover" style="margin-bottom:20px">
      <el-descriptions :column="3" border>
        <el-descriptions-item label="年份">{{ monthlyData.year }}</el-descriptions-item>
        <el-descriptions-item label="月份">{{ monthlyData.month }}月</el-descriptions-item>
        <el-descriptions-item label="包含周次">{{ monthlyData.weeks?.join(', ') }}</el-descriptions-item>
        <el-descriptions-item label="平均完成率">{{ monthlyData.avg_completion_rate }}%</el-descriptions-item>
        <el-descriptions-item label="KPI 权重总分">{{ monthlyData.total_kpi_weight_score }}</el-descriptions-item>
        <el-descriptions-item label="KPI 指标数">{{ monthlyData.kpi_count }}</el-descriptions-item>
      </el-descriptions>
    </el-card>

    <el-table v-if="monthlyData?.groups" :data="monthlyData.groups" border>
      <el-table-column prop="group_name" label="小组" width="150" />
      <el-table-column prop="total_items" label="总任务数" width="100" />
      <el-table-column prop="completed_items" label="已完成" width="100" />
      <el-table-column label="完成率" width="100">
        <template #default="{ row }">
          <el-progress :percentage="row.completion_rate" :stroke-width="16" />
        </template>
      </el-table-column>
      <el-table-column prop="report_count" label="周报提交次数" width="120" />
    </el-table>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { getMonthlySummary } from '@/api/monthly'

const year = ref(2026)
const month = ref(new Date().getMonth())
const monthlyData = ref(null)
if (month.value === 0) month.value = 12

const loadData = async () => {
  monthlyData.value = await getMonthlySummary(year.value, month.value)
}

loadData()
</script>
