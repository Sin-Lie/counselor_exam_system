<template>
  <div class="app-page statistics-page">
    <PageHeader
      eyebrow="EXAMINATION REPORT"
      title="考试统计"
      description="按考试汇总参考、成绩与到考情况，为教学复盘提供清晰的数据底稿。"
    >
      <template #actions>
        <ExcelExport
          v-if="form.examId"
          :key="form.examId"
          :export-url="`/api/score/export/${form.examId}/`"
          :file-name="`成绩统计-${form.examId}`"
          button-text="导出 Excel"
        />
        <el-button v-else disabled>导出 Excel</el-button>
      </template>
    </PageHeader>

    <section class="filter-panel surface-panel" aria-label="统计筛选条件">
      <div class="filter-panel__heading">
        <span class="filter-icon"><DataAnalysis /></span>
        <div>
          <h2>统计口径</h2>
          <p>选择考试后自动更新统计结果</p>
        </div>
      </div>
      <el-form :model="form" label-position="top" class="statistics-filter">
        <el-form-item label="考试档案">
          <el-select
            v-model="form.examId"
            :loading="examLoading"
            placeholder="请选择需要统计的考试"
            style="width: 100%"
            @change="loadStatistics"
          >
            <el-option
              v-for="exam in examList"
              :key="exam.exam_id"
              :label="exam.exam_name"
              :value="exam.exam_id"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <div v-if="selectedExam" class="selected-file">
        <span>当前档案</span>
        <StatusBadge
          :status="badgeStatus(selectedExam.exam_status)"
          :label="examStatusText(selectedExam.exam_status)"
        />
      </div>
    </section>

    <el-alert
      v-if="permissionDenied"
      title="暂无统计查看权限"
      description="考试统计仅向超级管理员开放，如需查看请联系系统超级管理员。"
      type="warning"
      :closable="false"
      show-icon
      class="permission-alert"
    />

    <section v-if="loading" class="stats-grid" aria-label="正在加载统计数据">
      <div v-for="index in 4" :key="index" class="stat-card surface-panel">
        <el-skeleton animated>
          <template #template>
            <el-skeleton-item variant="text" style="width: 34%; height: 14px" />
            <el-skeleton-item variant="text" style="width: 58%; height: 42px; margin-top: 20px" />
            <el-skeleton-item variant="text" style="width: 72%; margin-top: 18px" />
          </template>
        </el-skeleton>
      </div>
    </section>

    <template v-else-if="stats && !permissionDenied">
      <section class="report-heading">
        <div>
          <span class="report-heading__eyebrow">STATISTICAL ABSTRACT</span>
          <h2>{{ selectedExam?.exam_name || '考试数据摘要' }}</h2>
        </div>
        <span class="report-heading__note">成绩统计摘要</span>
      </section>

      <section class="stats-grid" aria-label="考试核心指标">
        <article v-for="card in statCards" :key="card.label" class="stat-card surface-panel">
          <div class="stat-card__topline">
            <span class="stat-card__label">{{ card.label }}</span>
            <span class="stat-card__seal" :class="`is-${card.tone}`">{{ card.mark }}</span>
          </div>
          <div class="stat-card__value mono-data">
            {{ card.value }}<small v-if="card.unit">{{ card.unit }}</small>
          </div>
          <p>{{ card.description }}</p>
        </article>
      </section>

      <section class="report-note surface-panel">
        <div class="report-note__mark">注</div>
        <div>
          <h3>数据说明</h3>
          <p>统计结果来源于当前考试的成绩归档；导出文件可用于进一步分析与留存。</p>
        </div>
      </section>
    </template>

    <section v-else-if="!permissionDenied" class="empty-report surface-panel">
      <el-empty
        :description="form.examId ? '暂未获取到统计数据' : '请选择一场考试，生成统计摘要'"
        :image-size="96"
      >
        <template #image>
          <div class="empty-report__illustration" aria-hidden="true">
            <DataAnalysis />
          </div>
        </template>
      </el-empty>
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { DataAnalysis } from '@element-plus/icons-vue'
import ExcelExport from '@/components/ExcelExport.vue'
import PageHeader from '@/components/ui/PageHeader.vue'
import StatusBadge from '@/components/ui/StatusBadge.vue'
import { getExamManageList, getExamStatistics } from '@/api/system'

