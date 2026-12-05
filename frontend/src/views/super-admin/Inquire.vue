<template>
  <div class="inquire-page app-page">
    <PageHeader
      title="成绩查询"
      description="按考试检索考生成绩、交卷与批改状态，并导出成绩表。"
    >
      <template #actions>
        <el-button @click="loadExamList"><el-icon><Refresh /></el-icon>刷新考试</el-button>
        <el-button @click="handleBack"><el-icon><ArrowLeft /></el-icon>返回工作台</el-button>
      </template>
    </PageHeader>

    <el-card class="select-card archive-card" shadow="never">
      <div class="select-header">
        <div class="select-field">
          <span class="select-label">考试</span>
          <el-select
            v-model="selectedExamId"
            placeholder="请选择需要查询的考试"
            class="exam-select"
            no-data-text="暂无可查询的考试"
            @change="handleExamChange"
          >
            <el-option
              v-for="exam in examList"
              :key="exam.exam_id"
              :label="exam.exam_name"
              :value="exam.exam_id"
            />
          </el-select>
        </div>
        <span v-if="selectedExam" class="selection-caption">当前考试信息已载入</span>
      </div>

      <div v-if="selectedExam" class="exam-info">
        <div class="info-item info-item--status">
          <span class="info-label">考试状态</span>
          <StatusBadge :status="selectedExam.exam_status" :label="getExamStatusText(selectedExam.exam_status)" />
        </div>
        <div class="info-item"><span class="info-label">考试时间</span><strong>{{ selectedExam.start_time || '未设置' }}</strong></div>
        <div class="info-item"><span class="info-label">考试时长</span><strong>{{ selectedExam.duration }} 分钟</strong></div>
        <div class="info-item"><span class="info-label">考生总数</span><strong>{{ selectedExam.total_counselors || 0 }} 人</strong></div>
        <div class="info-item"><span class="info-label">已交卷</span><strong>{{ selectedExam.submitted_count || 0 }} 人</strong></div>
        <div class="info-item"><span class="info-label">已批改</span><strong>{{ selectedExam.graded_count || 0 }} 人</strong></div>
      </div>
    </el-card>

    <section v-if="selectedExamId" class="result-section surface-panel surface-panel--flush">
      <div class="result-header">
        <div>
          <h2>考生成绩列表</h2>
          <p>共 {{ total }} 条记录，成绩仅在批改完成后显示。</p>
        </div>
        <div class="result-actions">
          <el-input
            v-model="searchKeyword"
            class="search-input"
            placeholder="输入姓名或工号"
            clearable
            @keyup.enter="handleSearch"
            @clear="handleSearch"
          />
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
          <el-button class="export-button" @click="handleExport" :loading="exportLoading">
            <el-icon><Download /></el-icon>导出 Excel
          </el-button>
        </div>
      </div>

      <el-table :data="tableData" v-loading="listLoading">
        <el-table-column prop="teacher_name" label="考生姓名" min-width="110" />
        <el-table-column prop="teacher_gh" label="工号" min-width="110" />
        <el-table-column prop="department" label="部门" min-width="140" />
        <el-table-column prop="submit_time" label="交卷时间" min-width="160">
          <template #default="scope"><span>{{ scope.row.submit_time || '未交卷' }}</span></template>
        </el-table-column>
        <el-table-column prop="score" label="成绩" width="100" align="center">
          <template #default="scope">
            <strong v-if="getEffectiveStatus(scope.row) === 'graded'" class="score-value">{{ scope.row.score ?? '-' }}</strong>
            <span v-else-if="scope.row.submit_time" class="muted-text">待批改</span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="120">
          <template #default="scope">
            <StatusBadge
              :status="getStatusBadgeStatus(getEffectiveStatus(scope.row))"
              :label="getStatusText(getEffectiveStatus(scope.row))"
            />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="110" fixed="right">
          <template #default="scope"><el-button link type="primary" @click="viewDetail(scope.row)">查看详情</el-button></template>
        </el-table-column>
        <template #empty><el-empty description="没有符合条件的考生成绩记录" :image-size="76" /></template>
      </el-table>

      <div v-if="total > 0" class="pagination-wrapper">
        <el-pagination
          :current-page="currentPage"
          :page-sizes="[10, 20, 50]"
          :page-size="pageSize"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </section>

    <el-empty v-else class="empty-panel surface-panel" description="选择一场考试后，即可查询考生成绩与交卷状态" :image-size="92" />

    <el-dialog v-model="showDetail" title="考生成绩详情" width="min(520px, 92vw)">
      <dl v-if="selectedRow" class="detail-content">
        <div class="detail-row"><dt>考生姓名</dt><dd>{{ selectedRow.teacher_name }}</dd></div>
        <div class="detail-row"><dt>工号</dt><dd>{{ selectedRow.teacher_gh }}</dd></div>
        <div class="detail-row"><dt>交卷时间</dt><dd>{{ selectedRow.submit_time || '未交卷' }}</dd></div>
        <div class="detail-row">
          <dt>成绩</dt>
          <dd v-if="getEffectiveStatus(selectedRow) === 'graded'" class="score-detail">{{ selectedRow.score ?? '-' }}</dd>
          <dd v-else>待批改</dd>
        </div>
        <div class="detail-row">
          <dt>当前状态</dt>
          <dd><StatusBadge :status="getStatusBadgeStatus(getEffectiveStatus(selectedRow))" :label="getStatusText(getEffectiveStatus(selectedRow))" /></dd>
        </div>
      </dl>
      <template #footer><el-button type="primary" @click="showDetail = false">完成</el-button></template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowLeft, Refresh, Download } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import PageHeader from '@/components/ui/PageHeader.vue'
