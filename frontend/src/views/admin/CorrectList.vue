<template>
  <div class="app-page correct-page">
    <PageHeader
      eyebrow="CORRECTION ARCHIVE"
      title="批改工作台"
      description="按考试归档主观题作答，集中查看批改进度并完成成绩发布。"
    >
      <template #actions>
        <el-button
          type="primary"
          :loading="publishing"
          :disabled="!currentExamId"
          @click="handlePublish"
        >
          发布成绩
        </el-button>
      </template>
    </PageHeader>

    <div class="correction-workspace">
      <aside class="exam-archive surface-panel" aria-label="考试档案列表">
        <div class="archive-heading">
          <div>
            <span class="panel-eyebrow">EXAM FILES</span>
            <h2>考试档案</h2>
          </div>
          <span class="archive-count">{{ examList.length }} 场</span>
        </div>

        <div v-if="examLoading" class="exam-loading" aria-label="正在加载考试列表">
          <el-skeleton v-for="index in 4" :key="index" animated>
            <template #template>
              <el-skeleton-item variant="text" style="width: 72%; height: 16px" />
              <el-skeleton-item variant="text" style="width: 45%; margin-top: 10px" />
            </template>
          </el-skeleton>
        </div>
        <div v-else-if="examList.length" class="exam-items">
          <button
            v-for="exam in examList"
            :key="exam.exam_id"
            class="exam-item"
            :class="{ 'is-active': currentExamId === exam.exam_id }"
            type="button"
            :aria-pressed="currentExamId === exam.exam_id"
            @click="selectExam(exam)"
          >
            <span class="exam-item__topline">
              <span class="exam-file-number">NO. {{ String(exam.exam_id).padStart(3, '0') }}</span>
              <StatusBadge
                :status="badgeStatus(exam.exam_status)"
                :label="examStatusText(exam.exam_status)"
              />
            </span>
            <strong>{{ exam.exam_name }}</strong>
            <span class="exam-item__meta">
              <span v-if="exam.total_counselors > 0">
                已交 {{ exam.submitted_count }}/{{ exam.total_counselors }}
              </span>
              <span v-else>暂无考生数据</span>
              <span v-if="exam.graded_count > 0">已批 {{ exam.graded_count }}</span>
            </span>
          </button>
        </div>
        <el-empty v-else description="暂无考试档案" :image-size="72" />
      </aside>

      <div class="correction-main">
        <section class="exam-overview surface-panel">
          <div class="current-exam">
            <span class="panel-eyebrow">CURRENT FILE</span>
            <div class="current-exam__title">
              <h2>{{ currentExamName }}</h2>
              <StatusBadge
                v-if="currentExamStatus"
                :status="badgeStatus(currentExamStatus)"
                :label="examStatusText(currentExamStatus)"
              />
            </div>
            <p>{{ currentExamId ? '以下为当前考试待批改与已批改简答题。' : '请从考试档案中选择一场考试。' }}</p>
          </div>

          <div v-if="correctProgress" class="progress-summary">
            <div class="progress-summary__heading">
              <span>整体批改进度</span>
              <strong class="mono-data">{{ progressPercentage }}%</strong>
            </div>
            <el-progress
              :percentage="progressPercentage"
              :stroke-width="8"
              :show-text="false"
              color="var(--accent)"
            />
            <div class="progress-summary__meta">
              <span>已批改 <strong>{{ correctProgress.corrected }}</strong></span>
              <span>共 {{ correctProgress.total }} 题</span>
              <el-popover
                v-if="hasCorrectorProgress"
                placement="bottom-end"
                :width="280"
                trigger="click"
              >
                <template #reference>
                  <button class="text-action" type="button">批改员明细</button>
                </template>
                <div class="corrector-progress-list">
                  <div
                    v-for="(rate, name) in correctProgress.corrector_progress"
                    :key="name"
                    class="corrector-item"
                  >
                    <span>{{ name }}</span>
                    <el-progress
                      :percentage="Math.round(rate * 100)"
                      :stroke-width="6"
                      style="width: 150px"
                    />
                  </div>
                </div>
              </el-popover>
            </div>
          </div>
          <div v-else class="progress-placeholder">
            <span>批改进度</span>
            <strong>待选择考试</strong>
          </div>
        </section>

        <section v-if="correctProgress?.uncorrected_preview?.length" class="preview-panel">
          <div class="preview-heading">
            <strong>待办速览</strong>
            <span>点击记录可查看定位提示</span>
          </div>
          <div class="preview-list">
            <button
              v-for="item in correctProgress.uncorrected_preview"
              :key="item.answer_id"
              class="preview-item"
              type="button"
              @click="handlePreviewJump(item)"
            >
              <span>#{{ item.answer_id }}</span>
              {{ item.examiner_name }}
            </button>
          </div>
        </section>

        <section class="table-panel surface-panel surface-panel--flush">
          <div class="table-panel__header">
            <div>
              <h2>作答清单</h2>
              <p>未批改记录优先排列，共 {{ pagination.total }} 条</p>
            </div>
            <div class="table-legend" aria-label="批改状态图例">
              <span><i class="legend-dot is-pending"></i>待批改</span>
              <span><i class="legend-dot is-done"></i>已批改</span>
            </div>
          </div>

          <el-table
            v-loading="loading"
            :data="sortedCorrectList"
            element-loading-text="正在调取作答档案"
            style="width: 100%"
          >
            <el-table-column prop="answer_id" label="答题编号" width="100">
              <template #default="{ row }">
                <span class="record-id mono-data">#{{ row.answer_id }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="examiner_name" label="考生姓名" width="110">
              <template #default="{ row }">
                <strong class="person-name">{{ row.examiner_name || '—' }}</strong>
              </template>
            </el-table-column>
            <el-table-column
              prop="question_title"
              label="题目"
              min-width="190"
              show-overflow-tooltip
            />
            <el-table-column label="作答摘要" min-width="230" show-overflow-tooltip>
              <template #default="{ row }">
                <span class="answer-preview">{{ truncateText(row.user_answer, 70) || '未填写作答内容' }}</span>
              </template>
            </el-table-column>
            <el-table-column label="批改状态" width="104">
              <template #default="{ row }">
                <StatusBadge
                  :status="hasCorrected(row) ? 'success' : 'pending'"
                  :label="hasCorrected(row) ? '已批改' : '待批改'"
                />
              </template>
            </el-table-column>
            <el-table-column prop="current_total_score" label="当前总分" width="100" align="right">
              <template #default="{ row }">
                <span class="score-data mono-data">{{ row.current_total_score ?? '—' }}</span>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="104" fixed="right" align="center">
              <template #default="{ row }">
                <el-button
                  size="small"
                  :type="hasCorrected(row) ? 'default' : 'primary'"
                  class="correct-button"
                  @click="handleCorrect(row)"
                >
                  {{ hasCorrected(row) ? '修改分数' : '开始批改' }}
                </el-button>
              </template>
            </el-table-column>
            <template #empty>
              <el-empty
                :description="currentExamId ? '该考试暂无待批改题目' : '请先选择一场考试'"
                :image-size="84"
              />
            </template>
          </el-table>

          <div v-if="pagination.total > 0" class="pagination-bar">
            <span class="pagination-caption">作答档案分页</span>
            <el-pagination
              v-model:current-page="pagination.page"
              v-model:page-size="pagination.pageSize"
              :total="pagination.total"
              :page-sizes="[10, 20, 50]"
              layout="total, sizes, prev, pager, next, jumper"
              @size-change="handleSizeChange"
              @current-change="handlePageChange"
            />
          </div>
        </section>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import PageHeader from '@/components/ui/PageHeader.vue'
