<template>
  <div class="exam-focus-page">
    <div v-if="loading" class="exam-loading" role="status" aria-live="polite">
      <AppBrand />
      <span class="loading-line" aria-hidden="true"></span>
      <p>正在整理试卷，请稍候</p>
    </div>

    <template v-else-if="questions.length > 0">
      <header class="exam-topbar">
        <div class="exam-identity">
          <AppBrand compact />
          <div class="exam-identity__copy">
            <span class="exam-kicker">FOCUSED ASSESSMENT</span>
            <strong>{{ examTitle }}</strong>
          </div>
        </div>
        <div class="candidate-meta">
          <span class="candidate-label">作答人</span>
          <strong>{{ userName }}</strong>
        </div>
        <div class="exam-clock" :class="{ 'is-warning': timeRemaining <= 300 }" role="timer" aria-label="考试剩余时间">
          <el-icon aria-hidden="true"><Clock /></el-icon>
          <div>
            <span>剩余时间</span>
            <strong class="mono-data">{{ formattedTime }}</strong>
          </div>
        </div>
      </header>

      <main class="exam-layout">
        <aside class="answer-sheet surface-panel" aria-label="答题卡">
          <div class="sheet-heading">
            <div>
              <span class="section-index">ANSWER SHEET</span>
              <h2>答题卡</h2>
            </div>
            <span class="sheet-count mono-data">{{ answeredCount }}/{{ totalQuestions }}</span>
          </div>

          <el-progress
            :percentage="progressPercent"
            :stroke-width="5"
            :show-text="false"
            aria-label="答题完成进度"
          />
          <p class="sheet-summary">共 {{ totalQuestions }} 题，总分 {{ totalScore }} 分</p>

          <div class="question-grid" aria-label="选择题号跳转">
            <button
              v-for="i in totalQuestions"
              :key="i"
              type="button"
              class="question-num-btn"
              :class="getQuestionBtnClass(i)"
              :aria-label="`第 ${i} 题${getQuestionBtnClass(i).answered ? '，已作答' : ''}`"
              :aria-current="i === currentQuestion ? 'step' : undefined"
              @click="goToQuestion(i)"
            >
              {{ i }}
            </button>
          </div>

          <div class="sheet-legend" aria-label="答题卡图例">
            <span><i class="legend-dot is-answered"></i>已作答</span>
            <span><i class="legend-dot"></i>未作答</span>
            <span><i class="legend-dot is-current"></i>当前题</span>
          </div>

          <div class="submit-area">
            <p>提交后将无法修改答案，请先检查答题卡。</p>
            <el-button type="primary" size="large" @click="submitExam()">
              提交试卷
            </el-button>
          </div>
        </aside>

        <section class="question-panel surface-panel" aria-labelledby="current-question-title">
          <div class="question-meta">
            <div class="question-meta__left">
              <span class="question-sequence mono-data">
                QUESTION {{ String(currentQuestion).padStart(2, '0') }}
                <i>/</i> {{ String(totalQuestions).padStart(2, '0') }}
              </span>
              <span class="question-type-tag">{{ getQuestionTypeText(currentQuestionData.question_type) }}</span>
            </div>
            <span class="question-score">{{ currentQuestionData.score || 0 }} 分</span>
          </div>

          <div class="question-body">
            <h1 id="current-question-title" class="question-title">
              {{ currentQuestionData.title || '题目加载中...' }}
            </h1>
            <p class="question-instruction">{{ questionInstruction }}</p>

            <div
              v-if="currentQuestionData.type !== 'essay'"
              class="options-list"
              :role="currentQuestionData.type === 'multi' ? 'group' : 'radiogroup'"
              aria-label="本题选项"
            >
              <button
                v-for="option in options"
                :key="option.key"
                type="button"
                class="option-item"
                :class="{ selected: isOptionSelected(option.key) }"
                :role="currentQuestionData.type === 'multi' ? 'checkbox' : 'radio'"
                :aria-checked="isOptionSelected(option.key)"
                @click="selectOption(option.key)"
              >
                <span class="option-key">{{ option.key }}</span>
                <img
                  v-if="isImagePath(option.text)"
                  :src="getOptionImageUrl(option.text, currentQuestionData.question_id, option.key)"
                  class="option-image"
                  :alt="`选项 ${option.key} 图片`"
                />
                <span v-else class="option-text">{{ option.text }}</span>
                <span class="option-indicator" aria-hidden="true">
                  <el-icon v-if="isOptionSelected(option.key)"><Check /></el-icon>
                </span>
              </button>
            </div>

            <div v-else class="essay-area">
              <label class="essay-label" for="exam-essay-answer">作答区</label>
              <el-input
                id="exam-essay-answer"
                v-model="answers[currentQuestion]"
                type="textarea"
                :rows="10"
                :maxlength="1500"
                placeholder="请在此输入答案，注意条理清晰、表述完整。"
                class="essay-input"
                :show-word-limit="false"
                aria-label="简答题答案"
              />
              <div class="essay-caption">
                <span>答案会在手动保存或交卷时提交</span>
                <span class="mono-data">{{ answers[currentQuestion]?.length || 0 }} / 1500</span>
              </div>
            </div>
          </div>

          <footer class="question-actions">
            <el-button
              class="nav-button"
              :disabled="currentQuestion === 1"
              @click="prevQuestion"
            >
              <el-icon><ArrowLeft /></el-icon>
              上一题
            </el-button>
            <el-button class="save-button" @click="saveCurrentAnswer">
              <el-icon><Finished /></el-icon>
              保存答案
            </el-button>
            <el-button class="nav-button" type="primary" :disabled="isLastQuestion" @click="nextQuestion">
              下一题
              <el-icon><ArrowRight /></el-icon>
            </el-button>
          </footer>
        </section>
      </main>
    </template>

    <div v-else class="exam-empty surface-panel">
      <el-empty description="暂无考试数据">
        <el-button type="primary" @click="goToExamStatus">返回考试列表</el-button>
      </el-empty>
    </div>

    <div
      v-if="hasSubmitted"
      class="exam-result-overlay"
      role="dialog"
      aria-modal="true"
      aria-labelledby="exam-result-title"
    >
      <div class="result-card surface-panel">
        <span class="result-kicker">ASSESSMENT COMPLETE</span>
        <div class="result-icon" aria-hidden="true">
          <el-icon :size="42"><CircleCheckFilled /></el-icon>
        </div>
        <h2 id="exam-result-title">答卷已提交</h2>
        <p class="result-subtitle">本场考试已结束，感谢你认真完成作答。</p>
        <div class="result-score-box">
          <span>客观题得分</span>
          <div><strong class="mono-data">{{ submissionResult.objective_score ?? '--' }}</strong><small>分</small></div>
        </div>
        <p class="result-note">主观题答卷已提交，请等待管理员批改后查看完整成绩。</p>
        <el-button type="primary" size="large" @click="goToExamStatus">返回考试列表</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import {
  enterExam,
  getExamDetail,
  getSavedAnswers,
  saveAnswer,
  submitExam as submitExamAPI,
} from '@/api/exam'
import { useExamStore } from '@/stores/exam'
import { ElMessage, ElEmpty, ElIcon, ElMessageBox } from 'element-plus'
import {
  Loading,
  CircleCheckFilled,
  Clock,
  Check,
  ArrowLeft,
  ArrowRight,
  Finished,
} from '@element-plus/icons-vue'
import { AntiCheatEngine } from '@/utils/antiCheat'
import AppBrand from '@/components/ui/AppBrand.vue'

