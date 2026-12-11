<template>
  <div class="learning-page practice" v-loading="busy && !session">
    <PageHeader title="日常练习" description="逐题巩固学生信息，或完成整组模拟练习。">
      <template #actions>
        <el-button @click="router.push('/exam-status')">返回工作台</el-button>
        <el-button type="primary" plain @click="router.push('/collection')">我的收藏</el-button>
      </template>
    </PageHeader>

    <div v-if="error" class="learning-error">
      <el-alert :title="error" type="error" :closable="false" show-icon />
      <el-button :disabled="busy" @click="reload">重新载入</el-button>
    </div>

    <div class="practice-steps" aria-label="练习流程">
      <span :aria-current="!session || choosing ? 'step' : undefined">选择练习</span>
      <span :aria-current="session && !choosing && !session.group_finished ? 'step' : undefined">作答</span>
      <span :aria-current="session && !choosing && session.group_finished ? 'step' : undefined">复盘</span>
    </div>

    <div class="learning-grid">
      <el-card v-if="!session || choosing" shadow="never" class="learning-card">
        <template #header><h2>开始练习</h2></template>
        <el-form label-position="top" @submit.prevent="start">
          <el-form-item label="答题方式">
            <el-radio-group v-model="feedback" class="learning-mode-list">
              <el-radio value="immediate" border>
                <strong>日常练习 · 逐题反馈</strong><span>每题提交后查看结果</span>
              </el-radio>
              <el-radio value="deferred" border>
                <strong>模拟练习 · 整组交卷</strong><span>交卷后统一查看结果</span>
              </el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="学生范围">
            <el-radio-group v-model="mode" class="learning-inline-options">
              <el-radio value="random">随机一名学生</el-radio>
              <el-radio value="batch">多人依次练习</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item v-if="mode === 'batch'" label="练习人数">
            <el-input-number v-model="count" :min="1" :max="50" />
          </el-form-item>
          <div class="learning-actions">
            <el-button type="primary" native-type="submit" :loading="busy">开始练习</el-button>
            <el-button v-if="session" :disabled="busy" @click="choosing = false">返回当前练习</el-button>
          </div>
        </el-form>
      </el-card>

      <div v-else class="learning-grid-main">
        <el-card shadow="never" class="learning-card session-card">
          <template #header>
            <div class="learning-card-heading">
              <h2>{{ session.group_finished ? (session.is_finished ? '练习已结束' : '本组复盘') : session.feedback === 'deferred' ? '模拟练习' : '逐题练习' }}</h2>
              <el-button :disabled="busy" @click="choosing = true">新开练习</el-button>
            </div>
          </template>
          <div class="session-meta">
            <strong>{{ session.student_name }}</strong>
            <span>学号 {{ session.student_xid }}</span>
            <el-tag v-if="session.mode === 'batch'" size="small" round>
              第 {{ session.current_index + 1 }} / {{ session.total_count }} 位学生
            </el-tag>
          </div>
          <p v-if="session.previous_summaries.length" class="learning-muted">
            已完成 {{ session.previous_summaries.length }} 位学生，前几组共答对 {{ previousCorrect }} 题
          </p>
          <dl v-if="session.group_finished" class="summary-grid">
            <div><dt>本组作答</dt><dd>{{ session.summary.answered }} / {{ session.summary.total }}</dd></div>
            <div><dt>答对</dt><dd class="result-good">{{ session.summary.correct }}</dd></div>
            <div><dt>答错</dt><dd class="result-error">{{ session.summary.incorrect }}</dd></div>
            <div><dt>简答已作答</dt><dd>{{ session.summary.reviewed }}</dd></div>
          </dl>
        </el-card>

        <PracticeCard
          v-if="currentQuestion && visibleQuestions.length"
          :key="session.session_id + ':' + currentQuestion.question_id"
          v-model="drafts[currentQuestion.question_id]"
          :question="currentQuestion"
          :number="currentIndex + 1"
          :result="currentResult"
          :session-id="session.session_id"
          :can-collect="session.feedback === 'immediate' || session.group_finished"
          :busy="busy"
          :locked="session.group_finished"
          @favorite="toggleFavorite"
        >
          <div class="learning-actions question-controls">
            <div class="learning-actions">
              <el-button :disabled="busy || visibleIndex <= 0" @click="moveQuestion(-1)">上一题</el-button>
              <el-button
                :disabled="busy || visibleIndex < 0 || visibleIndex >= visibleQuestions.length - 1"
                @click="moveQuestion(1)"
              >下一题</el-button>
            </div>
            <div class="learning-actions">
              <template v-if="session.feedback === 'immediate' && !session.group_finished && !currentResult">
                <el-button :disabled="busy" @click="submitCurrent(true)">跳过并看答案</el-button>
                <el-button
                  type="primary" :disabled="!hasDraft(currentQuestion)" :loading="busy" @click="submitCurrent(false)"
                >提交本题</el-button>
              </template>
            </div>
          </div>
        </PracticeCard>
        <el-card v-else-if="session.group_finished" shadow="never" class="learning-card">
          <el-empty :description="reviewFilter === 'incorrect' ? '本组没有错题' : '本组没有未答题'">
            <el-button @click="reviewFilter = 'all'">查看全部题目</el-button>
          </el-empty>
        </el-card>
      </div>

      <aside class="learning-aside" aria-label="练习进度">
        <el-card v-if="session && !choosing" shadow="never" class="learning-card">
          <template #header><h2>答题卡</h2></template>
          <el-radio-group v-if="session.group_finished" v-model="reviewFilter" class="review-filter" size="small" aria-label="复盘范围">
            <el-radio-button value="all">全部</el-radio-button>
            <el-radio-button value="incorrect">只看错题</el-radio-button>
            <el-radio-button value="unanswered">查看未答</el-radio-button>
          </el-radio-group>
          <template v-else>
            <p class="learning-muted">已作答 {{ answered }} / {{ questions.length }} 题</p>
            <el-progress :percentage="answerPercent" :show-text="false" class="learning-progress" />
          </template>
          <div class="question-nav" aria-label="题号导航">
            <button
              v-for="{ question, index } in visibleQuestions" :key="question.question_id"
              type="button" :class="questionButtonType(question, index)"
              :aria-current="index === currentIndex ? 'step' : undefined"
              :aria-label="'第 ' + (index + 1) + ' 题，' + questionState(question).label"
              :disabled="busy" @click="currentIndex = index"
            >{{ index + 1 }}</button>
          </div>
          <div class="question-legend">
            <template v-if="session.group_finished">
              <span><i class="correct"></i>答对</span>
              <span><i class="incorrect"></i>答错</span>
              <span><i class="answered"></i>简答已作答</span>
            </template>
            <span v-else><i class="answered"></i>已作答</span>
            <span><i></i>未作答</span>
          </div>
          <div class="learning-actions session-actions">
            <el-button
              v-if="!session.group_finished && session.feedback === 'deferred'"
              type="primary" :loading="busy" @click="submitGroup"
            >提交整组并复盘</el-button>
            <el-button
              v-if="session.group_finished && !session.is_finished"
              type="primary" :loading="busy" @click="advance"
            >{{ session.mode === 'batch' ? '下一位学生' : '换一位学生' }}</el-button>
            <el-button
              v-if="!session.is_finished && (session.feedback === 'immediate' || session.group_finished)"
              :disabled="busy" @click="finish"
            >结束练习</el-button>
          </div>
        </el-card>

        <el-card v-if="stats" shadow="never" class="learning-card">
          <template #header>
            <div class="learning-card-heading">
              <h2>累计练习进度</h2>
              <el-button link type="danger" :disabled="busy" @click="reset">重置练习进度</el-button>
            </div>
          </template>
          <div class="learning-milestone">
            <el-progress type="circle" :width="84" :stroke-width="7" :percentage="Math.round(stats.progress * 100)" />
            <div>
              <strong>{{ stats.passed_questions }} / {{ stats.total_questions }}</strong>
              <p class="learning-muted">已答对或完成</p>
              <p class="learning-muted">待巩固 {{ stats.redo_count }} 题</p>
            </div>
          </div>
        </el-card>
      </aside>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import PageHeader from '@/components/ui/PageHeader.vue'