import StatusBadge from '@/components/ui/StatusBadge.vue'
import { getCorrectList, getCorrectProgress, publishScores } from '@/api/correct'
import { getExamManageList } from '@/api/system'

const router = useRouter()
const loading = ref(false)
const examLoading = ref(false)
const publishing = ref(false)
const examList = ref([])
const currentExamId = ref(null)
const correctList = ref([])
const correctProgress = ref(null)

const currentExamName = computed(() => {
  const exam = examList.value.find((item) => item.exam_id === currentExamId.value)
  return exam ? exam.exam_name : '请选择考试'
})

const currentExamStatus = computed(() => {
  const exam = examList.value.find((item) => item.exam_id === currentExamId.value)
  return exam ? exam.exam_status : ''
})

const sortedCorrectList = computed(() => {
  return [...correctList.value].sort((a, b) => {
    const aScored = a.existing_score !== null && a.existing_score !== undefined
    const bScored = b.existing_score !== null && b.existing_score !== undefined
    if (aScored && !bScored) return 1
    if (!aScored && bScored) return -1
    return 0
  })
})

const progressPercentage = computed(() => {
  if (!correctProgress.value?.total) return 0
  return Math.round(correctProgress.value.progress * 100)
})

const hasCorrectorProgress = computed(() => {
  return Object.keys(correctProgress.value?.corrector_progress || {}).length > 0
})