const router = useRouter()
const route = useRoute()
const examStore = useExamStore()

const userName = computed(() => {
  const userInfo = localStorage.getItem('userInfo')
  if (userInfo) {
    try {
      const info = JSON.parse(userInfo)
      return info.name || info.username || '辅导员'
    } catch {
      return '辅导员'
    }
  }
  return '辅导员'
})

const loading = ref(true)
const examData = ref(null)
const paperId = ref(null)
const questions = ref([])
const totalQuestions = computed(() => questions.value.length)
const totalScore = computed(() => questions.value.reduce((sum, q) => sum + (q.score || 0), 0))
const examTitle = computed(() => examData.value?.exam_name || examData.value?.data?.exam_name || '考试作答')
const currentQuestion = ref(1)
const answers = ref({})
const dontKnowQuestions = ref([])
const collectedQuestions = ref([])
const isCollected = computed(() => collectedQuestions.value.includes(currentQuestion.value))
const timeRemaining = ref(0)
let timerInterval = null
let examEndTime = 0
const hasSubmitted = ref(false)
const submissionResult = ref({})

const formattedTime = computed(() => {
  const minutes = Math.floor(timeRemaining.value / 60)
  const seconds = timeRemaining.value % 60
  return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
})

const currentQuestionData = computed(() => {
  const raw = questions.value[currentQuestion.value - 1]
  if (!raw) return {}
  return {
    ...raw,
    type: raw.question_type,
    content: raw.title,
    answer: raw.correct_answer,
  }
})

const options = computed(() => {
  const q = currentQuestionData.value
  if (q && q.options) {
    return Object.entries(q.options).map(([key, text]) => ({ key, text }))
  }
  return []
})

