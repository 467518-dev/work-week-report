<template>
  <div class="page-card">
    <h3 style="margin-bottom:20px">数据仪表盘</h3>

    <el-card shadow="never" style="margin-bottom:20px">
      <el-form inline>
        <el-form-item label="小组">
          <el-select v-model="groupId" style="width:160px" @change="loadGroupData">
            <el-option v-for="g in groups" :key="g.id" :label="g.name" :value="g.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="年份">
          <el-select v-model="year" style="width:100px">
            <el-option label="2026" :value="2026" />
          </el-select>
        </el-form-item>
        <el-form-item label="周次">
          <el-select v-model="weekNumber" style="width:100px">
            <el-option v-for="w in 53" :key="w" :label="'第'+w+'周'" :value="w" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadGroupData">查询</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <template v-if="groupData">
      <el-alert v-if="groupData.report_status === 'none'" title="该小组本周暂无周报数据" type="info" show-icon style="margin-bottom:20px" />
      <el-alert v-else :title="'周报状态：' + ({draft:'草稿',submitted:'已提交',approved:'已通过'}[groupData.report_status] || groupData.report_status)" :type="groupData.report_status==='approved'?'success':groupData.report_status==='submitted'?'warning':'info'" show-icon style="margin-bottom:20px" />

      <el-row :gutter="16" style="margin-bottom:20px">
        <el-col :span="4">
          <el-card shadow="hover" body-style="padding:15px">
            <div class="stat-card"><div class="stat-label">总任务数</div><div class="stat-value">{{ groupData.total_items }}</div></div>
          </el-card>
        </el-col>
        <el-col :span="4">
          <el-card shadow="hover" body-style="padding:15px">
            <div class="stat-card"><div class="stat-label">{{ currentWeekLabel }}计划</div><div class="stat-value" style="color:#409eff">{{ groupData.this_week_count }}</div></div>
          </el-card>
        </el-col>
        <el-col :span="4">
          <el-card shadow="hover" body-style="padding:15px">
            <div class="stat-card"><div class="stat-label">{{ prevWeekLabel }}完成</div><div class="stat-value" style="color:#67c23a">{{ groupData.last_week_count }}</div></div>
          </el-card>
        </el-col>
        <el-col :span="4">
          <el-card shadow="hover" body-style="padding:15px">
            <div class="stat-card"><div class="stat-label">完成率</div><div class="stat-value" style="color:#e6a23c">{{ groupData.completion_rate }}%</div></div>
          </el-card>
        </el-col>
        <el-col :span="4">
          <el-card shadow="hover" body-style="padding:15px">
            <div class="stat-card"><div class="stat-label">平均自评分</div><div class="stat-value" style="color:#909399">{{ groupData.avg_self_score }}</div></div>
          </el-card>
        </el-col>
        <el-col :span="4">
          <el-card shadow="hover" body-style="padding:15px">
            <div class="stat-card">
              <div class="stat-label">已完成</div>
              <div class="stat-value" style="color:#67c23a">{{ groupData.completed_count }}<small style="font-size:14px;color:#999">/{{ groupData.total_items }}</small></div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <el-row :gutter="20" style="margin-bottom:20px">
        <el-col :span="12">
          <el-card shadow="hover">
            <h4 style="margin-bottom:15px">任务状态分布（{{ groupData.group_name }}）</h4>
            <div style="margin-bottom:12px">
              <div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px">
                <span>✅ 已完成</span><span>{{ groupData.completed_count }} 项</span>
              </div>
              <el-progress :percentage="statusPct('completed')" color="#67c23a" :stroke-width="16" />
            </div>
            <div style="margin-bottom:12px">
              <div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px">
                <span>🔄 进行中</span><span>{{ groupData.in_progress_count }} 项</span>
              </div>
              <el-progress :percentage="statusPct('in_progress')" color="#409eff" :stroke-width="16" />
            </div>
            <div style="margin-bottom:12px">
              <div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px">
                <span>⏳ 待开始</span><span>{{ groupData.pending_count }} 项</span>
              </div>
              <el-progress :percentage="statusPct('pending')" color="#909399" :stroke-width="16" />
            </div>
            <div>
              <div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px">
                <span>⛔ 未开展</span><span>{{ groupData.not_started_count }} 项</span>
              </div>
              <el-progress :percentage="statusPct('not_started')" color="#f56c6c" :stroke-width="16" />
            </div>
          </el-card>
        </el-col>
        <el-col :span="12">
          <el-card shadow="hover">
            <h4 style="margin-bottom:15px">归属分布</h4>
            <div style="margin-bottom:12px">
              <div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px">
                <span>📋 {{ currentWeekLabel }}工作计划</span><span>{{ groupData.this_week_count }} 项（{{ groupWeekPct }}%）</span>
              </div>
              <el-progress :percentage="groupWeekPct" color="#409eff" :stroke-width="20" />
            </div>
            <div>
              <div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px">
                <span>📝 {{ prevWeekLabel }}完成工作</span><span>{{ groupData.last_week_count }} 项（{{ groupLastPct }}%）</span>
              </div>
              <el-progress :percentage="groupLastPct" color="#67c23a" :stroke-width="20" />
            </div>
          </el-card>
        </el-col>
      </el-row>

      <el-card shadow="hover" style="margin-bottom:20px">
        <h4 style="margin-bottom:15px">任务明细（{{ groupData.group_name }}）</h4>
        <el-table :data="groupData.items" border size="small" max-height="400">
          <el-table-column label="#" width="50" type="index" />
          <el-table-column label="归属" width="90">
            <template #default="{ row }">
              <el-tag size="small" :type="row.category === 'this_week' ? 'primary' : 'success'">{{ row.category === 'this_week' ? currentWeekLabel : prevWeekLabel }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="task_name" label="任务名称" min-width="180" show-overflow-tooltip />
          <el-table-column prop="responsible_person" label="责任人" width="90" />
          <el-table-column label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="{completed:'success',in_progress:'primary',pending:'info',not_started:'danger'}[row.completion_status]" size="small">
                {{ {completed:'已完成',in_progress:'进行中',pending:'待开始',not_started:'未开展'}[row.completion_status] }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="self_score" label="自评分" width="70" />
        </el-table>
        <el-empty v-if="!groupData.items.length" description="暂无任务数据" />
      </el-card>
    </template>

    <el-empty v-else description="请选择小组和周次后点击查询" />

    <el-row :gutter="20" style="margin-top:10px">
      <el-col :span="12">
        <el-card shadow="hover">
          <h4 style="margin-bottom:15px">KPI 本月概览</h4>
          <div v-if="kpiItems.length">
            <div v-for="item in kpiItems" :key="item.kpi_id" style="margin-bottom:12px">
              <div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px">
                <span>{{ item.kpi_name }}</span>
                <span>{{ item.score ?? '-' }}分</span>
              </div>
              <el-progress :percentage="item.score || 0" :color="item.score>=80?'#67c23a':item.score>=60?'#e6a23c':'#f56c6c'" :stroke-width="12" />
            </div>
          </div>
          <el-empty v-else description="暂无 KPI 数据" />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <h4 style="margin-bottom:15px">完成趋势</h4>
          <div ref="chartRef" style="height:300px"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick, onUnmounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { listGroups } from '@/api/groups'
import { getGroupDashboard, getKpiOverview, getTrend } from '@/api/dashboard'
import * as echarts from 'echarts'

const authStore = useAuthStore()
const groups = ref([])
const groupId = ref(null)
const year = ref(2026)
const weekNumber = ref(25)
const groupData = ref(null)
const kpiItems = ref([])
const trendData = ref([])
const chartRef = ref(null)
let chart = null

const statusPct = (status) => {
  if (!groupData.value || !groupData.value.total_items) return 0
  return Math.round((groupData.value[status + '_count'] || 0) / groupData.value.total_items * 100)
}

const currentWeekLabel = computed(() => `第${weekNumber.value}周`)
const prevWeekLabel = computed(() => weekNumber.value > 1 ? `第${weekNumber.value - 1}周` : '上周')

const groupWeekPct = computed(() => {
  if (!groupData.value || !groupData.value.total_items) return 0
  return Math.round(groupData.value.this_week_count / groupData.value.total_items * 100)
})

const groupLastPct = computed(() => {
  if (!groupData.value || !groupData.value.total_items) return 0
  return Math.round(groupData.value.last_week_count / groupData.value.total_items * 100)
})

const initChart = () => {
  nextTick(() => {
    if (!chartRef.value) return
    chart = echarts.init(chartRef.value)
    chart.setOption({
      tooltip: { trigger: 'axis' },
      grid: { left: 50, right: 20, top: 20, bottom: 30 },
      xAxis: { type: 'category', data: trendData.value.map(d => d.label) },
      yAxis: { type: 'value', max: 100, name: '平均分' },
      series: [{ data: trendData.value.map(d => d.avg_score), type: 'line', smooth: true, areaStyle: { opacity: 0.3 } }]
    })
  })
}

const loadGroupData = async () => {
  if (!groupId.value) return
  groupData.value = await getGroupDashboard({
    group_id: groupId.value, year: year.value, week_number: weekNumber.value
  })
}

const loadGlobalData = async () => {
  const kpi = await getKpiOverview({})
  kpiItems.value = kpi.items || []
  trendData.value = await getTrend({ months: 6 })
  initChart()
}

onMounted(async () => {
  groups.value = await listGroups()
  if (!authStore.isAdmin) {
    groupId.value = authStore.userGroupId
  } else if (groups.value.length) {
    groupId.value = groups.value[0].id
  }
  if (groupId.value) await loadGroupData()
  await loadGlobalData()
})

onUnmounted(() => { chart?.dispose() })
</script>

<style scoped>
.stat-card { text-align: center; padding: 0; }
.stat-label { font-size: 13px; color: #909399; margin-bottom: 4px; }
.stat-value { font-size: 26px; font-weight: bold; color: #303133; }
</style>