const pagination = reactive({ page: 1, pageSize: 10, total: 0 })

const examStatusMap = {
  not_started: '未开始',
  normal: '进行中',
  ongoing: '进行中',
  ended: '已结束',
  closed: '已关闭',
}

function examStatusText(status) {
  return examStatusMap[status] || status || '未知'
}

function badgeStatus(status) {
  return status === 'ongoing' ? 'normal' : status
}

async function loadExamList() {
  examLoading.value = true
  try {
    const res = await getExamManageList({ page: 1, size: 50 })
    examList.value = res.list || []

    const savedExamId = sessionStorage.getItem('correctSelectedExam')
    if (savedExamId) {
      const savedId = parseInt(savedExamId, 10)
      const found = examList.value.find((item) => item.exam_id === savedId)
      if (found) {
        currentExamId.value = savedId
        await Promise.all([loadCorrectList(), loadCorrectProgress()])
        return
      }
    }

    if (examList.value.length > 0 && !currentExamId.value) {
      currentExamId.value = examList.value[0].exam_id
      await Promise.all([loadCorrectList(), loadCorrectProgress()])
    }
  } catch (error) {
    console.error('加载考试列表失败', error)
    ElMessage.error('加载考试列表失败，请检查网络或联系管理员')
  } finally {
    examLoading.value = false
  }
}

function selectExam(exam) {
  currentExamId.value = exam.exam_id
  sessionStorage.setItem('correctSelectedExam', String(exam.exam_id))
  pagination.page = 1
  loadCorrectList()
  loadCorrectProgress()
}

async function loadCorrectList() {
  if (!currentExamId.value) return

  loading.value = true
  try {
    const params = {
      exam_id: currentExamId.value,
      page: pagination.page,
      size: pagination.pageSize,
    }
    const res = await getCorrectList(params)
    correctList.value = res.list || []
    pagination.total = res.total || 0
  } catch (error) {
    console.error('加载批改列表失败', error)
    ElMessage.error('加载批改列表失败')
    correctList.value = []
    pagination.total = 0
  } finally {
    loading.value = false
  }
}

async function loadCorrectProgress() {
  if (!currentExamId.value) return
  try {
    correctProgress.value = await getCorrectProgress(currentExamId.value)
  } catch (error) {
    console.error('加载批改进度失败', error)
  }
}

function truncateText(text, maxLen) {
  if (!text) return ''
  return text.length > maxLen ? `${text.substring(0, maxLen)}...` : text
}

function handlePreviewJump(item) {
  ElMessage.info(`请在列表中查找答题ID #${item.answer_id}`)
}

function hasCorrected(row) {
  return row.existing_score !== null && row.existing_score !== undefined
}

function handleCorrect(row) {
  sessionStorage.setItem('correctSelectedExam', String(currentExamId.value))
  const nextList = sortedCorrectList.value.map((item) => ({
    answer_id: item.answer_id,
    examiner_name: item.examiner_name || '',
    question_title: item.question_title || '',
    user_answer: item.user_answer || '',
    current_total_score: item.current_total_score || 0,
    standard_answer: item.standard_answer || null,
    existing_score: item.existing_score,
    existing_remark: item.existing_remark || '',
  }))
  sessionStorage.setItem('correctNextList', JSON.stringify(nextList))
  router.push({
    path: '/admin/correct-do',
    query: {
      answerId: row.answer_id,
      examId: currentExamId.value,
      examinerName: row.examiner_name || '',
      questionTitle: row.question_title || '',
      userAnswer: row.user_answer || '',
      currentTotalScore: row.current_total_score || 0,
      standardAnswer: row.standard_answer
        ? encodeURIComponent(JSON.stringify(row.standard_answer))
        : '',
      existingScore: hasCorrected(row) ? row.existing_score : undefined,
      existingRemark: row.existing_remark || undefined,
    },
  })
}