import '@/styles/counselor-learning.css'
import PracticeCard from '@/components/PracticeCard.vue'
import {
  addCollection, finishPractice, getPracticeResult, nextPracticePerson, nextQuestionGroup,
  removeCollection, resetPracticeProgress, resumePractice, startBatchPractice, startPractice,
  submitPracticeAnswer,
} from '@/api/practice'

const router = useRouter()
const session = ref(null)
const stats = ref(null)
const error = ref('')
const busy = ref(false)
const choosing = ref(false)
const mode = ref('random')
const feedback = ref('immediate')
const count = ref(10)
const drafts = ref({})
const currentIndex = ref(0)
const reviewFilter = ref('all')
const questions = computed(() => session.value?.questions || [])
const currentQuestion = computed(() => questions.value[currentIndex.value])
const currentResult = computed(() => currentQuestion.value ? resultFor(currentQuestion.value) : null)
const visibleQuestions = computed(() => questions.value
  .map((question, index) => ({ question, index }))
  .filter(({ question }) => {
    if (!session.value.group_finished || reviewFilter.value === 'all') return true
    const result = resultFor(question)
    return reviewFilter.value === 'incorrect'
      ? Boolean(result?.user_answer) && result.is_correct === false
      : !result?.user_answer
  }))
const visibleIndex = computed(() => visibleQuestions.value.findIndex(({ index }) => index === currentIndex.value))
watch(visibleQuestions, (items) => {
  if (items.length && visibleIndex.value === -1) currentIndex.value = items[0].index
})
function moveQuestion(offset) {
  const target = visibleQuestions.value[visibleIndex.value + offset]
  if (target) currentIndex.value = target.index
}
const answered = computed(() => questions.value.filter((question) =>
  resultFor(question) ? !!resultFor(question).user_answer : hasDraft(question),
).length)
const answerPercent = computed(() => questions.value.length
  ? Math.round(answered.value / questions.value.length * 100)
  : 0)
