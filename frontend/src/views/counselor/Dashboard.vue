<template>
  <div class="app-page dashboard">
    <header class="dashboard-intro">
      <div class="intro-copy">
        <h1>{{ greeting }}，{{ userName }}</h1>
        <p>{{ todayLabel }} · 从最近的一场考试开始，或继续积累今天的练习。</p>
      </div>
    </header>

    <section class="priority-grid">
      <article class="next-exam-card">
        <div class="card-topline">
          <span>下一场考试</span>
          <StatusBadge v-if="nextExam" :status="nextExam.rawStatus" :label="nextExam.statusText" />
        </div>

        <template v-if="nextExam">
          <div class="next-exam-main">
            <p class="exam-date">{{ nextExam.dateLabel }}</p>
            <h2>{{ nextExam.title }}</h2>
            <p class="exam-meta">
              <span>{{ nextExam.timeLabel }}</span>
              <span v-if="nextExam.examId">考试编号 {{ nextExam.examId }}</span>
            </p>
          </div>
          <div class="card-footer">
            <span>{{ nextExamHint }}</span>
            <el-button
              v-if="nextExam.canEnter"
              type="primary"
              @click="$emit('enterExam', nextExam.examId)"
            >
              进入考试
            </el-button>
            <span v-else class="waiting-note">开放入场后将在此显示入口</span>
          </div>
        </template>

        <template v-else>
          <div class="next-exam-empty">
            <span class="empty-mark" aria-hidden="true">静</span>
            <div>
              <h2>暂无待参加的考试</h2>
              <p>新的考试安排发布后，会出现在这里。</p>
            </div>
          </div>
          <div class="card-footer">
            <span>可先通过日常练习巩固知识。</span>
            <el-button @click="$emit('navigate', 'practice')">开始练习</el-button>
          </div>
        </template>
      </article>

      <section class="study-summary surface-panel" aria-labelledby="summary-heading">
        <div class="summary-heading">
          <div>
            <h2 id="summary-heading">学习概览</h2>
          </div>
          <span class="summary-period">当前全部记录</span>
        </div>

        <div class="metric-grid">
          <div class="metric">
            <span class="metric-label">考试总数</span>
            <strong class="mono-data">{{ totalExamCount }}</strong>
            <small>场已发布考试</small>
          </div>
          <div class="metric">
            <span class="metric-label">已出成绩</span>
            <strong class="mono-data">{{ scoredExamCount }}</strong>
            <small>场已有结果</small>
          </div>
          <div class="metric">
            <span class="metric-label">平均得分</span>
            <strong class="mono-data">{{ averageScore ?? '—' }}</strong>
            <small>{{ averageScore === null ? '暂无成绩' : '分' }}</small>
          </div>
        </div>

        <div class="summary-note">
          <el-icon :size="16"><DataLine /></el-icon>
          <span>概览数据根据当前考试成绩实时汇总，不使用模拟数据。</span>
        </div>
      </section>
    </section>

    <section class="quick-section" aria-labelledby="quick-heading">
      <div class="section-heading">
        <div>
          <h2 id="quick-heading">常用入口</h2>
        </div>
      </div>

      <div class="quick-grid">
        <button
          v-for="entry in entries"
          :key="entry.target"
          type="button"
          class="quick-card"
          @click="$emit('navigate', entry.target)"
        >
          <span class="quick-icon"><el-icon :size="22"><component :is="entry.icon" /></el-icon></span>
          <span class="quick-copy">
            <strong>{{ entry.title }}</strong>
            <small>{{ entry.description }}</small>
          </span>
          <el-icon class="quick-arrow" :size="16"><ArrowRight /></el-icon>
        </button>
      </div>
    </section>

    <section class="recent-section surface-panel surface-panel--flush" aria-labelledby="recent-heading">
      <div class="recent-heading">
        <div>
          <h2 id="recent-heading">最近考试</h2>
        </div>
        <el-button link type="primary" @click="$emit('navigate', 'exam')">查看全部考试</el-button>
      </div>

      <div v-if="recentExams.length" class="recent-list">
        <article v-for="exam in recentExams" :key="exam.examId || exam.title" class="recent-item">
          <div class="recent-date">
            <strong class="mono-data">{{ exam.dayLabel }}</strong>
            <span>{{ exam.monthLabel }}</span>
          </div>
          <div class="recent-copy">
            <strong>{{ exam.title }}</strong>
            <span>{{ exam.timeLabel }}</span>
          </div>
          <StatusBadge :status="exam.rawStatus" :label="exam.statusText" />
          <div class="recent-score">
            <span>成绩</span>
            <strong class="mono-data">{{ exam.score ?? '—' }}</strong>
          </div>
          <el-button
            v-if="exam.canEnter"
            type="primary"
            plain
            size="small"
            @click="$emit('enterExam', exam.examId)"
          >
            进入
          </el-button>
          <span v-else class="recent-placeholder">—</span>
        </article>
      </div>
      <el-empty v-else description="暂无考试记录" :image-size="88" />
    </section>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import {
  ArrowRight,
  DataLine,
  DataAnalysis,
  Document,
  EditPen,
  StarFilled,
} from '@element-plus/icons-vue'
import StatusBadge from '@/components/ui/StatusBadge.vue'