function handleSizeChange() {
  pagination.page = 1
  loadCorrectList()
}

function handlePageChange() {
  loadCorrectList()
}

async function handlePublish() {
  if (!currentExamId.value) {
    ElMessage.warning('请先选择一场考试')
    return
  }
  try {
    await ElMessageBox.confirm(
      '发布后无法再修改分数，确定要发布当前考试的所有批改成绩吗？',
      '发布成绩',
      {
        confirmButtonText: '确定发布',
        cancelButtonText: '取消',
        type: 'warning',
      },
    )
  } catch {
    return
  }

  publishing.value = true
  try {
    await publishScores(currentExamId.value)
    ElMessage.success('成绩发布成功')
    await loadCorrectProgress()
  } catch (error) {
    console.error('发布成绩失败', error)
  } finally {
    publishing.value = false
  }
}

onMounted(() => {
  loadExamList()
})
</script>

<style scoped>
.correct-page {
  width: 100%;
  max-width: none;
}

.correction-workspace {
  display: grid;
  grid-template-columns: 276px minmax(0, 1fr);
  gap: 20px;
  align-items: start;
}

.exam-archive {
  position: sticky;
  top: calc(var(--header-height) + 20px);
  max-height: calc(100vh - var(--header-height) - 40px);
  overflow: hidden auto;
}

.archive-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px;
  border-bottom: 1px solid var(--line);
}

.panel-eyebrow {
  display: block;
  margin-bottom: 5px;
  color: var(--ink-500);
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.17em;
}

.archive-heading h2,
.current-exam h2,
.table-panel__header h2 {
  margin: 0;
  font-family: var(--font-display);
  font-weight: 700;
}

.archive-heading h2 {
  font-size: 18px;
}

.archive-count {
  padding: 2px 8px;
  color: var(--ink-600);
  background: var(--surface-muted);
  border: 1px solid var(--line);
  border-radius: 999px;
  font-size: 11px;
}

.exam-items {
  display: grid;
  gap: 8px;
  padding: 12px;
}

.exam-item {
  position: relative;
  display: flex;
  width: 100%;
  min-width: 0;
  flex-direction: column;
  gap: 10px;
  padding: 14px;
  color: var(--ink-800);
  background: transparent;
  border: 1px solid transparent;
  border-radius: var(--radius-sm);
  cursor: pointer;
  text-align: left;
  transition: background-color 160ms ease, border-color 160ms ease;
}

.exam-item:hover {
  background: var(--surface-muted);
  border-color: var(--line);
}

.exam-item.is-active {
  background: var(--accent-soft);
  border-color: #e9cec5;
}

.exam-item.is-active::before {
  position: absolute;
  inset: 12px auto 12px -1px;
  width: 3px;
  background: var(--accent);
  border-radius: 0 2px 2px 0;
  content: '';
}

.exam-item__topline,
.exam-item__meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.exam-file-number {
  color: var(--ink-500);
  font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
  font-size: 9px;
  letter-spacing: 0.08em;
}