const answeredCount = computed(() => {
  return Object.values(answers.value).filter((answer) => {
    if (Array.isArray(answer)) return answer.length > 0
    return answer !== undefined && answer !== null && answer !== ''
  }).length
})
const progressPercent = computed(() => {
  return totalQuestions.value ? Math.round((answeredCount.value / totalQuestions.value) * 100) : 0
})
const questionInstruction = computed(() => {
  const instructions = {
    single: '请选择一个最符合题意的选项。',
    multi: '本题为多选题，请选择所有符合题意的选项。',
    multiple: '本题为多选题，请选择所有符合题意的选项。',
    judge: '请判断下列说法是否正确。',
    blank: '请根据题意填写答案。',
    essay: '请完整填写答案，最多 1500 字。',
  }
  return instructions[currentQuestionData.value.type] || '请阅读题干后作答。'
})

function isImagePath(text) {
  if (!text || typeof text !== 'string') return false
  const imageExtensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp']
  const lowerText = text.toLowerCase()
  return imageExtensions.some((ext) => lowerText.endsWith(ext))
}

function getQuestionTypeText(type) {
  const typeMap = {
    single: '单选题',
    multiple: '多选题',
    multi: '多选题',
    judge: '判断题',
    blank: '填空题',
    essay: '问答题',
  }
  return typeMap[type] || type || '未知题型'
}

