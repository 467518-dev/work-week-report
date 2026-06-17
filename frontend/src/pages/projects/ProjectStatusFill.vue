<template>
  <div class="page-card">
    <h3 style="margin-bottom:20px">项目状态填写</h3>

    <!-- 查询条件 -->
    <el-form :inline="true" style="margin-bottom:16px">
      <el-form-item label="年份">
        <el-select v-model="queryYear" style="width:110px">
          <el-option v-for="y in yearOptions" :key="y" :label="String(y)" :value="y" />
        </el-select>
      </el-form-item>
      <el-form-item label="周次">
        <el-select v-model="queryWeek" clearable filterable placeholder="全部" style="width:120px">
          <el-option v-for="w in 53" :key="w" :label="'第'+w+'周'" :value="w" />
        </el-select>
      </el-form-item>
      <el-form-item label="项目">
        <el-select v-model="queryProjectId" clearable filterable placeholder="全部" style="width:180px">
          <el-option v-for="p in projects" :key="p.id" :label="p.name" :value="p.id" />
        </el-select>
      </el-form-item>
      <el-form-item label="项目经理">
        <el-select v-model="queryManagerId" clearable filterable placeholder="全部" style="width:130px">
          <el-option v-for="m in managers" :key="m.id" :label="m.display_name" :value="m.id" />
        </el-select>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="handleSearch">查询</el-button>
        <el-button @click="handleReset">重置</el-button>
      </el-form-item>
    </el-form>

    <el-table :data="filteredReports" border v-loading="loading">
      <el-table-column label="项目" width="180">
        <template #default="{ row }">
          <el-select v-model="row.project_id" style="width:100%">
            <el-option v-for="p in projects" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
        </template>
      </el-table-column>
      <el-table-column label="项目经理" width="100">
        <template #default="{ row }">{{ getManagerName(row.project_id) }}</template>
      </el-table-column>
      <el-table-column label="已完成" width="90">
        <template #default="{ row }"><el-input-number v-model="row.completed_count" :min="0" size="small" /></template>
      </el-table-column>
      <el-table-column label="进行中" width="90">
        <template #default="{ row }"><el-input-number v-model="row.in_progress_count" :min="0" size="small" /></template>
      </el-table-column>
      <el-table-column label="待完成" width="90">
        <template #default="{ row }"><el-input-number v-model="row.pending_count" :min="0" size="small" /></template>
      </el-table-column>
      <el-table-column label="状态说明" min-width="200">
        <template #default="{ row }"><el-input v-model="row.status_description" type="textarea" :rows="2" /></template>
      </el-table-column>
      <el-table-column label="附件" width="200">
        <template #default="{ row }">
          <div class="attachment-cell">
            <div class="attachment-list">
              <div v-for="att in (row.attachments || [])" :key="att.id" class="attachment-item">
                <el-image
                  v-if="isImage(att.mime_type)"
                  :src="att.url"
                  :preview-src-list="getImageUrls(row.attachments)"
                  :initial-index="getImageIndex(row.attachments, att)"
                  fit="cover"
                  style="width:32px;height:32px;border-radius:4px;cursor:pointer"
                  :preview-teleported="true"
                />
                <el-icon v-else style="font-size:18px;color:#909399"><Document /></el-icon>
                <el-tooltip :content="att.filename" placement="top">
                  <a :href="downloadUrl(att.id)" class="att-name" target="_blank">{{ truncate(att.filename, 10) }}</a>
                </el-tooltip>
                <el-button type="danger" size="small" link @click="removeAttachment(row, att.id)"><el-icon><Close /></el-icon></el-button>
              </div>
            </div>
            <el-upload
              :show-file-list="false"
              :before-upload="() => false"
              :on-change="(f) => handleUpload(row, f)"
              accept=".png,.jpg,.jpeg,.gif,.bmp,.pdf,.doc,.docx,.xls,.xlsx,.zip,.rar"
              multiple
            >
              <el-button size="small" link type="primary"><el-icon><Plus /></el-icon> 上传</el-button>
            </el-upload>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="70" fixed="right">
        <template #default="{ $index }">
          <el-button type="danger" size="small" link @click="removeRow($index)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div style="margin-top:15px;display:flex;gap:10px">
      <el-button @click="addRow"><el-icon><Plus /></el-icon> 添加项目状态</el-button>
      <el-button type="primary" :loading="saving" @click="saveAll">保存</el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { listProjects, listStatusReports, createStatusReport, updateStatusReport } from '@/api/projects'
import { uploadFile, listAttachments, deleteAttachment, downloadAttachment } from '@/api/attachments'
import { listUsers } from '@/api/users'
import { ElMessage } from 'element-plus'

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