const props = defineProps({
  userName: { type: String, default: '辅导员' },
  examList: { type: Array, default: () => [] },
  examScores: { type: Object, default: () => ({}) },
})

defineEmits(['navigate', 'enterExam'])

const statusMap = {
  not_started: '未开始',
  normal: '进行中',
  ongoing: '进行中',
  ended: '已结束',
  closed: '已关闭',
  submitted: '已提交',
}

const todayLabel = computed(() => {
  const now = new Date()
  const weekDays = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
  return `${now.getFullYear()}年${now.getMonth() + 1}月${now.getDate()}日 ${weekDays[now.getDay()]}`
})

const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour < 6) return '夜深了'
  if (hour < 11) return '早上好'
  if (hour < 14) return '中午好'
  if (hour < 18) return '下午好'
  return '晚上好'
})

function examIdOf(exam) {
  return exam.exam_id ?? exam.id
}

function startDate(exam) {
  const raw = exam.start_time || exam.time
  const date = raw ? new Date(raw) : null
  return date && !Number.isNaN(date.getTime()) ? date : null
}

function dateParts(date) {
  if (!date) return { dateLabel: '时间待定', timeLabel: '具体时间以通知为准', dayLabel: '--', monthLabel: '' }
  return {
    dateLabel: `${date.getMonth() + 1} 月 ${date.getDate()} 日`,
    timeLabel: `${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`,
    dayLabel: String(date.getDate()).padStart(2, '0'),
    monthLabel: `${date.getMonth() + 1} 月`,
  }
}

function canEnter(exam) {
  const status = exam.exam_status || exam.status
  if (status === 'normal' || status === 'ongoing') return true
  if (status !== 'not_started') return false
  const start = startDate(exam)
  if (!start) return false
  const diff = start.getTime() - Date.now()
  return diff > 0 && diff <= 10 * 60 * 1000
}

const normalizedExams = computed(() => {
  return props.examList.map((exam) => {
    const date = startDate(exam)
    const parts = dateParts(date)
    const examId = examIdOf(exam)
    const rawStatus = exam.exam_status || exam.status || ''
    return {
      examId,
      title: exam.exam_name || exam.name || exam.title || '未命名考试',
      rawStatus,
      statusText: statusMap[rawStatus] || rawStatus || '未知',
      canEnter: canEnter(exam),
      ...parts,
      timestamp: date ? date.getTime() : Number.POSITIVE_INFINITY,
    }
  })
})

const nextExam = computed(() => {
  const candidates = normalizedExams.value
    .filter((exam) => ['not_started', 'normal', 'ongoing'].includes(exam.rawStatus))
    .sort((a, b) => a.timestamp - b.timestamp)
  return candidates[0] || null
})

const nextExamHint = computed(() => {
  if (!nextExam.value) return ''
  if (nextExam.value.canEnter) return '考试入口现已开放，请按时进入。'
  if (nextExam.value.rawStatus === 'not_started') return '开考前 10 分钟开放入场。'
  return '请留意考试安排。'
})

const recentExams = computed(() => {
  return [...normalizedExams.value]
    .sort((a, b) => {
      if (a.timestamp === b.timestamp) return (b.examId || 0) - (a.examId || 0)
      return b.timestamp - a.timestamp
    })
    .slice(0, 6)
    .map((exam) => {
      const score = props.examScores[exam.examId]?.score
      return { ...exam, score: score ?? null }
    })
})

const scoreValues = computed(() => {
  return Object.values(props.examScores)
    .map((item) => item?.score)
    .filter((score) => typeof score === 'number')
})

const totalExamCount = computed(() => props.examList.length)
const scoredExamCount = computed(() => scoreValues.value.length)
const averageScore = computed(() => {
  if (!scoreValues.value.length) return null
  const total = scoreValues.value.reduce((sum, score) => sum + score, 0)
  return Math.round((total / scoreValues.value.length) * 10) / 10
})

const entries = [
  {
    target: 'practice',
    title: '日常练习',
    description: '随机抽取题目，持续巩固知识',
    icon: EditPen,
  },
  {
    target: 'collection',
    title: '我的收藏',
    description: '回看已收藏的题目与解析',
    icon: StarFilled,
  },
  {
    target: 'exam',
    title: '考试中心',
    description: '查看考试安排与入场状态',
    icon: Document,
  },
  {
    target: 'score',
    title: '我的成绩',
    description: '查看结果与各题得分明细',
    icon: DataAnalysis,
  },
]
</script>