import StatusBadge from '@/components/ui/StatusBadge.vue'
import { getExamList } from '@/api/system'
import { getExamUserStatus, exportScoresExcel } from '@/api/exam'

const router = useRouter()

const examList = ref([])
const selectedExamId = ref('')
const selectedExam = computed(() => examList.value.find((e) => e.exam_id === selectedExamId.value))

const tableData = ref([])
const listLoading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

const showDetail = ref(false)
const selectedRow = ref(null)

const searchKeyword = ref('')
const exportLoading = ref(false)

async function loadExamList() {
  try {
    const res = await getExamList({ page: 1, size: 50 })
    console.log('考试列表接口返回:', res)

    if (res && res.list) {
      examList.value = res.list
      if (examList.value.length > 0 && !selectedExamId.value) {
        selectedExamId.value = examList.value[0].exam_id
      }
    } else {
      ElMessage.warning('暂无考试数据')
    }
  } catch (error) {
    console.error('获取考试列表失败:', error)
    ElMessage.error('获取考试列表失败：' + (error.message || '请检查后端服务'))
  }
}

async function handleExamChange() {
  tableData.value = []
  currentPage.value = 1
  total.value = 0
  if (selectedExamId.value) {
    await loadStudentList()
  }
}

async function loadStudentList() {
  console.log('loadStudentList 被调用')
  console.log('  selectedExamId:', selectedExamId.value)
  console.log('  searchKeyword:', searchKeyword.value)
  console.log('  currentPage:', currentPage.value)

  listLoading.value = true
  try {
    const params = {
      page: currentPage.value,
      size: pageSize.value,
    }
    if (searchKeyword.value) {
      params.keyword = searchKeyword.value
    }
    console.log('  请求参数:', params)

    const res = await getExamUserStatus(selectedExamId.value, params)
    console.log('考生列表接口返回:', res)

    if (res && res.list) {
      tableData.value = res.list
      total.value = res.total || 0
    } else {
      tableData.value = []
      total.value = 0
    }
  } catch (error) {
    console.error('获取考生列表失败:', error)
    ElMessage.error('获取考生列表失败')
  } finally {
    listLoading.value = false
  }
}

function handleSizeChange(val) {
  pageSize.value = val
  loadStudentList()
}

function handleCurrentChange(val) {
  currentPage.value = val
  loadStudentList()
}

function handleSearch() {
  console.log('handleSearch 被调用，searchKeyword:', searchKeyword.value)
  currentPage.value = 1
  loadStudentList()
}