const loading = ref(false)
const examLoading = ref(false)
const form = reactive({ examId: '' })
const examList = ref([])
const stats = ref(null)
const permissionDenied = ref(false)

const selectedExam = computed(() => {
  return examList.value.find((exam) => exam.exam_id === form.examId)
})

const statCards = computed(() => {
  if (!stats.value) return []
  const passRate = stats.value.pass_rate ?? stats.value.passRate
  return [
    {
      label: '参考人数',
      value: stats.value.total_students ?? stats.value.totalStudents ?? '—',
      unit: '人',
      mark: '考',
      tone: 'ink',
      description: '纳入本次成绩统计的参考人数',
    },
    {
      label: '平均成绩',
      value: stats.value.avg_score ?? stats.value.avgScore ?? '—',
      unit: '分',
      mark: '绩',
      tone: 'accent',
      description: '当前考试有效成绩的平均分值',
    },
    {
      label: '考试及格率',
      value: passRate ?? '—',
      unit: passRate != null ? '%' : '',
      mark: '率',
      tone: 'jade',
      description: '达到及格标准的考生人数占比',
    },
    {
      label: '缺考人数',
      value: stats.value.unattended_count ?? stats.value.absentCount ?? '—',
      unit: '人',
      mark: '勤',
      tone: 'amber',
      description: '当前考试记录中的缺考人数',
    },
  ]
})

onMounted(async () => {
  await loadExamList()
})

async function loadExamList() {
  examLoading.value = true
  try {
    const res = await getExamManageList({ page: 1, size: 50 })
    examList.value = res.list || []
  } catch (error) {
    console.error('加载考试列表失败', error)
  } finally {
    examLoading.value = false
  }
}

async function loadStatistics() {
  if (!form.examId) return
  loading.value = true
  permissionDenied.value = false
  stats.value = null
  try {
    stats.value = await getExamStatistics(form.examId)
  } catch (error) {
    console.error('加载统计数据失败', error)
    const msg = error?.message || ''
    if (msg.includes('权限') || msg.includes('Permission')) {
      permissionDenied.value = true
    }
  } finally {
    loading.value = false
  }
}

function examStatusText(status) {
  return {
    not_started: '未开始',
    ongoing: '进行中',
    ended: '已结束',
    closed: '已关闭',
  }[status] || status || '未知'
}

function badgeStatus(status) {
  return status === 'ongoing' ? 'normal' : status
}
</script>

<style scoped>
.filter-panel {
  display: grid;
  grid-template-columns: minmax(210px, 0.8fr) minmax(260px, 1.4fr) auto;
  gap: 24px;
  align-items: end;
  padding: 20px 22px;
}

.filter-panel__heading {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-bottom: 2px;
}

.filter-icon {
  display: grid;
  width: 38px;
  height: 38px;
  flex: 0 0 auto;
  place-items: center;
  color: var(--accent);
  background: var(--accent-soft);
  border-radius: var(--radius-sm);
}

.filter-icon :deep(svg) {
  width: 19px;
  height: 19px;
}

.filter-panel h2 {
  margin: 0;
  font-family: var(--font-display);
  font-size: 16px;
}

.filter-panel p {
  margin: 2px 0 0;
  color: var(--ink-600);
  font-size: 11px;
}

.statistics-filter :deep(.el-form-item) {
  margin: 0;
}

.statistics-filter :deep(.el-form-item__label) {
  padding-bottom: 5px;
  color: var(--ink-700);
  font-size: 11px;
  font-weight: 600;
}