<style scoped>
.dashboard {
  display: grid;
  gap: 28px;
}

.dashboard-intro {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 28px;
}

.dashboard-intro h1 {
  margin: 0 0 8px;
  font-family: var(--font-display);
  font-size: clamp(25px, 2.6vw, 32px);
  line-height: 1.4;
  letter-spacing: 0.01em;
}

.dashboard-intro p {
  margin: 0;
  color: var(--ink-600);
}

.priority-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(300px, 0.65fr);
  gap: 20px;
}

.next-exam-card {
  position: relative;
  display: flex;
  min-height: 292px;
  flex-direction: column;
  overflow: hidden;
  padding: 26px 28px;
  color: #ffffff;
  background: var(--gradient-banner);
  border-radius: var(--radius-md);
  box-shadow: 0 16px 34px rgba(13, 40, 88, 0.22);
}

.next-exam-card::before {
  position: absolute;
  inset: 0 0 0 40%;
  background-image: url('../../assets/登录背景.png');
  background-repeat: no-repeat;
  background-position: 100% 66%;
  background-size: 178% auto;
  opacity: 0.18;
  mix-blend-mode: screen;
  filter: grayscale(1) contrast(0.86) brightness(1.18);
  content: '';
  pointer-events: none;
  -webkit-mask-image: linear-gradient(90deg, transparent 0%, #000 48%);
  mask-image: linear-gradient(90deg, transparent 0%, #000 48%);
}

.next-exam-card::after {
  position: absolute;
  right: -70px;
  top: -90px;
  width: 260px;
  height: 260px;
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 50%;
  box-shadow: 0 0 0 32px rgba(255, 255, 255, 0.05), 0 0 0 64px rgba(255, 255, 255, 0.03);
  content: '';
  pointer-events: none;
}

.card-topline {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 27px;
  color: rgba(233, 246, 253, 0.72);
  font-size: 11px;
  letter-spacing: 0.1em;
}

.next-exam-main {
  position: relative;
  z-index: 1;
  flex: 1;
}

.exam-date {
  margin: 0 0 5px;
  color: #bfe6fb;
  font-size: 12px;
  font-weight: 600;
}

.next-exam-main h2 {
  max-width: 650px;
  margin: 0 0 10px;
  font-family: var(--font-display);
  font-size: clamp(22px, 2.5vw, 30px);
  line-height: 1.45;
}

.exam-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 20px;
  margin: 0;
  color: rgba(233, 246, 253, 0.72);
  font-size: 12px;
}

.exam-meta span + span::before {
  margin-right: 20px;
  color: rgba(233, 246, 253, 0.3);
  content: '·';
}

.card-footer {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-top: 18px;
  padding-top: 17px;
  color: rgba(233, 246, 253, 0.72);
  border-top: 1px solid rgba(255, 255, 255, 0.16);
  font-size: 11px;
}

.next-exam-card :deep(.el-button--primary) {
  --el-button-bg-color: #ffffff;
  --el-button-border-color: #ffffff;
  --el-button-text-color: var(--brand-800);
  --el-button-hover-bg-color: #eaf5fc;
  --el-button-hover-border-color: #eaf5fc;
  --el-button-hover-text-color: var(--brand-900);
  box-shadow: none;
}

.next-exam-empty {
  position: relative;
  z-index: 1;
  display: flex;
  flex: 1;
  align-items: center;
  gap: 20px;
}

.empty-mark {
  display: grid;
  width: 64px;
  height: 64px;
  flex: 0 0 auto;
  color: rgba(233, 246, 253, 0.6);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 50%;
  font-family: var(--font-display);
  font-size: 21px;
  place-items: center;
}

.next-exam-empty h2 {
  margin: 0 0 5px;
  font-family: var(--font-display);
  font-size: 22px;
}

.next-exam-empty p {
  margin: 0;
  color: rgba(233, 246, 253, 0.66);
  font-size: 12px;
}

.waiting-note {
  color: rgba(233, 246, 253, 0.66);
}

.study-summary {
  display: flex;
  flex-direction: column;
  padding: 24px;
}

.summary-heading {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 20px;
}

.summary-heading h2 {
  margin: 5px 0 0;
  font-family: var(--font-display);
  font-size: 19px;
}

.summary-period {
  padding-top: 2px;
  color: var(--ink-500);
  font-size: 10px;
}

.metric-grid {
  display: grid;
  flex: 1;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0;
  align-items: center;
}

.metric {
  display: flex;
  min-width: 0;
  flex-direction: column;
  padding: 4px 14px;
  border-right: 1px solid var(--line);
}

.metric:first-child {
  padding-left: 0;
}

.metric:last-child {
  padding-right: 0;
  border-right: 0;
}

.metric-label {
  color: var(--ink-600);
  font-size: 11px;
}

.metric strong {
  margin: 6px 0 2px;
  color: var(--ink-950);
  font-family: var(--font-display);
  font-size: 27px;
  line-height: 1.1;
}

.metric small {
  color: var(--ink-500);
  font-size: 9px;
}

.summary-note {
  display: flex;
  align-items: flex-start;
  gap: 7px;
  margin-top: 20px;
  padding-top: 13px;
  color: var(--ink-500);
  border-top: 1px solid var(--line);
  font-size: 10px;
  line-height: 1.6;
}

.summary-note .el-icon {
  flex: 0 0 auto;
  margin-top: 1px;
}

.quick-section .section-heading {
  margin-bottom: 13px;
}

.quick-section .section-heading h2 {
  margin-top: 5px;
}

.quick-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
}