function getOptionImageUrl(path, questionId, optionKey) {
  const cachedUrl = examStore.getCachedImage(questionId, optionKey, path)
  if (cachedUrl) return cachedUrl
  const cleanPath = path.replace(/^\/?media\//, '')
  return `/media/${cleanPath}`
}

const isLastQuestion = computed(() => currentQuestion.value === totalQuestions.value)
const isPracticeMode = computed(() => route.query.mode === 'practice')
const antiCheatEngine = ref(null)

function setupAntiCheat() {
  antiCheatEngine.value = new AntiCheatEngine({
    maxLeaveCount: 3,
    examStore,
    paperId: paperId.value,
    onLeave: (info) => {
      if (info.isFirst) {
        ElMessage.warning('检测到您离开了考试页面，考试期间请勿切屏！')
      } else {
        ElMessage.warning(`检测到您离开了考试页面！剩余 ${info.remaining} 次机会`)
      }
      examStore.reportException('screen_out', `第${info.count}次切屏`)
    },
    onForceSubmit: () => {
      ElMessage.error('切屏次数过多，考试被强制终止！')
      examStore.reportException('screen_out', '切屏次数达到上限，强制交卷')
      submitExamPaperDirectly()
    },
    onDevtoolsOpen: () => {
      console.warn('检测到开发者工具打开')
      examStore.reportException('devtools_open', '检测到开发者工具')
    },
    onWindowResize: (info) => {
      ElMessage.warning('检测到窗口异常缩放，请保持正常考试状态')
      examStore.reportException('abnormal_resize', `窗口从${info.initialWidth}缩放至${info.currentWidth}`)
    },
    onReFocus: () => {
      if (window._antiCheatConfirming) return
      window._antiCheatConfirming = true
      ElMessageBox.confirm('检测到您刚刚离开了考试页面，请确认是本人作答', '身份确认', {
        confirmButtonText: '是本人作答',
        cancelButtonText: '取消',
        type: 'warning',
        closeOnPressEscape: false,
        closeOnClickModal: false,
      }).then(() => {
        window._antiCheatConfirming = false
        ElMessage.success('已确认，请继续作答')
      }).catch(() => {
        window._antiCheatConfirming = false
        ElMessage.warning('请确保是本人作答，此行为已被记录')
        examStore.reportException('screen_out', '切屏返回未确认身份')
      })
    },
    onFullscreenExit: () => {
      ElMessage.warning('请勿退出全屏')
    },
  })
  antiCheatEngine.value.start()
}

onMounted(async () => {
  const examId = route.query.examId
  if (!examId) {
    ElMessage.error('缺少考试ID')
    router.push('/exam-status')
    return
  }

  try {
    const detailResponse = await getExamDetail(examId)
    if (detailResponse.code === 200) {
      examData.value = detailResponse
      timeRemaining.value = detailResponse.remaining_time || 0
    }

    const response = await enterExam(examId)
    if (response.code === 200) {
      paperId.value = response.paper_id
      let rawQuestions = []
      if (response.question_groups && response.question_groups.length > 0) {
        rawQuestions = response.question_groups.flatMap((group) => group.questions || [])
      } else {
        rawQuestions = response.questions || []
      }
      questions.value = rawQuestions.map((q) => {
        q.type = q.question_type
        q.content = q.title
        return q
      })

      const hasUncachedImage = rawQuestions.some((question) =>
        Object.entries(question.options || {}).some(([key, value]) =>
          isImagePath(value) && !examStore.getCachedImage(question.question_id, key, value),
        ),
      )
      if (hasUncachedImage) {
        await examStore.preloadExamImages(paperId.value, true)
      }

      if (paperId.value) {
        try {
          const savedAnswersResponse = await getSavedAnswers(paperId.value)
          if (savedAnswersResponse.code === 200 && savedAnswersResponse.answers) {
            const restoredAnswers = {}
            Object.keys(savedAnswersResponse.answers).forEach((key) => {
              const answer = savedAnswersResponse.answers[key]
              const questionIndex = questions.value.findIndex((q) => q.question_id === Number(key))
              if (questionIndex !== -1) {
                const questionNumber = questionIndex + 1
                const question = questions.value[questionIndex]
                if (question && question.question_type === 'multi' && typeof answer === 'string') {
                  restoredAnswers[questionNumber] = answer ? answer.split(',') : []
                } else {
                  restoredAnswers[questionNumber] = answer
                }
              }
            })
            answers.value = restoredAnswers
            console.log('已恢复保存的答案:', restoredAnswers)
          }
        } catch (error) {
          console.error('获取已保存答案失败', error)
        }
      }

      startTimer()
      document.addEventListener('visibilitychange', handleVisibilitySync)
      setupAntiCheat()
    } else {
      ElMessage.error(response.msg || '进入考试失败')
      router.push('/exam-status')
    }
  } catch (error) {
    console.error('进入考试失败', error)
    ElMessage.error('进入考试失败，请稍后重试')
    router.push('/exam-status')
  } finally {
    loading.value = false
  }
})

function startTimer() {
  examEndTime = Date.now() + timeRemaining.value * 1000
  timerInterval = setInterval(() => {
    const remaining = Math.max(0, Math.ceil((examEndTime - Date.now()) / 1000))
    timeRemaining.value = remaining
    if (remaining <= 0) {
      clearInterval(timerInterval)
      timerInterval = null
      examEndTime = 0
      ElMessage.warning('考试时间已到，系统将自动提交！')
      submitExam(true)
    }
  }, 500)
}

function handleVisibilitySync() {
  if (document.hidden || !examEndTime) return
  const remaining = Math.max(0, Math.ceil((examEndTime - Date.now()) / 1000))
  timeRemaining.value = remaining
  if (remaining <= 0) {
    if (timerInterval) {
      clearInterval(timerInterval)
      timerInterval = null
    }
    examEndTime = 0
    ElMessage.warning('考试时间已到，系统将自动提交！')
    submitExam(true)
  }
}

function getQuestionBtnClass(index) {
  const isCurrent = index === currentQuestion.value
  const answer = answers.value[index]
  const hasAnswer = Array.isArray(answer)
    ? answer.length > 0
    : answer !== undefined && answer !== null && answer !== ''
  return {
    current: isCurrent,
    answered: hasAnswer && !isCurrent,
    unanswered: !hasAnswer && !isCurrent,
  }
}

function markAsDontKnow() {
  const q = currentQuestion.value
  if (!dontKnowQuestions.value.includes(q)) dontKnowQuestions.value.push(q)
  const correctAnswer = currentQuestionData.value.answer
  ElMessage.info(`正确答案：${correctAnswer}`)
  answers.value[q] = 'WRONG'
  if (!isLastQuestion.value) nextQuestion()
}

function toggleCollect() {
  const q = currentQuestion.value
  const index = collectedQuestions.value.indexOf(q)
  if (index > -1) {
    collectedQuestions.value.splice(index, 1)
    ElMessage.info('已取消收藏')
  } else {
    collectedQuestions.value.push(q)
    ElMessage.success('收藏成功')
  }
}

function goToQuestion(index) {
  currentQuestion.value = index
}

function selectOption(key) {
  const q = currentQuestionData.value
  if (q.type === 'multi') {
    if (!answers.value[currentQuestion.value]) answers.value[currentQuestion.value] = []
    const currentAnswers = answers.value[currentQuestion.value]
    const index = currentAnswers.indexOf(key)
    if (index > -1) currentAnswers.splice(index, 1)
    else currentAnswers.push(key)
    answers.value[currentQuestion.value] = [...currentAnswers]
  } else {
    answers.value[currentQuestion.value] = key
  }
}

function isOptionSelected(key) {
  const answer = answers.value[currentQuestion.value]
  if (Array.isArray(answer)) return answer.includes(key)
  return answer === key
}

async function collectAndSaveAnswers(silent = false) {
  if (!paperId.value) return false
  const answeredList = []
  for (const [questionNum, answer] of Object.entries(answers.value)) {
    if (answer !== undefined && answer !== null && answer !== '') {
      const questionIndex = Number(questionNum) - 1
      const question = questions.value[questionIndex]
      if (question && question.question_id) {
        let formattedAnswer = answer
        if (question.question_type === 'multi' && Array.isArray(answer)) {
          formattedAnswer = [...answer].sort().join(',')
        }
        answeredList.push({ question_id: question.question_id, user_answer: formattedAnswer })
      }
    }
  }

  if (answeredList.length === 0) {
    if (!silent) ElMessage.warning('请先作答后再保存')
    return false
  }

  try {
    const response = await saveAnswer({
      paper_id: paperId.value,
      answers: answeredList,
      save_time: Date.now(),
      reconnect: false,
    })
    if (response.code === 200) {
      if (!silent) ElMessage.success(`已保存 ${answeredList.length} 道题的答案`)
      return true
    }
    if (response.code === 4033) {
      if (!silent) ElMessage.error('考试已交卷，不可保存答案')
      return false
    }
    if (!silent) ElMessage.error(response.msg || '保存答案失败')
    return false
  } catch (error) {
    console.error('批量保存答案失败', error)
    if (!silent) ElMessage.error('保存答案失败，请稍后重试')
    return false
  }
}

async function saveCurrentAnswer() {
  await collectAndSaveAnswers(false)
}

function prevQuestion() {
  if (currentQuestion.value > 1) currentQuestion.value--
}

function nextQuestion() {
  if (!isLastQuestion.value) currentQuestion.value++
}

async function submitExamPaperDirectly() {
  if (timerInterval) {
    clearInterval(timerInterval)
    timerInterval = null
    examEndTime = 0
  }
  if (!paperId.value) return

  try {
    await collectAndSaveAnswers(true)
    const response = await submitExamAPI(paperId.value)
    if (response.code === 200) {
      if (antiCheatEngine.value) {
        antiCheatEngine.value.exitFullscreen()
        antiCheatEngine.value.stop()
      }
      hasSubmitted.value = true
      submissionResult.value = {
        objective_score: response.objective_score ?? response.data?.objective_score ?? 0,
      }
    }
  } catch (error) {
    console.error('强制交卷失败，正在恢复监控', error)
    ElMessage.error('交卷失败，请稍后重试')
    if (!timerInterval) startTimer()
    if (antiCheatEngine.value) {
      antiCheatEngine.value.reset()
      antiCheatEngine.value.start()
    }
  }
}

async function submitExam(skipConfirm) {
  if (skipConfirm === void 0) skipConfirm = false
  try {
    if (!skipConfirm) {
      const unanswered = totalQuestions.value - answeredCount.value
      const message = unanswered > 0
        ? `还有 ${unanswered} 道题未作答。确定提交试卷吗？提交后将无法修改答案。`
        : '确定要提交试卷吗？提交后将无法修改答案。'
      await ElMessageBox.confirm(message, '确认交卷', {
        confirmButtonText: '确认交卷',
        cancelButtonText: '继续检查',
        type: 'warning',
      })
    }

    if (timerInterval) {
      clearInterval(timerInterval)
      timerInterval = null
      examEndTime = 0
    }
    if (!paperId.value) {
      ElMessage.error('缺少试卷ID')
      return
    }

    await collectAndSaveAnswers(true)
    const response = await submitExamAPI(paperId.value)
    if (response.code === 200) {
      if (antiCheatEngine.value) {
        antiCheatEngine.value.exitFullscreen()
        antiCheatEngine.value.stop()
      }
      hasSubmitted.value = true
      submissionResult.value = {
        objective_score: response.objective_score ?? response.data?.objective_score ?? 0,
      }
    } else {
      ElMessage.error(response.msg || '提交考试失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('提交考试失败', error)
      ElMessage.error('提交考试失败，请稍后重试')
    }
  }
}

function goToExamStatus() {
  router.push('/exam-status')
}

onUnmounted(() => {
  if (timerInterval) {
    clearInterval(timerInterval)
    timerInterval = null
  }
  examEndTime = 0
  document.removeEventListener('visibilitychange', handleVisibilitySync)
  if (antiCheatEngine.value) {
    antiCheatEngine.value.stop()
    antiCheatEngine.value = null
  }
  examStore.cleanupImages()
})
</script>

<style scoped>
.exam-focus-page {
  min-height: 100vh;
  min-height: 100dvh;
  color: var(--ink-950);
  background: var(--paper);
}

.exam-loading {
  display: flex;
  min-height: 100vh;
  min-height: 100dvh;
  align-items: center;
  justify-content: center;
  flex-direction: column;
  gap: 24px;
}

.exam-loading p {
  margin: -8px 0 0;
  color: var(--ink-600);
  font-size: 13px;
}

.loading-line {
  position: relative;
  width: 160px;
  height: 2px;
  overflow: hidden;
  background: var(--line);
}

.loading-line::after {
  position: absolute;
  width: 45%;
  height: 100%;
  background: var(--accent);
  content: '';
  animation: loading-slide 1.3s ease-in-out infinite;
}

.exam-topbar {
  position: sticky;
  z-index: 20;
  top: 0;
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto auto;
  min-height: 82px;
  align-items: center;
  gap: 32px;
  padding: 12px clamp(20px, 3vw, 48px);
  border-bottom: 1px solid var(--line);
  background: rgba(255, 254, 251, 0.96);
  backdrop-filter: blur(12px);
}

.exam-identity {
  display: flex;
  min-width: 0;
  align-items: center;
  gap: 15px;
}

.exam-identity__copy {
  display: flex;
  min-width: 0;
  flex-direction: column;
  padding-left: 15px;
  border-left: 1px solid var(--line);
}

.exam-kicker,
.section-index,
.result-kicker {
  color: var(--accent);
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.16em;
}

.exam-identity__copy strong {
  overflow: hidden;
  margin-top: 2px;
  font-family: var(--font-display);
  font-size: 16px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.candidate-meta {
  display: flex;
  align-items: baseline;
  gap: 9px;
  white-space: nowrap;
}

.candidate-label {
  color: var(--ink-600);
  font-size: 12px;
}

.candidate-meta strong {
  font-size: 14px;
}

.exam-clock {
  display: flex;
  min-width: 166px;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 8px 14px;
  color: var(--ink-900);
  border: 1px solid var(--line-strong);
  border-radius: var(--radius-sm);
  background: var(--surface-muted);
}

.exam-clock > .el-icon {
  color: var(--ink-600);
  font-size: 21px;
}

.exam-clock > div {
  display: flex;
  flex-direction: column;
  line-height: 1.2;
}

.exam-clock span {
  color: var(--ink-600);
  font-size: 10px;
}

.exam-clock strong {
  margin-top: 4px;
  font-size: 22px;
  letter-spacing: 0.08em;
}

.exam-clock.is-warning {
  color: var(--danger);
  border-color: #e6c5bd;
  background: var(--danger-soft);
}

.exam-clock.is-warning > .el-icon,
.exam-clock.is-warning span {
  color: var(--danger);
}

.exam-layout {
  display: grid;
  width: min(100%, 1500px);
  min-height: calc(100vh - 82px);
  min-height: calc(100dvh - 82px);
  grid-template-columns: 278px minmax(0, 1fr);
  gap: 22px;
  margin: 0 auto;
  padding: 24px clamp(20px, 3vw, 42px) 32px;
}

.answer-sheet {
  position: sticky;
  top: 106px;
  display: flex;
  max-height: calc(100vh - 130px);
  max-height: calc(100dvh - 130px);
  align-self: start;
  flex-direction: column;
  padding: 22px;
  box-shadow: none;
}

.sheet-heading {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 17px;
}

.sheet-heading h2 {
  margin: 2px 0 0;
  font-family: var(--font-display);
  font-size: 20px;
  letter-spacing: 0.04em;
}

.sheet-count {
  color: var(--ink-700);
  font-size: 13px;
  font-weight: 700;
}

.answer-sheet :deep(.el-progress-bar__outer) {
  background: var(--paper-deep);
}

.sheet-summary {
  margin: 10px 0 18px;
  color: var(--ink-600);
  font-size: 12px;
}

.question-grid {
  display: grid;
  overflow-y: auto;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  align-content: start;
  gap: 8px;
  min-height: 80px;
  padding: 2px 3px 8px 2px;
}

.question-num-btn {
  display: grid;
  aspect-ratio: 1;
  min-width: 0;
  cursor: pointer;
  color: var(--ink-700);
  border: 1px solid var(--line-strong);
  border-radius: var(--radius-sm);
  background: var(--surface);
  font-size: 12px;
  font-weight: 600;
  place-items: center;
  transition: border-color 160ms ease, background-color 160ms ease, color 160ms ease;
}

.question-num-btn:hover {
  color: var(--accent);
  border-color: var(--accent);
}

.question-num-btn.answered {
  color: var(--jade);
  border-color: #c6ded5;
  background: var(--jade-soft);
}

.question-num-btn.current {
  color: #fff;
  border-color: var(--accent);
  background: var(--accent);
  box-shadow: 0 0 0 3px var(--accent-soft);
}

.sheet-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 9px 13px;
  margin-top: 16px;
  padding-top: 15px;
  color: var(--ink-600);
  border-top: 1px solid var(--line);
  font-size: 10px;
}

.sheet-legend span {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}

.legend-dot {
  width: 8px;
  height: 8px;
  border: 1px solid var(--line-strong);
  border-radius: 2px;
  background: var(--surface);
}

.legend-dot.is-answered {
  border-color: #c6ded5;
  background: var(--jade-soft);
}

.legend-dot.is-current {
  border-color: var(--accent);
  background: var(--accent);
}

.submit-area {
  margin-top: auto;
  padding-top: 20px;
}

.submit-area p {
  margin: 0 0 10px;
  color: var(--ink-600);
  font-size: 11px;
  line-height: 1.6;
}

.submit-area .el-button {
  width: 100%;
}

.question-panel {
  display: flex;
  min-width: 0;
  min-height: calc(100vh - 138px);
  min-height: calc(100dvh - 138px);
  flex-direction: column;
  overflow: hidden;
  box-shadow: none;
}

.question-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding: 18px clamp(22px, 4vw, 48px);
  border-bottom: 1px solid var(--line);
  background: var(--surface-muted);
}

.question-meta__left {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 14px;
}

.question-sequence {
  color: var(--ink-600);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.1em;
}

.question-sequence i {
  margin: 0 4px;
  color: var(--line-strong);
  font-style: normal;
}

.question-type-tag {
  padding: 3px 9px;
  color: var(--ink-800);
  border: 1px solid var(--line-strong);
  border-radius: 3px;
  background: var(--surface);
  font-size: 11px;
  font-weight: 600;
}

.question-score {
  flex: 0 0 auto;
  color: var(--accent);
  font-size: 13px;
  font-weight: 700;
}

.question-body {
  width: min(100%, 970px);
  flex: 1;
  padding: 36px clamp(22px, 5vw, 58px) 30px;
}

.question-title {
  margin: 0;
  color: var(--ink-950);
  font-family: var(--font-display);
  font-size: clamp(18px, 1.65vw, 23px);
  font-weight: 700;
  line-height: 1.85;
  letter-spacing: 0.015em;
  white-space: pre-wrap;
}

.question-instruction {
  margin: 13px 0 26px;
  color: var(--ink-600);
  font-size: 12px;
}

.options-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.option-item {
  display: flex;
  width: 100%;
  min-height: 62px;
  align-items: center;
  gap: 15px;
  padding: 13px 18px;
  cursor: pointer;
  text-align: left;
  color: var(--ink-800);
  border: 1px solid var(--line-strong);
  border-radius: var(--radius-sm);
  background: var(--surface);
  transition: border-color 160ms ease, background-color 160ms ease, box-shadow 160ms ease;
}

.option-item:hover {
  border-color: #bc9d90;
  background: #fdf9f5;
}

.option-item.selected {
  border-color: var(--accent);
  background: var(--accent-soft);
  box-shadow: 0 0 0 1px rgba(184, 81, 62, 0.06);
}

.option-key {
  display: grid;
  width: 32px;
  height: 32px;
  flex: 0 0 auto;
  color: var(--ink-700);
  border: 1px solid var(--line-strong);
  border-radius: 4px;
  background: var(--surface-muted);
  font-family: var(--font-display);
  font-size: 14px;
  font-weight: 700;
  place-items: center;
}

.option-item.selected .option-key {
  color: #fff;
  border-color: var(--accent);
  background: var(--accent);
}

.option-text {
  flex: 1;
  font-size: 15px;
  line-height: 1.75;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.option-image {
  display: block;
  max-width: min(100%, 520px);
  max-height: 280px;
  flex: 1;
  object-fit: contain;
  object-position: left center;
  border-radius: 3px;
}

.option-indicator {
  display: grid;
  width: 22px;
  height: 22px;
  flex: 0 0 auto;
  color: var(--accent);
  place-items: center;
}

.essay-label {
  display: block;
  margin-bottom: 8px;
  color: var(--ink-700);
  font-size: 12px;
  font-weight: 600;
}

.essay-input :deep(.el-textarea__inner) {
  min-height: 320px !important;
  padding: 18px 20px;
  resize: vertical;
  color: var(--ink-900);
  background: #fffefa;
  font-size: 15px;
  line-height: 1.9;
}

.essay-caption {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  margin-top: 8px;
  color: var(--ink-600);
  font-size: 11px;
}

.question-actions {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  gap: 14px;
  padding: 18px clamp(22px, 4vw, 48px);
  border-top: 1px solid var(--line);
  background: var(--surface-muted);
}

.question-actions .el-button {
  min-height: 42px;
  margin: 0;
}

.question-actions .nav-button:first-child {
  justify-self: start;
}

.question-actions .nav-button:last-child {
  justify-self: end;
}

.save-button {
  color: var(--ink-700);
}

.exam-empty {
  width: min(calc(100% - 40px), 720px);
  margin: 60px auto;
}

.exam-result-overlay {
  position: fixed;
  z-index: 9999;
  inset: 0;
  display: grid;
  padding: 20px;
  background: rgba(23, 42, 50, 0.58);
  backdrop-filter: blur(5px);
  place-items: center;
}

.result-card {
  width: min(100%, 460px);
  padding: 38px 40px 34px;
  text-align: center;
  box-shadow: var(--shadow-md);
}

.result-icon {
  display: grid;
  width: 72px;
  height: 72px;
  margin: 20px auto;
  color: var(--jade);
  border: 1px solid #cfe1d9;
  border-radius: 50%;
  background: var(--jade-soft);
  place-items: center;
}

.result-card h2 {
  margin: 0;
  font-family: var(--font-display);
  font-size: 26px;
  letter-spacing: 0.04em;
}

.result-subtitle {
  margin: 9px 0 24px;
  color: var(--ink-600);
  font-size: 13px;
}

.result-score-box {
  padding: 20px;
  border: 1px solid var(--line);
  background: var(--surface-muted);
}

.result-score-box > span {
  color: var(--ink-600);
  font-size: 12px;
}

.result-score-box > div {
  margin-top: 6px;
  color: var(--accent);
}

.result-score-box strong {
  font-size: 44px;
  line-height: 1.2;
}

.result-score-box small {
  margin-left: 6px;
  font-size: 14px;
}

.result-note {
  margin: 18px 0 24px;
  color: var(--ink-600);
  font-size: 12px;
}

.result-card > .el-button {
  width: 100%;
}

@keyframes loading-slide {
  from { left: -45%; }
  to { left: 100%; }
}

@media (max-width: 960px) {
  .exam-topbar {
    grid-template-columns: minmax(0, 1fr) auto;
    gap: 16px;
  }

  .candidate-meta {
    display: none;
  }

  .exam-layout {
    grid-template-columns: 230px minmax(0, 1fr);
    gap: 16px;
    padding-right: 16px;
    padding-left: 16px;
  }

  .answer-sheet {
    padding: 18px;
  }

  .question-grid {
    gap: 6px;
  }
}

@media (max-width: 720px) {
  .exam-topbar {
    position: relative;
    min-height: 72px;
    padding: 10px 14px;
  }

  .exam-identity {
    gap: 10px;
  }

  .exam-identity__copy {
    padding-left: 10px;
  }

  .exam-identity__copy strong {
    max-width: 145px;
    font-size: 14px;
  }

  .exam-kicker {
    display: none;
  }

  .exam-clock {
    min-width: 124px;
    gap: 8px;
    padding: 7px 9px;
  }

  .exam-clock > .el-icon {
    font-size: 17px;
  }

  .exam-clock strong {
    font-size: 18px;
  }

  .exam-layout {
    display: flex;
    min-height: auto;
    flex-direction: column;
    padding: 12px 12px 24px;
  }

  .question-panel {
    min-height: calc(100dvh - 96px);
    order: 1;
  }

  .answer-sheet {
    position: static;
    max-height: none;
    order: 2;
  }

  .question-grid {
    overflow: visible;
    grid-template-columns: repeat(8, minmax(0, 1fr));
  }

  .question-num-btn {
    aspect-ratio: 1;
  }

  .question-meta {
    padding: 13px 16px;
  }

  .question-body {
    padding: 24px 17px;
  }

  .question-title {
    font-size: 18px;
    line-height: 1.75;
  }

  .question-instruction {
    margin-bottom: 20px;
  }

  .option-item {
    min-height: 58px;
    gap: 11px;
    padding: 12px;
  }

  .option-text {
    font-size: 14px;
  }

  .option-indicator {
    display: none;
  }

  .question-actions {
    position: sticky;
    bottom: 0;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    padding: 12px;
  }

  .question-actions .save-button {
    display: none;
  }

  .question-actions .nav-button {
    width: 100%;
  }

  .essay-caption span:first-child {
    display: none;
  }

  .essay-caption {
    justify-content: flex-end;
  }

  .result-card {
    padding: 30px 24px 26px;
  }
}

@media (max-width: 420px) {
  .exam-identity :deep(.brand-mark) {
    width: 34px;
    height: 34px;
  }

  .exam-identity__copy strong {
    max-width: 110px;
  }

  .question-grid {
    grid-template-columns: repeat(6, minmax(0, 1fr));
  }

  .question-meta__left {
    gap: 8px;
  }
}
</style>