// Query params
const queryYear = ref(currentYear)
const queryWeek = ref(null)
const queryProjectId = ref(null)
const queryManagerId = ref(null)

const projects = ref([])
const managers = ref([])
const statusReports = ref([])
const loading = ref(false)
const saving = ref(false)

onMounted(async () => {
  projects.value = await listProjects()
  // Load managers for filter
  try {
    const res = await listUsers()
    const users = res.items || res
    managers.value = users.filter(u => u.role === 'admin' || u.role === 'project_manager')
  } catch { /* ignore */ }
  await loadReports()
})

const loadReports = async () => {
  loading.value = true
  try {
    const params = { year: queryYear.value }
    if (queryWeek.value) params.week_number = queryWeek.value
    if (queryProjectId.value) params.project_id = queryProjectId.value
    const existing = await listStatusReports(params)
    // Load attachments for each report
    for (const r of existing) {
      r.attachments = []
      if (r.id) {
        try {
          r.attachments = await listAttachments({ related_type: 'project_status', related_id: r.id })
        } catch { /* ignore */ }
      }
    }
    statusReports.value = existing
    if (!existing.length) addRow()
  } finally {
    loading.value = false
  }
}

// Client-side filter by manager (backend doesn't have this param)
const filteredReports = computed(() => {
  if (!queryManagerId.value) return statusReports.value
  return statusReports.value.filter(r => {
    const p = projects.value.find(item => item.id === r.project_id)
    return p && p.manager_id === queryManagerId.value
  })
})

const handleSearch = () => loadReports()

const handleReset = () => {
  queryYear.value = currentYear
  queryWeek.value = null
  queryProjectId.value = null
  queryManagerId.value = null
  loadReports()
}

const getManagerName = (projectId) => {
  const p = projects.value.find(item => item.id === projectId)
  return p?.manager_name || '-'
}

const addRow = () => {
  statusReports.value.push({
    project_id: '', completed_count: 0, in_progress_count: 0,
    pending_count: 0, status_description: '', attachments: []
  })
}

const removeRow = (index) => statusReports.value.splice(index, 1)

// --- Attachments ---

const isImage = (mime) => mime && mime.startsWith('image/')

const getImageUrls = (attachments) => {
  if (!attachments) return []
  return attachments.filter(a => isImage(a.mime_type)).map(a => a.url)
}

const getImageIndex = (attachments, att) => {
  const images = attachments.filter(a => isImage(a.mime_type))
  return images.indexOf(att)
}

const truncate = (str, len) => {
  if (!str) return ''
  return str.length > len ? str.slice(0, len) + '...' : str
}

const downloadUrl = (id) => downloadAttachment(id)

const handleUpload = async (row, file) => {
  if (!row.id) {
    if (!row.project_id) { ElMessage.warning('请先选择项目'); return }
    const data = {
      year: queryYear.value, week_number: queryWeek.value || getISOWeek(now),
      completed_count: row.completed_count, in_progress_count: row.in_progress_count,
      pending_count: row.pending_count, status_description: row.status_description
    }
    const res = await createStatusReport(row.project_id, data)
    row.id = res.id
  }

  const fd = new FormData()
  fd.append('file', file.raw)
  fd.append('related_type', 'project_status')
  fd.append('related_id', String(row.id))

  try {
    const att = await uploadFile(fd)
    if (!row.attachments) row.attachments = []
    row.attachments.push(att)
    ElMessage.success('上传成功')
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '上传失败')
  }
}

const removeAttachment = async (row, attId) => {
  try {
    await deleteAttachment(attId)
    row.attachments = (row.attachments || []).filter(a => a.id !== attId)
    ElMessage.success('已删除')
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '删除失败')
  }
}

// --- Save ---

const saveAll = async () => {
  saving.value = true
  try {
    for (const r of statusReports.value) {
      if (!r.project_id) continue
      const data = {
        year: queryYear.value, week_number: queryWeek.value || getISOWeek(now),
        completed_count: r.completed_count,
        in_progress_count: r.in_progress_count,
        pending_count: r.pending_count,
        status_description: r.status_description
      }
      if (r.id) await updateStatusReport(r.id, data)
      else {
        const res = await createStatusReport(r.project_id, data)
        r.id = res.id
      }
    }
    ElMessage.success('保存成功')
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '保存失败')
  } finally { saving.value = false }
}
</script>

<style scoped>
.attachment-cell {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.attachment-list {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}
.attachment-item {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 2px 6px;
  background: #f5f7fa;
  border-radius: 4px;
  font-size: 12px;
  max-width: 100%;
}
.att-name {
  color: #409eff;
  text-decoration: none;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 80px;
}
.att-name:hover {
  text-decoration: underline;
}
</style>