.quick-card {
  display: flex;
  min-width: 0;
  align-items: center;
  gap: 12px;
  padding: 17px;
  color: var(--ink-900);
  text-align: left;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: transform 180ms var(--ease-out), border-color 180ms ease, box-shadow 180ms ease;
}

.quick-card:hover {
  transform: translateY(-2px);
  border-color: var(--brand-200);
  box-shadow: var(--shadow-sm);
}

.quick-icon {
  display: grid;
  width: 42px;
  height: 42px;
  flex: 0 0 auto;
  color: var(--accent);
  background: var(--accent-soft);
  border-radius: 9px 9px 9px 3px;
  place-items: center;
}

.quick-copy {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
}

.quick-copy strong {
  font-size: 13px;
}

.quick-copy small {
  overflow: hidden;
  margin-top: 3px;
  color: var(--ink-600);
  font-size: 10px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.quick-arrow {
  flex: 0 0 auto;
  color: var(--ink-500);
}

.recent-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 20px 22px;
  border-bottom: 1px solid var(--line);
}

.recent-heading h2 {
  margin: 5px 0 0;
  font-family: var(--font-display);
  font-size: 19px;
}

.recent-list {
  display: grid;
}

.recent-item {
  display: grid;
  grid-template-columns: 50px minmax(0, 1fr) auto 70px 76px;
  align-items: center;
  gap: 18px;
  padding: 15px 22px;
  border-bottom: 1px solid var(--line);
}

.recent-item:last-child {
  border-bottom: 0;
}

.recent-item:hover {
  background: var(--surface-muted);
}

.recent-date {
  display: flex;
  align-items: baseline;
  gap: 4px;
  color: var(--ink-500);
  font-size: 9px;
}

.recent-date strong {
  color: var(--ink-800);
  font-family: var(--font-display);
  font-size: 20px;
}

.recent-copy {
  display: flex;
  min-width: 0;
  flex-direction: column;
}

.recent-copy strong {
  overflow: hidden;
  font-size: 13px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.recent-copy span {
  margin-top: 2px;
  color: var(--ink-500);
  font-size: 10px;
}

.recent-score {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
}

.recent-score span {
  color: var(--ink-500);
  font-size: 9px;
}

.recent-score strong {
  font-family: var(--font-display);
  font-size: 19px;
}

.recent-placeholder {
  color: var(--ink-500);
  text-align: center;
}

@media (max-width: 1120px) {
  .priority-grid {
    grid-template-columns: 1fr;
  }

  .quick-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .study-summary {
    min-height: 220px;
  }
}

@media (max-width: 760px) {
  .dashboard {
    gap: 22px;
  }

  .intro-seal {
    display: none;
  }

  .next-exam-card {
    min-height: 270px;
    padding: 21px;
  }

  .quick-grid {
    grid-template-columns: 1fr;
  }

  .recent-item {
    grid-template-columns: 42px minmax(0, 1fr) auto;
    gap: 11px;
    padding: 13px 16px;
  }

  .recent-score {
    align-items: flex-end;
  }

  .recent-item :deep(.status-badge) {
    display: none;
  }

  .recent-item > .el-button,
  .recent-placeholder {
    display: none;
  }
}

@media (max-width: 480px) {
  .metric-grid {
    grid-template-columns: 1fr;
    gap: 10px;
  }

  .metric {
    display: grid;
    grid-template-columns: 1fr auto;
    align-items: baseline;
    padding: 8px 0;
    border-right: 0;
    border-bottom: 1px solid var(--line);
  }

  .metric:last-child {
    border-bottom: 0;
  }

  .metric strong {
    margin: 0;
    font-size: 23px;
  }

  .metric small {
    grid-column: 1 / 2;
  }

  .card-footer {
    align-items: flex-start;
    flex-direction: column;
  }
}
</style>