.exam-item strong {
  display: -webkit-box;
  overflow: hidden;
  color: var(--ink-950);
  font-size: 13px;
  font-weight: 600;
  line-height: 1.55;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

.exam-item__meta {
  justify-content: flex-start;
  color: var(--ink-600);
  font-size: 11px;
}

.exam-item__meta span + span::before {
  margin-right: 8px;
  color: var(--line-strong);
  content: '·';
}

.exam-loading {
  display: grid;
  gap: 20px;
  padding: 18px 20px;
}

.exam-loading :deep(.el-skeleton) {
  padding: 0;
}

.correction-main {
  display: grid;
  min-width: 0;
  gap: 16px;
}

.exam-overview {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(240px, 340px);
  gap: 28px;
  align-items: center;
  padding: 22px 24px;
}

.current-exam__title {
  display: flex;
  align-items: center;
  gap: 12px;
}

.current-exam h2 {
  overflow: hidden;
  font-size: 21px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.current-exam p {
  margin: 7px 0 0;
  color: var(--ink-600);
  font-size: 12px;
}

.progress-summary__heading,
.progress-summary__meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.progress-summary__heading {
  margin-bottom: 8px;
  color: var(--ink-700);
  font-size: 12px;
}

.progress-summary__heading strong {
  color: var(--accent);
  font-size: 20px;
}

.progress-summary__meta {
  margin-top: 8px;
  color: var(--ink-600);
  font-size: 11px;
}

.progress-summary__meta strong {
  color: var(--ink-900);
}

.text-action {
  padding: 0;
  color: var(--accent);
  background: none;
  border: 0;
  cursor: pointer;
  font-size: 11px;
}

.progress-placeholder {
  display: flex;
  flex-direction: column;
  padding-left: 24px;
  color: var(--ink-500);
  border-left: 1px solid var(--line);
  font-size: 11px;
}

.progress-placeholder strong {
  margin-top: 4px;
  color: var(--ink-700);
  font-size: 14px;
}

.corrector-progress-list {
  display: grid;
  gap: 14px;
}

.corrector-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  font-size: 12px;
}

.preview-panel {
  padding: 14px 18px;
  background: var(--amber-soft);
  border: 1px solid #ebdfc9;
  border-radius: var(--radius-md);
}

.preview-heading {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 10px;
}

.preview-heading strong {
  color: var(--amber);
  font-size: 12px;
}

.preview-heading span {
  color: var(--ink-600);
  font-size: 10px;
}

.preview-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.preview-item {
  padding: 4px 10px;
  color: var(--ink-800);
  background: rgba(255, 254, 251, 0.72);
  border: 1px solid #e5d5b9;
  border-radius: 999px;
  cursor: pointer;
  font-size: 11px;
}

.preview-item:hover {
  color: var(--accent-dark);
  border-color: var(--accent);
}

.preview-item span {
  margin-right: 4px;
  color: var(--amber);
  font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
}

.table-panel__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 18px 20px;
  border-bottom: 1px solid var(--line);
}

.table-panel__header h2 {
  font-size: 16px;
}

.table-panel__header p {
  margin: 3px 0 0;
  color: var(--ink-600);
  font-size: 11px;
}

.table-legend {
  display: flex;
  gap: 14px;
  color: var(--ink-600);
  font-size: 10px;
}

.table-legend span {
  display: flex;
  align-items: center;
  gap: 5px;
}

.legend-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
}

.legend-dot.is-pending {
  background: var(--amber);
}

.legend-dot.is-done {
  background: var(--jade);
}

.record-id {
  color: var(--ink-500);
  font-size: 12px;
}

.person-name {
  color: var(--ink-900);
  font-weight: 600;
}

.answer-preview {
  color: var(--ink-600);
  font-size: 12px;
}

.score-data {
  color: var(--ink-950);
  font-size: 15px;
  font-weight: 700;
}

.correct-button {
  min-width: 76px;
}

.pagination-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 16px 20px;
  border-top: 1px solid var(--line);
}

.pagination-caption {
  color: var(--ink-500);
  font-size: 10px;
  letter-spacing: 0.08em;
}

@media (max-width: 1180px) {
  .correction-workspace {
    grid-template-columns: 236px minmax(0, 1fr);
  }

  .exam-overview {
    grid-template-columns: 1fr;
    gap: 18px;
  }

  .progress-placeholder {
    padding: 0;
    border: 0;
  }

  .pagination-caption {
    display: none;
  }

  .pagination-bar {
    justify-content: flex-end;
    overflow-x: auto;
  }
}

@media (max-width: 960px) {
  .correction-workspace {
    grid-template-columns: 1fr;
  }

  .exam-archive {
    position: static;
    max-height: 340px;
  }

  .exam-items {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 640px) {
  .exam-items {
    grid-template-columns: 1fr;
  }

  .exam-overview {
    padding: 18px;
  }

  .current-exam__title {
    align-items: flex-start;
    flex-direction: column;
    gap: 8px;
  }

  .current-exam h2 {
    max-width: 100%;
    font-size: 18px;
    white-space: normal;
  }

  .table-panel__header {
    align-items: flex-start;
  }

  .table-legend {
    display: none;
  }

  .progress-summary__meta {
    flex-wrap: wrap;
  }

  .pagination-bar {
    padding: 14px 12px;
  }
}
</style>
