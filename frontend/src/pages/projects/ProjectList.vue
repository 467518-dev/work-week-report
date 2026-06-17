<template>
  <div class="page-card">
    <div style="display:flex;justify-content:space-between;margin-bottom:15px">
      <h3>项目管理</h3>
      <div style="display:flex;gap:8px">
        <el-button type="success" @click="openImportDialog">批量导入</el-button>
        <el-button type="primary" @click="openForm()">添加项目</el-button>
      </div>
    </div>

    <el-table :data="projects" border stripe>
      <el-table-column prop="name" label="项目名称" width="200" />
      <el-table-column label="项目经理" width="100">
        <template #default="{ row }">{{ row.manager_name || '-' }}</template>
      </el-table-column>
      <el-table-column label="开始时间" width="120">
        <template #default="{ row }">{{ row.start_date?.slice(0,10) }}</template>
      </el-table-column>
      <el-table-column label="结束时间" width="120">
        <template #default="{ row }">{{ row.end_date?.slice(0,10) }}</template>
      </el-table-column>
      <el-table-column label="项目状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status==='completed'?'success':'primary'" size="small">
            {{ {active:'进行中',completed:'已完成',on_hold:'暂停'}[row.status] || row.status }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="进度状态" width="120">
        <template #default="{ row }">
          <el-tag :type="progressTagType(row.progress_status)" size="small">
            {{ progressLabel(row) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="description" label="项目描述" min-width="200" show-overflow-tooltip />
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button size="small" link @click="editProject(row)">编辑</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 单条添加/编辑 -->
    <el-dialog v-model="showForm" :title="editing?'编辑项目':'添加项目'" width="500px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="项目名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="项目经理">
          <el-select v-model="form.manager_id" clearable placeholder="请选择" style="width:100%">
            <el-option v-for="u in managers" :key="u.id" :label="u.display_name" :value="u.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="开始时间"><el-date-picker v-model="form.start_date" type="date" value-format="YYYY-MM-DD" style="width:100%" /></el-form-item>
        <el-form-item label="结束时间"><el-date-picker v-model="form.end_date" type="date" value-format="YYYY-MM-DD" style="width:100%" /></el-form-item>
        <el-form-item label="项目描述"><el-input v-model="form.description" type="textarea" /></el-form-item>
        <el-form-item label="项目状态">
          <el-select v-model="form.status">
            <el-option label="进行中" value="active" />
            <el-option label="已完成" value="completed" />
            <el-option label="暂停" value="on_hold" />
          </el-select>
        </el-form-item>
        <el-form-item label="进度状态">
          <el-select v-model="form.progress_status" @change="onProgressChange">
            <el-option label="正常" value="normal" />
            <el-option label="延期" value="delayed" />
            <el-option label="暂停" value="paused" />
          </el-select>
        </el-form-item>
        <el-form-item v-if="form.progress_status === 'delayed'" label="延期天数">
          <el-input-number v-model="form.delay_days" :min="1" :max="365" controls-position="right" />
          <span style="margin-left:8px;color:#909399">天</span>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showForm=false">取消</el-button>
        <el-button type="primary" @click="saveProject">保存</el-button>
      </template>
    </el-dialog>

    <!-- 批量导入 -->
    <el-dialog v-model="showImport" title="批量导入项目" width="750px" top="5vh">
      <el-tabs v-model="importTab">
        <!-- Excel 上传 -->
        <el-tab-pane label="Excel 导入" name="excel">
          <el-upload
            ref="uploadRef"
            :auto-upload="false"
            :limit="1"
            accept=".xlsx,.xls"
            :on-change="onFileChange"
            :on-exceed="() => ElMessage.warning('只能上传一个文件')"
            drag
          >
            <el-icon style="font-size:40px;color:#c0c4cc"><Upload /></el-icon>
            <div style="color:#606266;margin-top:8px">将 Excel 文件拖到此处，或<em style="color:#409eff">点击上传</em></div>
            <template #tip>
              <div style="color:#909399;font-size:12px;margin-top:8px">
                仅支持 .xlsx / .xls，文件列顺序：项目名称、开始时间、结束时间、项目描述、项目状态、进度状态、延期天数
              </div>
            </template>
          </el-upload>
          <el-button type="primary" :loading="importing" :disabled="!importFile" style="margin-top:12px" @click="handleExcelImport">
            开始导入
          </el-button>
        </el-tab-pane>

        <!-- 手动填写 -->
        <el-tab-pane label="手动填写" name="manual">
          <el-table :data="importRows" border size="small" style="margin-bottom:12px" max-height="400">
            <el-table-column label="项目名称 *" min-width="150">
              <template #default="{ row }"><el-input v-model="row.name" size="small" placeholder="必填" /></template>
            </el-table-column>
            <el-table-column label="项目经理" width="150">
              <template #default="{ row }">
                <el-select v-model="row.manager_id" clearable size="small" placeholder="选择" style="width:100%">
                  <el-option v-for="u in managers" :key="u.id" :label="u.display_name" :value="u.id" />
                </el-select>
              </template>
            </el-table-column>
            <el-table-column label="开始时间" width="140">
              <template #default="{ row }"><el-date-picker v-model="row.start_date" type="date" value-format="YYYY-MM-DD" size="small" style="width:100%" /></template>
            </el-table-column>
            <el-table-column label="结束时间" width="140">
              <template #default="{ row }"><el-date-picker v-model="row.end_date" type="date" value-format="YYYY-MM-DD" size="small" style="width:100%" /></template>
            </el-table-column>
            <el-table-column label="描述" width="140">
              <template #default="{ row }"><el-input v-model="row.description" size="small" /></template>
            </el-table-column>
            <el-table-column label="项目状态" width="110">
              <template #default="{ row }">
                <el-select v-model="row.status" size="small">
                  <el-option label="进行中" value="active" />
                  <el-option label="已完成" value="completed" />
                  <el-option label="暂停" value="on_hold" />
                </el-select>
              </template>
            </el-table-column>
            <el-table-column label="进度状态" width="110">
              <template #default="{ row }">
                <el-select v-model="row.progress_status" size="small" @change="v => { if(v!=='delayed') row.delay_days=0 }">
                  <el-option label="正常" value="normal" />
                  <el-option label="延期" value="delayed" />
                  <el-option label="暂停" value="paused" />
                </el-select>
              </template>
            </el-table-column>
            <el-table-column label="延期天数" width="100">
              <template #default="{ row }">
                <el-input-number v-model="row.delay_days" :min="0" size="small" controls-position="right" :disabled="row.progress_status!=='delayed'" />
              </template>
            </el-table-column>
            <el-table-column label="" width="50" fixed="right">
              <template #default="{ $index }">
                <el-button type="danger" size="small" link @click="importRows.splice($index, 1)"><el-icon><Delete /></el-icon></el-button>
              </template>
            </el-table-column>
          </el-table>
          <div style="display:flex;gap:8px">
            <el-button @click="addImportRow"><el-icon><Plus /></el-icon> 添加行</el-button>
            <el-button @click="addImportRow5">添加 5 行</el-button>
            <el-button type="primary" :loading="importing" :disabled="!importRows.length" @click="handleManualImport">导入</el-button>
          </div>
        </el-tab-pane>
      </el-tabs>

      <!-- 导入结果 -->
      <el-alert v-if="importResult" :title="importResult.message" :type="importResult.skipped > 0 ? 'warning' : 'success'" show-icon style="margin-top:15px">
        <template #default v-if="importResult.errors?.length">
          <div v-for="(e, i) in importResult.errors" :key="i" style="font-size:12px;color:#e6a23c">{{ e }}</div>
        </template>
      </el-alert>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { listProjects, createProject, updateProject, batchImportProjects, importProjectsExcel } from '@/api/projects'
import { listUsers } from '@/api/users'
import { useAuthStore } from '@/stores/auth'
import { ElMessage } from 'element-plus'

const authStore = useAuthStore()
const projects = ref([])
const managers = ref([])
const showForm = ref(false)
const editing = ref(false)
const form = ref({ name: '', start_date: '', end_date: '', description: '', status: 'active', progress_status: 'normal', delay_days: 0, manager_id: null })

// Import state
const showImport = ref(false)
const importTab = ref('excel')
const importFile = ref(null)
const importRows = ref([])
const importing = ref(false)
const importResult = ref(null)
const uploadRef = ref(null)

const progressTagType = (ps) => ({ normal: 'success', delayed: 'danger', paused: 'warning' }[ps] || 'info')

const progressLabel = (row) => {
  const map = { normal: '正常', delayed: '延期', paused: '暂停' }
  let label = map[row.progress_status] || row.progress_status || '正常'
  if (row.progress_status === 'delayed' && row.delay_days > 0) label += ` ${row.delay_days}天`
  return label
}

const onProgressChange = (val) => {
  form.value.delay_days = val === 'delayed' ? (form.value.delay_days || 1) : 0
}

onMounted(async () => {
  projects.value = await listProjects()
  // Load managers (admin + project_manager users)
  try {
    const res = await listUsers()
    const users = res.items || res
    managers.value = users.filter(u => u.role === 'admin' || u.role === 'project_manager')
  } catch { /* ignore */ }
})

const openForm = () => {
  editing.value = false
  form.value = { name: '', start_date: '', end_date: '', description: '', status: 'active', progress_status: 'normal', delay_days: 0, manager_id: authStore.user?.id }
  showForm.value = true
}

const editProject = (row) => {
  editing.value = true
  form.value = { ...row }
  showForm.value = true
}

const saveProject = async () => {
  if (editing.value) await updateProject(form.value.id, form.value)
  else await createProject(form.value)
  ElMessage.success('保存成功')
  showForm.value = false
  projects.value = await listProjects()
}

// --- Import ---

const openImportDialog = () => {
  importResult.value = null
  importFile.value = null
  importRows.value = []
  importTab.value = 'excel'
  showImport.value = true
}

const onFileChange = (file) => {
  importFile.value = file.raw
}

const newEmptyRow = () => ({
  name: '', start_date: '', end_date: '', description: '',
  status: 'active', progress_status: 'normal', delay_days: 0, manager_id: null
})

const addImportRow = () => importRows.value.push(newEmptyRow())
const addImportRow5 = () => { for (let i = 0; i < 5; i++) importRows.value.push(newEmptyRow()) }

const handleExcelImport = async () => {
  if (!importFile.value) return
  importing.value = true
  importResult.value = null
  try {
    const fd = new FormData()
    fd.append('file', importFile.value)
    importResult.value = await importProjectsExcel(fd)
    projects.value = await listProjects()
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '导入失败')
  } finally { importing.value = false }
}

const handleManualImport = async () => {
  const validRows = importRows.value.filter(r => r.name.trim())
  if (!validRows.length) { ElMessage.warning('请至少填写一行项目名称'); return }
  importing.value = true
  importResult.value = null
  try {
    importResult.value = await batchImportProjects(validRows)
    projects.value = await listProjects()
    if (importResult.value.created > 0) {
      importRows.value = importRows.value.filter(r => !r.name.trim())
    }
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '导入失败')
  } finally { importing.value = false }
}
</script>
