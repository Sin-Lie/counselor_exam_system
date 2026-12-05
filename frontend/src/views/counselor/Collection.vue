<template>
  <div class="collection-page">
    <!-- 左侧题目导航栏 -->
    <div class="question-nav">
      <div class="collection-brand">
        <AppBrand compact />
        <div>
          <strong>我的收藏</strong>
          <span>温习与复盘</span>
        </div>
      </div>
      <div class="nav-header">
        <h3>收藏题目列表</h3>
        <span class="total-count">共 {{ total }} 题</span>
      </div>
      <div class="question-list">
        <div
          v-for="(item, index) in collectionList"
          :key="item.favorite_id"
          class="question-item"
          :class="{ active: currentIndex === index }"
          @click="selectQuestion(index)"
        >
          <span class="question-number">{{ index + 1 }}</span>
          <span class="student-name">{{ item.student_name }}</span>
          <span class="question-preview">{{ item.question_title.slice(0, 20) }}...</span>
        </div>
        <div v-if="collectionList.length === 0" class="empty-list">
          <p>暂无收藏题目</p>
        </div>
      </div>

      <!-- 分页组件 -->
      <div v-if="total > size" class="pagination-wrapper">
        <el-pagination
          background
          :current-page="page"
          :page-size="size"
          :total="total"
          @current-change="handlePageChange"
          layout="prev, pager, next, jumper"
        />
      </div>
    </div>

    <!-- 右侧题目内容区 -->
    <div class="question-content">
      <!-- 顶部工具栏 -->
      <div class="toolbar">
        <!-- 排序选择 -->
        <el-select v-model="sortType" size="small" @change="loadCollectionList">
          <el-option label="按时间倒序" value="time_desc" />
          <el-option label="按时间正序" value="time_asc" />
        </el-select>
        <el-button type="danger" plain icon="Delete" @click="handleClearCollection" class="clear-btn">
          一键清空
        </el-button>
        <el-button type="primary" icon="ArrowLeft" @click="handleExit" class="exit-btn">
          退出收藏
        </el-button>
      </div>

      <!-- 题目显示区域 -->
      <div class="question-area" v-if="currentItem">
        <!-- 题目头部 -->
        <div class="question-header">
          <span class="student-tag">{{ currentItem.student_name }}</span>
          <span class="create-time">{{ formatTime(currentItem.create_time) }}</span>
        </div>

        <!-- 题目内容 -->
        <div class="question-body">
          <div class="question-text">{{ currentIndex + 1 }}. {{ currentItem.question_title }}</div>

          <!-- 答案显示区域 -->
          <div class="answer-section" v-if="showAnswer">
            <span class="answer-label">正确答案：</span>
            <span class="answer-value">{{ formatAnswer(currentItem.answer, currentItem.question_type) }}</span>
          </div>

          <!-- 选项列表 -->
          <div class="options-list" v-if="currentItem.options">
            <div
              v-for="option in currentItem.options"
              :key="option.key"
              class="option-item"
              :class="{
                'correct-answer':
                  showAnswer &&
                  isCorrectOption(currentItem.answer, option.key, currentItem.question_type),
              }"
            >
              <span class="option-label">{{ option.key }}.</span>
              <span class="option-content">{{ option.value }}</span>
            </div>
          </div>
        </div>

        <!-- 操作按钮 -->
        <div class="action-buttons">
          <el-button
            type="primary"
            icon="ArrowRight"
            @click="nextQuestion"
            :disabled="currentIndex >= collectionList.length - 1"
            class="next-btn"
          >
            下一题
          </el-button>
          <el-button type="primary" plain icon="Eye" @click="toggleShowAnswer" class="show-answer-btn">
            {{ showAnswer ? '隐藏答案' : '显示答案' }}
          </el-button>
          <el-button
            type="danger"
            plain
            icon="StarOff"
            @click="handleRemoveCollection"
            class="remove-btn"
          >
            取消收藏
          </el-button>
        </div>
      </div>

      <!-- 空状态 -->
      <div class="empty-state" v-else>
        <div class="empty-icon">
          <el-icon :size="38"><Collection /></el-icon>
        </div>
        <p>暂无收藏的题目</p>
        <p class="empty-hint">在练习时点击题目旁的收藏按钮可以收藏题目</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue' // 引入Vue响应式API
import { useRouter } from 'vue-router' // 引入Vue Router
import { ElMessage, ElIcon, ElMessageBox } from 'element-plus' // 引入Element Plus组件
import { getCollectionList, removeCollection, clearCollection } from '@/api/practice' // 引入收藏相关API
import AppBrand from '@/components/ui/AppBrand.vue'
import { Collection } from '@element-plus/icons-vue'

const router = useRouter() // 获取路由导航实例

