<template>
  <div class="app-page manage-page">
    <PageHeader
      eyebrow="QUESTION REPOSITORY"
      title="题库管理"
      description="分类维护试题内容与分值，让考试组卷有据可查、有库可用。"
    />

    <section class="filter-panel surface-panel">
      <div class="filter-title">
        <span class="filter-title__mark">检</span>
        <div><h2>试题检索</h2><p>按题型与题干内容快速定位</p></div>
      </div>
      <el-form :inline="true" :model="filterForm" class="filter-form" @submit.prevent>
        <el-form-item label="题型">
          <el-select v-model="filterForm.type" placeholder="全部题型" clearable style="width: 140px" @change="handleSearch">
            <el-option label="全部" value="" />
            <el-option label="单选" value="single" />
            <el-option label="多选" value="multiple" />
            <el-option label="判断" value="judge" />
            <el-option label="简答" value="short" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="filterForm.keyword" placeholder="搜索题目内容" clearable style="width: 240px" @keyup.enter="handleSearch" @clear="handleSearch" />
        </el-form-item>
        <el-form-item><el-button type="primary" plain @click="handleSearch">查询</el-button></el-form-item>
      </el-form>
    </section>

    <section class="table-panel surface-panel surface-panel--flush">
      <div class="table-heading">
        <div><h2>试题总目</h2><p>共 {{ pagination.total }} 道试题</p></div>
        <div class="type-summary"><span>单选</span><span>多选</span><span>判断</span><span>简答</span></div>
      </div>
      <el-table v-loading="loading" :data="questions" element-loading-text="正在读取试题档案" style="width: 100%">
        <el-table-column prop="type" label="题型" width="110">
          <template #default="{ row }"><span class="type-badge" :class="`type-${row.type}`">{{ getTypeText(row.type) }}</span></template>
        </el-table-column>
        <el-table-column prop="content" label="题目内容" min-width="360">
          <template #default="{ row }"><span class="question-content" :title="row.content">{{ row.content || '—' }}</span></template>
        </el-table-column>
        <el-table-column prop="score" label="分值" width="100" align="right">
          <template #default="{ row }"><span class="score-data mono-data">{{ row.score ?? '—' }}<small> 分</small></span></template>
        </el-table-column>
        <el-table-column prop="createdAt" label="创建时间" width="180">
          <template #default="{ row }"><span class="secondary-data">{{ row.createdAt || '—' }}</span></template>
        </el-table-column>
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="danger" plain @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
        <template #empty><el-empty description="题库中暂无符合条件的试题" :image-size="84" /></template>
      </el-table>
      <div v-if="pagination.total > 0" class="pagination-bar">
        <span>试题总目分页</span>
        <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.pageSize" :total="pagination.total" :page-sizes="[10, 20, 50]" layout="total, sizes, prev, pager, next, jumper" @size-change="handleSizeChange" @current-change="handlePageChange" />
      </div>
    </section>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import PageHeader from '@/components/ui/PageHeader.vue'
import { getQuestionList, deleteQuestion } from '@/api/system'

const loading = ref(false)
const questions = ref([])
const filterForm = reactive({ type: '', keyword: '' })
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })

onMounted(() => { loadQuestions() })

async function loadQuestions() {
  loading.value = true
  try {
    const params = { page: pagination.page, size: pagination.pageSize, ...filterForm }
    const res = await getQuestionList(params)
    questions.value = res.data || res.list || []
    pagination.total = res.total || 0
  } catch (error) { console.error('加载题目列表失败', error) }
  finally { loading.value = false }
}

function handleSearch() { pagination.page = 1; loadQuestions() }
async function handleDelete(row) {
  try {
    await ElMessageBox.confirm('确定要删除该题目吗？', '警告', { type: 'warning' })
    await deleteQuestion(row.id)
    ElMessage.success('删除成功')
    loadQuestions()
  } catch (error) { if (error !== 'cancel') console.error('删除失败', error) }
}
function handleSizeChange() { pagination.page = 1; loadQuestions() }
function handlePageChange() { loadQuestions() }
function getTypeText(type) { return { single: '单选', multiple: '多选', judge: '判断', short: '简答' }[type] || type }
</script>

<style scoped>
.filter-panel { display: flex; align-items: center; justify-content: space-between; gap: 20px; padding: 18px 20px; }
.filter-title { display: flex; align-items: center; gap: 11px; flex: 0 0 auto; }
.filter-title__mark { display: grid; width: 34px; height: 34px; place-items: center; color: var(--accent); background: var(--accent-soft); border: 1px solid #ecd2c9; border-radius: var(--radius-sm); font-family: var(--font-display); font-size: 12px; }
.filter-title h2, .table-heading h2 { margin: 0; font-family: var(--font-display); font-size: 16px; }
.filter-title p, .table-heading p { margin: 2px 0 0; color: var(--ink-600); font-size: 11px; }
.filter-form { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 10px 12px; }
.filter-form :deep(.el-form-item) { margin: 0; }
.filter-form :deep(.el-form-item__label) { color: var(--ink-700); font-size: 12px; }
.table-panel { margin-top: 18px; }
.table-heading { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 18px 20px; border-bottom: 1px solid var(--line); }
.type-summary { display: flex; gap: 12px; color: var(--ink-500); font-size: 10px; }
.type-summary span + span::before { margin-right: 12px; color: var(--line-strong); content: '·'; }
.type-badge { display: inline-flex; min-width: 48px; justify-content: center; padding: 3px 9px; color: var(--ink-700); background: var(--info-soft); border: 1px solid #dce5e8; border-radius: 4px; font-size: 11px; font-weight: 600; }
.type-badge.type-multiple { color: var(--jade); background: var(--jade-soft); border-color: #d2e4dc; }
.type-badge.type-judge { color: var(--amber); background: var(--amber-soft); border-color: #ebdfc9; }
.type-badge.type-short { color: var(--accent); background: var(--accent-soft); border-color: #ecd2c9; }
.question-content { display: block; overflow: hidden; color: var(--ink-800); line-height: 1.65; text-overflow: ellipsis; white-space: nowrap; }
.score-data { color: var(--ink-950); font-size: 16px; font-weight: 700; }
.score-data small { color: var(--ink-500); font-size: 10px; font-weight: 400; }
.secondary-data { color: var(--ink-600); font-size: 12px; }
.pagination-bar { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 16px 20px; overflow-x: auto; border-top: 1px solid var(--line); }
.pagination-bar > span { color: var(--ink-500); font-size: 10px; letter-spacing: .08em; white-space: nowrap; }
@media (max-width: 900px) { .filter-panel { align-items: flex-start; flex-direction: column; } .filter-form { justify-content: flex-start; } }
@media (max-width: 560px) { .filter-form, .filter-form :deep(.el-form-item), .filter-form :deep(.el-form-item__content) { width: 100%; } .filter-form :deep(.el-input), .filter-form :deep(.el-select) { width: 100% !important; } .filter-form :deep(.el-button) { width: 100%; } .type-summary, .pagination-bar > span { display: none; } .pagination-bar { justify-content: flex-start; padding: 14px 12px; } }
</style>