const previousCorrect = computed(() => session.value.previous_summaries.reduce((sum, item) => sum + item.correct, 0))
const draftKey = (id) => 'practice-drafts:' + id

function resultFor(question) {
  return session.value?.results[question.question_id]
}
function questionState(question) {
  const result = resultFor(question)
  if (session.value.group_finished) {
    if (!result?.user_answer) return { style: '', label: '未作答' }
    if (result.is_correct === false) return { style: 'incorrect', label: '答错' }
    if (result.is_correct) return { style: 'correct', label: '答对' }
    return { style: 'answered', label: '简答已作答' }
  }
  return result?.user_answer || (!result && hasDraft(question))
    ? { style: 'answered', label: '已作答' }
    : { style: '', label: '未作答' }
}
function questionButtonType(question, index) {
  return [questionState(question).style, { current: index === currentIndex }]
}
function serialize(answer) {
  return Array.isArray(answer) ? answer.join(',') : String(answer || '').trim()
}
function hasDraft(question) {
  return !!serialize(drafts.value[question.question_id])
}
function apply(data) {
  const oldId = session.value?.session_id
  const newId = data?.session_id
  if (oldId && (oldId !== newId || data?.group_finished)) sessionStorage.removeItem(draftKey(oldId))
  session.value = newId ? data : null
  choosing.value = false
  if (oldId !== newId) {
    reviewFilter.value = 'all'
    try {
      drafts.value = newId && !data.group_finished ? JSON.parse(sessionStorage.getItem(draftKey(newId)) || '{}') : {}
    } catch {
      drafts.value = {}
    }
    const next = questions.value.findIndex((question) => !resultFor(question))
    currentIndex.value = next < 0 ? 0 : next
  }
  if (newId && data.group_finished) sessionStorage.removeItem(draftKey(newId))
  if (data?.message) error.value = data.message
}
watch(drafts, () => {
  if (session.value && !session.value.group_finished) {
    sessionStorage.setItem(draftKey(session.value.session_id), JSON.stringify(drafts.value))
  }
}, { deep: true })

async function run(action) {
  if (busy.value) return
  busy.value = true
  error.value = ''
  try {
    await action()
  } catch (err) {
    error.value = err.response?.data?.msg || err.message || '操作失败，请重试'
  } finally {
    busy.value = false
  }
}
async function loadStats() {
  stats.value = await getPracticeResult()
}
function reload() {
  return run(async () => {
    await loadStats()
    apply(await resumePractice())
  })
}
onMounted(reload)

async function confirm(message) {
  try {
    await ElMessageBox.confirm(message, '确认操作', {
      type: 'warning', confirmButtonText: '确认', cancelButtonText: '取消',
    })
    return true
  } catch {
    return false
  }
}
async function start() {
  if (session.value && !session.value.is_finished && !(await confirm('开始新练习会替换当前会话。已累计的练习进度会保留。'))) return
  await run(async () => {
    const data = { feedback: feedback.value, restart: true }
    apply(mode.value === 'batch' ? await startBatchPractice({ ...data, count: count.value }) : await startPractice(data))
  })
}
function submitCurrent(skip) {
  return run(async () => {
    const question = currentQuestion.value
    const res = await submitPracticeAnswer({
      session_id: session.value.session_id,
      answers: [{ question_id: question.question_id, user_answer: skip ? '' : serialize(drafts.value[question.question_id]) }],
    })
    apply(res.session)
    await loadStats()
  })
}
async function submitGroup() {
  const blank = questions.value.length - answered.value
  if (blank && !(await confirm('还有 ' + blank + ' 题未作答，确定提交整组？'))) return
  await run(async () => {
    const res = await submitPracticeAnswer({
      session_id: session.value.session_id,
      answers: questions.value.map((question) => ({
        question_id: question.question_id, user_answer: serialize(drafts.value[question.question_id]),
      })),
    })
    apply(res.session)
    currentIndex.value = 0
    await loadStats()
  })
}
function advance() {
  return run(async () => {
    const id = session.value.session_id
    apply(session.value.mode === 'batch' ? await nextPracticePerson(id) : await nextQuestionGroup(id))
  })
}
async function finish() {
  if (!session.value.group_finished && !(await confirm('结束本次练习并查看已作答题目？'))) return
  await run(async () => { apply(await finishPractice(session.value.session_id)) })
}
async function reset() {
  if (!(await confirm('清空累计练习进度并结束当前会话？收藏题目会保留。'))) return
  await run(async () => {
    await resetPracticeProgress()
    apply(null)
    await loadStats()
  })
}
function toggleFavorite() {
  return run(async () => {
    const question = currentQuestion.value
    if (question.favorite_id) {
      await removeCollection(question.favorite_id)
      question.favorite_id = null
    } else {
      const result = await addCollection({ session_id: session.value.session_id, question_id: question.question_id })
      question.favorite_id = result.favorite_id
    }
  })
}
</script>