// ==================== 状态定义 ====================
const page = ref(1) // 当前页码
const size = ref(10) // 每页条数
const sortType = ref('time_desc') // 排序类型
const collectionList = ref([]) // 收藏列表
const total = ref(0) // 总条数
const currentIndex = ref(0) // 当前选中的题目索引
const showAnswer = ref(false) // 是否显示答案

// ==================== 计算属性 ====================
// 当前选中的收藏项
const currentItem = computed(() => {
  if (collectionList.value.length > 0) {
    return collectionList.value[currentIndex.value]
  }
  return null
})

// ==================== 方法定义 ====================
/**
 * 加载收藏列表
 */
async function loadCollectionList() {
  try {
    const res = await getCollectionList({
      page: page.value,
      size: size.value,
      sort_type: sortType.value,
    })

    const data = res.data || res
    collectionList.value = data.list || []
    total.value = data.total || 0
    currentIndex.value = 0
    showAnswer.value = false

    // 转换选项格式：从 {A: "选项A", B: "选项B"} 转换为 [{key: "A", value: "选项A"}, ...]
    collectionList.value = collectionList.value.map((item) => ({
      ...item,
      answer: item.correct_answer, // 将 correct_answer 映射为 answer
      options: convertOptions(item.options),
    }))

    console.log('收藏列表数据:', collectionList.value)
  } catch (error) {
    console.error('获取收藏列表失败', error)
    ElMessage.error('获取收藏列表失败')
  }
}

/**
 * 转换选项格式：从 {A: "选项A", B: "选项B"} 转换为 [{key: "A", value: "选项A"}, ...]
 */
function convertOptions(options) {
  if (!options) return []
  if (Array.isArray(options)) return options
  return Object.keys(options).map((key) => ({
    key: key,
    value: String(options[key]),
  }))
}

function normalizeAnswerList(answer) {
  if (Array.isArray(answer)) {
    return answer.map((item) => String(item).trim()).filter(Boolean)
  }
  const raw = String(answer || '').replace(/，/g, ',').trim()
  if (!raw) return []
  if (raw.includes(',')) {
    return raw
      .split(',')
      .map((item) => item.trim())
      .filter(Boolean)
  }
  return raw.split('').map((item) => item.trim()).filter(Boolean)
}

function formatAnswer(answer, questionType) {
  if (questionType !== 'multi' && questionType !== 'multiple') {
    return answer || '暂无答案'
  }
  const answers = normalizeAnswerList(answer)
  return answers.length > 0 ? answers.join('、') : '暂无答案'
}

function isCorrectOption(answer, optionKey, questionType) {
  if (questionType === 'multi' || questionType === 'multiple') {
    return normalizeAnswerList(answer).includes(String(optionKey))
  }
  return String(answer) === String(optionKey)
}

/**
 * 获取模拟答案（实际项目中从题库获取）
 */
function getMockAnswer(item) {
  const answers = ['A', 'B', 'C', 'D', 'AB', 'CD', 'ABCD']
  return answers[Math.floor(Math.random() * answers.length)]
}

/**
 * 获取模拟选项（实际项目中从题库获取）
 */
function getMockOptions(item) {
  const optionSets = [
    [
      { key: 'A', value: '选项A内容' },
      { key: 'B', value: '选项B内容' },
      { key: 'C', value: '选项C内容' },
      { key: 'D', value: '选项D内容' },
    ],
    [
      { key: 'A', value: '临床医学' },
      { key: 'B', value: '儿科学' },
      { key: 'C', value: '儿科学（定向）' },
      { key: 'D', value: '眼视光医学（五年制）' },
    ],
    [
      { key: 'A', value: '学生日常管理' },
      { key: 'B', value: '教学科研' },
      { key: 'C', value: '心理健康辅导' },
      { key: 'D', value: '学业指导' },
    ],
  ]
  return optionSets[Math.floor(Math.random() * optionSets.length)]
}

/**
 * 选择题目
 * @param {number} index - 题目索引
 */
function selectQuestion(index) {
  currentIndex.value = index
  showAnswer.value = false // 切换题目时隐藏答案
}

/**
 * 下一题
 */
function nextQuestion() {
  if (currentIndex.value < collectionList.value.length - 1) {
    currentIndex.value++
    showAnswer.value = false // 切换题目时隐藏答案
  } else {
    // 如果当前页已完成，尝试加载下一页
    if (page.value * size.value < total.value) {
      page.value++
      loadCollectionList()
    }
  }
}

/**
 * 切换答案显示
 */
function toggleShowAnswer() {
  showAnswer.value = !showAnswer.value
}

/**
 * 取消收藏当前题目
 */
