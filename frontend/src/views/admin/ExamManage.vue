<template>
  <div class="app-page manage-page">
    <PageHeader
      eyebrow="EXAMINATION REGISTER"
      title="考试管理"
      description="统一维护考试安排、开放状态与成绩总分，清晰掌握每场考试的生命周期。"
    />

    <section class="filter-panel surface-panel">
      <div class="filter-title">
        <span class="filter-title__mark">档</span>
        <div><h2>考试档案</h2><p>按当前状态筛选考试记录</p></div>
      </div>
      <el-form :inline="true" :model="filterForm" class="filter-form" @submit.prevent>
        <el-form-item label="考试状态">
          <el-select v-model="filterForm.status" placeholder="全部状态" clearable style="width: 160px" @change="handleSearch">
            <el-option label="全部" value="" />
            <el-option label="未发布" value="draft" />
            <el-option label="进行中" value="ongoing" />
            <el-option label="已结束" value="ended" />
          </el-select>
        </el-form-item>
      </el-form>
    </section>

    <section class="table-panel surface-panel surface-panel--flush">
      <div class="table-heading">
        <div><h2>考试一览</h2><p>共 {{ pagination.total }} 场考试</p></div>
        <span class="table-heading__note">时间安排以系统记录为准</span>
      </div>
      <el-table v-loading="loading" :data="exams" element-loading-text="正在读取考试档案" style="width: 100%">
        <el-table-column prop="title" label="考试名称" min-width="220">
          <template #default="{ row }"><strong class="exam-name">{{ row.title || '—' }}</strong></template>
        </el-table-column>
        <el-table-column prop="duration" label="考试时长" width="110" align="right">
          <template #default="{ row }"><span class="mono-data numeric-data">{{ row.duration ?? '—' }}</span></template>
        </el-table-column>
        <el-table-column prop="totalScore" label="总分" width="90" align="right">
          <template #default="{ row }"><span class="mono-data score-data">{{ row.totalScore ?? '—' }}</span></template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="110">
          <template #default="{ row }"><StatusBadge :status="badgeStatus(row.status)" :label="getStatusText(row.status)" /></template>
        </el-table-column>
        <el-table-column prop="startTime" label="开始时间" width="180"><template #default="{ row }"><span class="secondary-data">{{ row.startTime || '—' }}</span></template></el-table-column>
        <el-table-column prop="endTime" label="结束时间" width="180"><template #default="{ row }"><span class="secondary-data">{{ row.endTime || '—' }}</span></template></el-table-column>
        <el-table-column label="操作" width="238" fixed="right">
          <template #default="{ row }">
            <el-button v-if="row.status === 'draft'" size="small" type="primary" plain @click="handlePublish(row)">发布</el-button>
            <el-button v-if="row.status === 'ongoing'" size="small" type="warning" plain @click="handleClose(row)">关闭</el-button>
            <el-button size="small" type="danger" plain @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
        <template #empty><el-empty description="暂无符合条件的考试档案" :image-size="84" /></template>
      </el-table>
      <div v-if="pagination.total > 0" class="pagination-bar">
        <span>考试档案分页</span>
        <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.pageSize" :total="pagination.total" :page-sizes="[10, 20, 50]" layout="total, sizes, prev, pager, next, jumper" @size-change="handleSizeChange" @current-change="handlePageChange" />
      </div>
    </section>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import PageHeader from '@/components/ui/PageHeader.vue'
import StatusBadge from '@/components/ui/StatusBadge.vue'
import { getExamManageList, publishExam, closeExam, deleteExam } from '@/api/system'

const loading = ref(false)
const exams = ref([])
const filterForm = reactive({ status: '' })
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })

onMounted(() => { loadExams() })
async function loadExams() {
  loading.value = true
  try {
    const params = { page: pagination.page, size: pagination.pageSize, ...filterForm }
    const res = await getExamManageList(params)
    exams.value = res.data || res.list || []
    pagination.total = res.total || 0
  } catch (error) { console.error('加载考试列表失败', error) }
  finally { loading.value = false }
}
function handleSearch() { pagination.page = 1; loadExams() }
async function handlePublish(row) {
  try { await publishExam(row.id); ElMessage.success('发布成功'); loadExams() }
  catch (error) { console.error('发布失败', error) }
}
async function handleClose(row) {
  try { await closeExam(row.id); ElMessage.success('已关闭'); loadExams() }
  catch (error) { console.error('关闭失败', error) }
}
async function handleDelete(row) {
  try {
    await ElMessageBox.confirm('确定要删除该考试吗？', '警告', { type: 'warning' })
    await deleteExam(row.id)
    ElMessage.success('删除成功')
    loadExams()
  } catch (error) { if (error !== 'cancel') console.error('删除失败', error) }
}
function handleSizeChange() { pagination.page = 1; loadExams() }
function handlePageChange() { loadExams() }
function getStatusText(status) { return { draft: '未发布', ongoing: '进行中', ended: '已结束' }[status] || status }
function badgeStatus(status) { return status === 'ongoing' ? 'normal' : status }
</script>

<style scoped>
.filter-panel { display: flex; align-items: center; justify-content: space-between; gap: 20px; padding: 18px 20px; }
.filter-title { display: flex; align-items: center; gap: 11px; }
.filter-title__mark { display: grid; width: 34px; height: 34px; place-items: center; color: var(--accent); background: var(--accent-soft); border: 1px solid #ecd2c9; border-radius: var(--radius-sm); font-family: var(--font-display); font-size: 12px; }
.filter-title h2, .table-heading h2 { margin: 0; font-family: var(--font-display); font-size: 16px; }
.filter-title p, .table-heading p { margin: 2px 0 0; color: var(--ink-600); font-size: 11px; }
.filter-form :deep(.el-form-item) { margin: 0; }
.filter-form :deep(.el-form-item__label) { color: var(--ink-700); font-size: 12px; }
.table-panel { margin-top: 18px; }
.table-heading { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 18px 20px; border-bottom: 1px solid var(--line); }
.table-heading__note { color: var(--ink-500); font-size: 10px; }
.exam-name { color: var(--ink-900); font-weight: 600; }
.numeric-data { color: var(--ink-700); }
.score-data { color: var(--ink-950); font-size: 15px; font-weight: 700; }
.secondary-data { color: var(--ink-600); font-size: 12px; }
.pagination-bar { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 16px 20px; overflow-x: auto; border-top: 1px solid var(--line); }
.pagination-bar > span { color: var(--ink-500); font-size: 10px; letter-spacing: .08em; white-space: nowrap; }
@media (max-width: 560px) { .filter-panel { align-items: flex-start; flex-direction: column; } .filter-form, .filter-form :deep(.el-form-item), .filter-form :deep(.el-form-item__content), .filter-form :deep(.el-select) { width: 100% !important; } .table-heading__note, .pagination-bar > span { display: none; } .pagination-bar { justify-content: flex-start; padding: 14px 12px; } }
</style>