.selected-file {
  display: flex;
  min-height: 40px;
  align-items: center;
  gap: 8px;
  color: var(--ink-500);
  font-size: 11px;
  white-space: nowrap;
}

.permission-alert {
  margin-top: 18px;
  border: 1px solid #eadbc1;
  border-radius: var(--radius-md);
}

.report-heading {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
  margin: 28px 0 16px;
}

.report-heading__eyebrow {
  display: block;
  margin-bottom: 5px;
  color: var(--ink-500);
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.16em;
}

.report-heading h2 {
  margin: 0;
  font-family: var(--font-display);
  font-size: 20px;
}

.report-heading__note {
  color: var(--ink-500);
  font-size: 11px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
  margin-top: 18px;
}

.report-heading + .stats-grid {
  margin-top: 0;
}

.stat-card {
  position: relative;
  min-width: 0;
  padding: 22px;
  overflow: hidden;
}

.stat-card::before {
  position: absolute;
  inset: 0 auto 0 0;
  width: 3px;
  background: var(--line-strong);
  content: '';
}

.stat-card__topline {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.stat-card__label {
  color: var(--ink-700);
  font-size: 12px;
  font-weight: 600;
}

.stat-card__seal {
  display: grid;
  width: 28px;
  height: 28px;
  place-items: center;
  color: var(--ink-600);
  background: var(--surface-muted);
  border: 1px solid var(--line);
  border-radius: 4px;
  font-family: var(--font-display);
  font-size: 12px;
}

.stat-card__seal.is-accent {
  color: var(--accent);
  background: var(--accent-soft);
  border-color: #ecd2c9;
}

.stat-card__seal.is-jade {
  color: var(--jade);
  background: var(--jade-soft);
  border-color: #d2e4dc;
}

.stat-card__seal.is-amber {
  color: var(--amber);
  background: var(--amber-soft);
  border-color: #ebdfc9;
}

.stat-card__value {
  margin-top: 20px;
  color: var(--ink-950);
  font-family: var(--font-display);
  font-size: clamp(30px, 3vw, 40px);
  font-weight: 700;
  line-height: 1.15;
}

.stat-card__value small {
  margin-left: 5px;
  color: var(--ink-500);
  font-family: var(--font-body);
  font-size: 12px;
  font-weight: 500;
}

.stat-card p {
  margin: 12px 0 0;
  color: var(--ink-600);
  font-size: 11px;
  line-height: 1.6;
}

.stat-card :deep(.el-skeleton) {
  padding: 0;
}

.report-note {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-top: 18px;
  padding: 16px 20px;
  background: var(--surface-muted);
  box-shadow: none;
}

.report-note__mark {
  display: grid;
  width: 32px;
  height: 32px;
  flex: 0 0 auto;
  place-items: center;
  color: var(--ink-600);
  border: 1px solid var(--line-strong);
  border-radius: 50%;
  font-family: var(--font-display);
  font-size: 12px;
}

.report-note h3 {
  margin: 0;
  color: var(--ink-800);
  font-size: 12px;
}

.report-note p {
  margin: 2px 0 0;
  color: var(--ink-600);
  font-size: 11px;
}

.empty-report {
  margin-top: 18px;
  min-height: 320px;
}

.empty-report__illustration {
  display: grid;
  width: 86px;
  height: 86px;
  place-items: center;
  color: var(--ink-500);
  background: var(--surface-muted);
  border: 1px solid var(--line);
  border-radius: 50%;
}

.empty-report__illustration :deep(svg) {
  width: 36px;
  height: 36px;
}

@media (max-width: 1100px) {
  .stats-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 800px) {
  .filter-panel {
    grid-template-columns: 1fr;
    gap: 16px;
    align-items: stretch;
  }

  .selected-file {
    min-height: auto;
  }
}

@media (max-width: 520px) {
  .stats-grid {
    grid-template-columns: 1fr;
    gap: 12px;
  }

  .stat-card {
    padding: 18px;
  }

  .report-heading__note {
    display: none;
  }
}
</style>