async function handleRemoveCollection() {
  if (!currentItem.value) return

  try {
    await removeCollection(currentItem.value.favorite_id)

    // 从本地列表中移除
    const removedItem = collectionList.value[currentIndex.value]
    collectionList.value.splice(currentIndex.value, 1)
    total.value--

    // 如果删除的是最后一题，且还有其他题目，切换到上一题
    if (currentIndex.value >= collectionList.value.length && collectionList.value.length > 0) {
      currentIndex.value = collectionList.value.length - 1
    }

    showAnswer.value = false
    ElMessage.success(`已取消收藏题目：${removedItem.question_title.slice(0, 20)}...`)
  } catch (error) {
    console.error('取消收藏失败', error)
    ElMessage.error('取消收藏失败')
  }
}

/**
 * 退出收藏页面，返回首页
 */
function handleExit() {
  router.push('/exam-status')
}

/**
 * 一键清空收藏夹
 */
async function handleClearCollection() {
  if (collectionList.value.length === 0) {
    ElMessage.info('收藏夹已经是空的')
    return
  }

  try {
    await ElMessageBox.confirm('确定要清空所有收藏的题目吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    })

    await clearCollection()

    collectionList.value = []
    total.value = 0
    currentIndex.value = 0
    showAnswer.value = false

    ElMessage.success('收藏夹已清空')
  } catch (error) {
    // 用户取消操作
    if (error !== 'cancel') {
      console.error('清空收藏失败', error)
      ElMessage.error('清空收藏失败')
    }
  }
}

/**
 * 格式化时间
 * @param {string} timeStr - 时间字符串
 * @returns {string} 格式化后的时间
 */
function formatTime(timeStr) {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  return `${date.getMonth() + 1}月${date.getDate()}日 ${date.getHours()}:${String(date.getMinutes()).padStart(2, '0')}`
}

/**
 * 分页变化处理
 * @param {number} newPage - 新页码
 */
function handlePageChange(newPage) {
  page.value = newPage
  loadCollectionList()
}

// ==================== 生命周期 ====================
onMounted(() => {
  loadCollectionList()
})
</script>

<style scoped>
/* 统一校园蓝视觉，同时保留左右双栏的温习方式。 */
.collection-page {
  display: flex;
  width: 100%;
  height: 100vh;
  height: 100dvh;
  overflow: hidden;
  background: var(--gradient-page);
}

/* 布局骨架 */
.question-list {
  flex: 1;
  padding: 10px;
  overflow-y: auto;
}

.question-item {
  display: flex;
  flex-direction: column;
  cursor: pointer;
  transition: background-color 160ms ease, border-color 160ms ease;
}

.question-number {
  display: grid;
  width: 24px;
  height: 24px;
  margin-bottom: 8px;
  color: #ffffff;
  border-radius: 50%;
  font-size: 12px;
  font-weight: 700;
  place-items: center;
}

.student-name {
  margin-bottom: 4px;
  font-size: 13px;
  font-weight: 600;
}

.question-preview {
  overflow: hidden;
  font-size: 12px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.empty-list {
  padding: 32px 16px;
  color: var(--text-placeholder);
  font-size: 13px;
  text-align: center;
}

.pagination-wrapper {
  padding: 10px;
  border-top: 1px solid var(--line);
}

.question-content {
  display: flex;
  flex-direction: column;
}

.toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  margin-bottom: 16px;
}

.question-area {
  flex: 1;
  padding: clamp(20px, 2.6vw, 30px);
}

.question-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
}

.student-tag {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
}

.create-time {
  font-size: 12px;
}

.question-body {
  margin-bottom: 26px;
}

.question-text {
  margin: 0 0 20px;
}

.answer-section {
  display: inline-block;
  margin-bottom: 20px;
  padding: 10px 18px;
  border: 1px solid transparent;
  border-radius: var(--radius-sm);
}

.answer-label {
  font-size: 13px;
  font-weight: 600;
}

.answer-value {
  margin-left: 5px;
  font-size: 15px;
  font-weight: 700;
}

.options-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.option-item {
  display: flex;
  align-items: flex-start;
  padding: 12px 16px;
  transition: background-color 160ms ease, border-color 160ms ease;
}

.option-label {
  min-width: 26px;
  margin-right: 10px;
  font-size: 14px;
  font-weight: 700;
}

.option-content {
  font-size: 14px;
  line-height: 1.7;
}

.action-buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  justify-content: center;
  padding-top: 20px;
  border-top: 1px solid var(--line);
}

.collection-brand {
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 18px 20px;
  border-bottom: 1px solid var(--line);
}

.collection-brand > div {
  display: flex;
  flex-direction: column;
  line-height: 1.3;
}