function handleReset() {
  console.log('handleReset 被调用')
  searchKeyword.value = ''
  currentPage.value = 1
  loadStudentList()
}

async function handleExport() {
  if (!selectedExamId.value) {
    ElMessage.warning('请先选择考试')
    return
  }

  try {
    await ElMessageBox.confirm('请选择导出范围：', '导出成绩', {
      confirmButtonText: '导出全部',
      cancelButtonText: '仅已批改',
      cancelButtonClass: 'el-button--primary',
      type: 'info',
      distinguishCancelAndClose: true,
    })
    await doExport('all')
  } catch (action) {
    if (action === 'cancel' || action === 'close') {
      await doExport('graded_only')
    }
  }
}

async function doExport(exportScope) {
  exportLoading.value = true
  try {
    const blob = await exportScoresExcel(selectedExamId.value, { export_scope: exportScope })
    const url = window.URL.createObjectURL(new Blob([blob]))
    const link = document.createElement('a')
    const examName = selectedExam.value?.exam_name || '考试成绩'
    link.href = url
    link.download = `${examName}.xlsx`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (error) {
    console.error('导出失败:', error)
    ElMessage.error('导出失败：' + (error.message || '请检查后端服务'))
  } finally {
    exportLoading.value = false
  }
}

function handleBack() {
  router.push('/super-admin/home')
}

function viewDetail(row) {
  selectedRow.value = row
  showDetail.value = true
}

function getExamStatusType(status) {
  const typeMap = {
    not_started: 'warning',
    normal: 'success',
    ended: 'info',
    closed: 'danger',
  }
  return typeMap[status] || 'info'
}

function getExamStatusText(status) {
  const textMap = {
    not_started: '未发布',
    normal: '进行中',
    ended: '已结束',
    closed: '已关闭',
  }
  return textMap[status] || status
}

function getStatusType(status) {
  const types = {
    graded: 'success',
    submitted: 'warning',
    not_submitted: 'info',
  }
  return types[status] || 'info'
}

function getStatusText(status) {
  const texts = {
    graded: '已批改',
    submitted: '待批改',
    not_submitted: '未交卷',
  }
  return texts[status] || status
}

/**
 * 获取考生的有效状态
 * 如果 score 字段有值（数字），说明已批改，即使 status 不是 'graded' 也按已批改处理
 * 解决后端发布成绩后未及时更新 status 字段的问题
 */
function getEffectiveStatus(row) {
  if (row.score !== null && row.score !== undefined && row.score !== '') {
    return 'graded'
  }
  return row.status
}

loadExamList()
</script>

<style scoped>
.inquire-page {
  padding: 20px;
  min-height: 100%;
  background: var(--page-bg);
}

.page-header {
  margin-bottom: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-left h1 {
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.header-left p {
  font-size: 14px;
  color: var(--text-placeholder);
  margin: 8px 0 0;
}

.back-button {
  display: flex;
  align-items: center;
  gap: 4px;
}

.exam-select-section {
  margin-bottom: 20px;
}

.select-card {
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.select-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.select-label {
  font-weight: 600;
  color: var(--text-primary);
}

.exam-select {
  width: 300px;
}

.refresh-btn {
  margin-left: auto;
}

.exam-info {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  padding-top: 16px;
  border-top: 1px solid var(--border);
}

.info-item {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--text-secondary);
}

.info-label {
  color: var(--text-placeholder);
}

.result-section {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
}

.result-card {
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  font-size: 16px;
  font-weight: 500;
}

.result-header .header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.result-header .header-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.count {
  font-size: 14px;
  color: var(--text-placeholder);
  font-weight: normal;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 0;
  color: var(--text-placeholder);
}

.empty-state p {
  margin-top: 16px;
  font-size: 16px;
}

.detail-content {
  padding: 10px 0;
}

.detail-row {
  display: flex;
  padding: 12px 0;
  border-bottom: 1px solid var(--border);
}

.detail-row:last-child {
  border-bottom: none;
}

.detail-label {
  width: 100px;
  color: var(--text-placeholder);
  font-weight: 500;
}

.detail-row .score {
  font-size: 24px;
  font-weight: 600;
  color: var(--brand-700);
}
</style>