.collection-brand strong {
  color: var(--ink-950);
  font-family: var(--font-display);
  font-size: 17px;
  letter-spacing: 0.04em;
}

.collection-brand span {
  margin-top: 3px;
  color: var(--ink-500);
  font-size: 8px;
  letter-spacing: 0.14em;
}

.question-nav {
  display: flex;
  width: 296px;
  height: 100%;
  flex: 0 0 296px;
  flex-direction: column;
  overflow: hidden;
  background: var(--surface);
  border-right: 1px solid var(--line);
}

.nav-header {
  padding: 16px 20px 12px;
  background: transparent;
  border-bottom: 1px solid var(--line);
}

.nav-header h3 {
  color: var(--ink-800);
  font-family: var(--font-display);
  font-size: 14px;
}

.total-count {
  color: var(--accent);
  background: var(--accent-soft);
  border: 1px solid var(--brand-200);
}

.question-item {
  margin-bottom: 7px;
  padding: 12px 14px;
  background: var(--surface-muted);
  border: 1px solid transparent;
  border-left: 3px solid transparent;
  border-radius: var(--radius-sm);
}

.question-item:hover {
  background: var(--brand-50);
  border-color: var(--line);
}

.question-item.active {
  background: var(--accent-soft);
  border-color: var(--brand-200);
  border-left-color: var(--accent);
}

.question-number {
  background: var(--ink-800);
}

.question-item.active .question-number {
  background: var(--accent);
}

.student-name {
  color: var(--ink-900);
}

.question-preview {
  color: var(--ink-600);
}

.pagination-wrapper {
  border-top: 1px solid var(--line);
}

.question-content {
  min-width: 0;
  flex: 1;
  padding: clamp(16px, 3vw, 30px);
  overflow-y: auto;
  background: var(--gradient-page);
}

.question-area,
.empty-state {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-sm);
}

.empty-state {
  display: flex;
  min-height: 420px;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48px 24px;
  text-align: center;
}

.empty-icon {
  display: grid;
  width: 84px;
  height: 84px;
  margin-bottom: 18px;
  color: var(--brand-600);
  background: var(--brand-50);
  border: 1px solid var(--brand-100);
  border-radius: 50%;
  place-items: center;
}

.empty-state > p {
  margin: 0 0 6px;
  color: var(--text-primary);
  font-size: 15px;
  font-weight: 600;
}

.empty-state .empty-hint {
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 400;
}

.toolbar {
  justify-content: flex-start;
}

.toolbar > :deep(.el-select) {
  width: 168px;
  margin-right: auto;
}

.student-tag {
  color: var(--accent);
  background: var(--accent-soft);
  border: 1px solid var(--brand-200);
}

.create-time {
  color: var(--ink-500);
}

.question-text {
  color: var(--ink-950);
  font-family: var(--font-display);
  font-size: 20px;
  line-height: 1.8;
}

.answer-section {
  background: var(--jade-soft);
  border-color: #c9e5db;
}

.answer-label,
.answer-value {
  color: var(--jade);
}

.option-item {
  background: var(--surface-muted);
  border: 1px solid transparent;
  border-radius: var(--radius-sm);
}

.option-item:hover {
  background: var(--surface);
  border-color: var(--line);
}

.option-item.correct-answer {
  background: var(--jade-soft);
  border-color: #c9e5db;
}

.option-label,
.option-content {
  color: var(--ink-800);
}

.action-buttons {
  border-top-color: var(--line);
}

.empty-state p {
  color: var(--ink-700);
}

@media (max-width: 768px) {
  .collection-page {
    height: auto;
    min-height: 100dvh;
    overflow: visible;
    flex-direction: column;
  }

  .question-nav {
    width: 100%;
    height: auto;
    max-height: 42vh;
    border-right: 0;
    border-bottom: 1px solid var(--line);
  }

  .collection-brand {
    padding: 12px 14px;
  }

  .nav-header {
    padding: 10px 14px;
  }

  .question-list {
    display: flex;
    gap: 8px;
    padding: 8px 12px;
    overflow-x: auto;
    overflow-y: hidden;
  }

  .question-item {
    min-width: 170px;
    margin-bottom: 0;
  }

  .toolbar > :deep(.el-select) {
    width: 100%;
    margin-right: 0;
  }

  .toolbar :deep(.el-button) {
    flex: 1 1 0;
  }

  .toolbar :deep(.el-button + .el-button) {
    margin-left: 0;
  }

  .action-buttons :deep(.el-button) {
    margin-left: 0;
  }

  .question-content {
    min-height: 520px;
    padding: 14px;
  }

  .question-area,
  .empty-state {
    padding: 20px 16px;
  }

  .question-text {
    font-size: 18px;
  }

  .toolbar {
    flex-wrap: wrap;
  }
}
</style>
