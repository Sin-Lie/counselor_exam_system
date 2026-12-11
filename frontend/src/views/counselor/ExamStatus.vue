<template>
  <div class="layout-container">
    <header class="top-navbar">
      <div class="navbar-left">
        <button
          type="button"
          class="mobile-nav-toggle"
          aria-label="打开功能导航"
          :aria-expanded="mobileOpen"
          @click="mobileOpen = true"
        >
          <el-icon :size="20"><Menu /></el-icon>
        </button>
        <AppBrand inverse />
        <span class="navbar-divider" aria-hidden="true"></span>
        <span class="workspace-name">辅导员工作台</span>
      </div>
      <div class="navbar-right">
        <el-dropdown trigger="click" @command="handleUserCommand">
          <button type="button" class="user-info" aria-label="打开用户菜单">
            <span class="user-avatar">
              <el-icon :size="17"><UserFilled /></el-icon>
            </span>
            <span class="user-name">{{ userName }}</span>
            <el-icon class="dropdown-arrow"><ArrowDown /></el-icon>
          </button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="logout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </header>

    <div class="layout-body">
      <button
        v-if="mobileOpen"
        type="button"
        class="nav-scrim"
        aria-label="关闭功能导航"
        @click="mobileOpen = false"
      ></button>
      <aside class="sidebar" :class="{ collapsed: isCollapsed, 'is-mobile-open': mobileOpen }">
        <div class="sidebar-user">
          <span class="sidebar-avatar">
            <el-icon :size="24"><UserFilled /></el-icon>
          </span>
          <div class="sidebar-user-info">
            <span class="sidebar-username">{{ userName }}</span>
            <span class="sidebar-role">辅导员工作台</span>
          </div>
          <button
            type="button"
            class="sidebar-close"
            aria-label="关闭功能导航"
            @click="mobileOpen = false"
          >
            <el-icon><Close /></el-icon>
          </button>
        </div>

        <nav class="sidebar-menu" aria-label="辅导员功能导航">
          <button
            type="button"
            class="menu-item"
            :class="{ active: activeMenu === 'home' }"
            @click="switchMenu('home')"
          >
            <el-icon :size="18"><HomeFilled /></el-icon>
            <span class="menu-text">首页</span>
          </button>

          <button
            type="button"
            class="menu-item"
            :class="{ active: activeMenu === 'practice' }"
            @click="goToPractice"
          >
            <el-icon :size="18"><EditPen /></el-icon>
            <span class="menu-text">日常练习</span>
          </button>

          <button
            type="button"
            class="menu-item"
            :class="{ active: activeMenu === 'collection' }"
            @click="goToCollection"
          >
            <el-icon :size="18"><StarFilled /></el-icon>
            <span class="menu-text">我的收藏</span>
          </button>

          <div class="menu-group">
            <button
              type="button"
              class="menu-item"
              :class="{ active: activeMenu === 'exam' }"
              :aria-expanded="expandedMenu === 'exam'"
              @click="toggleSubMenu('exam')"
            >
              <el-icon :size="18"><Document /></el-icon>
              <span class="menu-text">考试中心</span>
              <el-icon class="submenu-arrow" :class="{ rotated: expandedMenu === 'exam' }">
                <ArrowDown />
              </el-icon>
            </button>
            <div v-show="expandedMenu === 'exam' && !isCollapsed" class="submenu">
              <button
                type="button"
                class="submenu-item"
                :class="{ active: activeMenu === 'exam' && activeSubMenu === 'list' }"
                @click="switchSubMenu('exam', 'list')"
              >
                考试列表
              </button>
            </div>
          </div>

          <div class="menu-group">
            <button
              type="button"
              class="menu-item"
              :class="{ active: activeMenu === 'score' }"
              :aria-expanded="expandedMenu === 'score'"
              @click="toggleSubMenu('score')"
            >
              <el-icon :size="18"><DataAnalysis /></el-icon>
              <span class="menu-text">我的成绩</span>
              <el-icon class="submenu-arrow" :class="{ rotated: expandedMenu === 'score' }">
                <ArrowDown />
              </el-icon>
            </button>
            <div v-show="expandedMenu === 'score' && !isCollapsed" class="submenu">
              <button
                type="button"
                class="submenu-item"
                :class="{ active: activeMenu === 'score' && activeSubMenu === 'list' }"
                @click="switchSubMenu('score', 'list')"
              >
                成绩列表
              </button>
            </div>
          </div>
        </nav>

        <button
          type="button"
          class="collapse-btn"
          :aria-label="isCollapsed ? '展开导航栏' : '收起导航栏'"
          @click="isCollapsed = !isCollapsed"
        >
          <el-icon :size="16">
            <DArrowLeft v-if="!isCollapsed" />
            <DArrowRight v-else />
          </el-icon>
          <span v-if="!isCollapsed">收起导航</span>
        </button>
      </aside>

      <main ref="mainContent" class="main-content">
        <RouterView v-if="learningMenu" />
        <Dashboard
          v-show="activeMenu === 'home'"
          :user-name="userName"
          :exam-list="sortedExamList"
          :exam-scores="examScores"
          @navigate="handleDashboardNavigate"
          @enter-exam="enterExam"
        />

        <section v-show="activeMenu === 'exam'" class="app-page content-page">
          <PageHeader
            title="考试信息"
            description="查看考试安排与当前状态，在开放时间内进入考试。"
          />
          <section class="info-card surface-panel surface-panel--flush" :aria-busy="loading">
            <header class="table-heading">
              <div>
                <span class="section-kicker">考试安排</span>
                <h2>考试列表</h2>
              </div>
              <span class="record-count">{{ processedExamList.length }} 场考试</span>
            </header>

            <div v-if="loading" class="loading-container" role="status">
              <el-icon class="loading-icon"><Loading /></el-icon>
              <p>正在加载考试列表…</p>
            </div>
            <div v-else class="table-scroll" tabindex="0">
              <table class="info-table">
                <caption class="sr-only">考试安排列表</caption>
                <thead>
                  <tr>
                    <th>考试编号</th>
                    <th>考试名称</th>
                    <th>开始时间</th>
                    <th>考试状态</th>
                    <th>成绩</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="exam in processedExamList" :key="exam.id">
                    <td class="mono-data exam-id">{{ exam.id }}</td>
                    <td class="exam-name">{{ exam.name }}</td>
                    <td class="mono-data">{{ exam.time || '未知' }}</td>
                    <td><StatusBadge :status="exam.exam_status" :label="exam.status" /></td>
                    <td>
                      <span :class="exam.hasScore ? 'score-value' : 'score-pending'">
                        {{ exam.hasScore ? exam.score : '未参加' }}
                      </span>
                    </td>
                    <td>
                      <el-button
                        v-if="canEnterExam(exam)"
                        type="primary"
                        size="small"
                        @click="enterExam(exam.id)"
                      >
                        进入考试
                      </el-button>
                      <span v-else class="no-action">—</span>
                    </td>
                  </tr>
                  <tr v-if="processedExamList.length === 0">
                    <td colspan="6" class="empty-message">暂无考试信息</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>
        </section>

        <section v-show="activeMenu === 'score' && !scoreDetailExamId" class="app-page content-page">
          <PageHeader
            title="我的成绩"
            description="回顾考试结果与批改进度，已批改的考试可查看答题详情。"
          />
          <section class="info-card surface-panel surface-panel--flush" :aria-busy="scoreLoading">
            <header class="table-heading">
              <div>
                <span class="section-kicker">考试结果</span>
                <h2>成绩记录</h2>
              </div>
              <span class="record-count">{{ scoreList.length }} 条记录</span>
            </header>

            <div v-if="scoreLoading" class="loading-container" role="status">
              <el-icon class="loading-icon"><Loading /></el-icon>
              <p>正在加载成绩记录…</p>
            </div>
            <div v-else class="table-scroll" tabindex="0">
              <table class="info-table score-table">
                <caption class="sr-only">个人成绩列表</caption>
                <thead>
                  <tr>
                    <th>考试名称</th>
                    <th>总分</th>
                    <th>客观分</th>
                    <th>主观分</th>
                    <th>批改状态</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="item in scoreList" :key="item.examId">
                    <td class="exam-name">{{ item.examTitle }}</td>
                    <td>
                      <span :class="item.hasScore ? 'score-value' : 'score-pending'">
                        {{ item.totalScore }}
                      </span>
                    </td>
                    <td class="mono-data">{{ item.objectiveScore }}</td>
                    <td class="mono-data">{{ item.subjectiveScore }}</td>
                    <td>
                      <StatusBadge
                        :status="item.hasScore ? 'success' : 'pending'"
                        :label="item.hasScore ? '已批改' : '待批改'"
                      />
                    </td>
                    <td>
                      <el-button
                        v-if="item.hasScore"
                        link
                        type="primary"
                        @click="viewScoreDetail(item)"
                      >
                        查看详情
                      </el-button>
                      <span v-else class="no-action">—</span>
                    </td>
                  </tr>
                  <tr v-if="scoreList.length === 0">
                    <td colspan="6" class="empty-message">您还没有参加任何考试</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>
        </section>

        <div v-if="!learningMenu && scoreDetailExamId" class="app-page detail-page">
          <ScoreDetail
            :exam-id="scoreDetailExamId"
            :exam-title="scoreDetailExamTitle"
            @back="closeScoreDetail"
          />
        </div>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Loading,
  UserFilled,
  ArrowDown,
  HomeFilled,
  EditPen,
  StarFilled,
  Document,
  DataAnalysis,
  DArrowLeft,
  DArrowRight,
  Menu,
  Close,
} from '@element-plus/icons-vue'
import { getExamList, getExamDetail, getMyScore } from '@/api/exam'
import AppBrand from '@/components/ui/AppBrand.vue'
import PageHeader from '@/components/ui/PageHeader.vue'
import StatusBadge from '@/components/ui/StatusBadge.vue'
import Dashboard from './Dashboard.vue'
import ScoreDetail from './ScoreDetail.vue'

const router = useRouter()
const route = useRoute()

const mainContent = ref(null)
const workbenchMenu = ref('home')
const learningMenu = computed(() => {
  if (route.name === 'Practice') return 'practice'
  if (route.name === 'Collection') return 'collection'
  return null
})
const activeMenu = computed(() => learningMenu.value || workbenchMenu.value)
const activeSubMenu = ref('list')
const expandedMenu = ref('')
const isCollapsed = ref(false)
const mobileOpen = ref(false)
let mobileMediaQuery
const loading = ref(false)
const scoreLoading = ref(false)
const scoreDetailExamId = ref(null)
const scoreDetailExamTitle = ref('')

watch(learningMenu, (menu) => {
  mainContent.value?.scrollTo(0, 0)
  if (menu) {
    workbenchMenu.value = 'home'
    closeScoreDetail()
  }
}, { flush: 'post' })

const examList = ref([])
const examScores = ref({})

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

const statusMap = {
  not_started: '未开始',
  normal: '进行中',
  ended: '已结束',
  closed: '已关闭',
  submitted: '已提交',
}

const sortedExamList = computed(() => {
  return [...examList.value].sort((a, b) => {
    const aIsUnfinished = a.exam_status === 'not_started' || a.exam_status === 'normal'
    const bIsUnfinished = b.exam_status === 'not_started' || b.exam_status === 'normal'
    if (aIsUnfinished && !bIsUnfinished) return -1
    if (!aIsUnfinished && bIsUnfinished) return 1
    const aId = a.exam_id || a.id || 0
    const bId = b.exam_id || b.id || 0
    return bId - aId
  })
})

const processedExamList = computed(() => {
  return sortedExamList.value.map((exam) => {
    const examId = getExamId(exam)
    const scoreData = examScores.value[examId] || {}
    const hasScore = scoreData.score !== undefined && scoreData.score !== null

    return {
      ...exam,
      id: examId,
      name: exam.exam_name,
      status: statusMap[exam.exam_status] || exam.exam_status,
      time: formatDateTime(exam.start_time || exam.time),
      score: hasScore ? scoreData.score : undefined,
      hasScore: hasScore,
    }
  })
})

function formatDateTime(value) {
  if (!value) return '未知'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return String(value)
  const pad = (number) => String(number).padStart(2, '0')
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} ${pad(date.getHours())}:${pad(date.getMinutes())}`
}

function getExamId(exam) {
  return exam.exam_id !== undefined ? exam.exam_id : exam.id
}

const participatedExams = computed(() => {
  return examList.value.filter((exam) => {
    const examId = getExamId(exam)
    if (exam.hasParticipated || exam.has_participated) return true
    if (examScores.value[examId]) return true
    return false
  })
})

const scoreList = computed(() => {
  return participatedExams.value.map((exam) => {
    const examId = getExamId(exam)
    const scoreData = examScores.value[examId] || {}
    const hasScore = scoreData.score !== undefined && scoreData.score !== null

    return {
      examId: examId,
      paperId: scoreData.paper_id || exam.paperId || exam.paper_id,
      examTitle: exam.exam_name || exam.title || exam.name || '未知考试',
      totalScore: hasScore ? scoreData.score : '待批改',
      objectiveScore:
        hasScore && scoreData.objective_score !== undefined ? scoreData.objective_score : '-',
      subjectiveScore:
        hasScore && scoreData.subjective_score !== undefined ? scoreData.subjective_score : '-',
      hasScore: hasScore,
    }
  })
})

onMounted(async () => {
  mobileMediaQuery = window.matchMedia('(max-width: 860px)')
  mobileMediaQuery.addEventListener('change', handleViewportChange)
  document.addEventListener('keydown', handleNavKeydown)
  loading.value = true
  try {
    const response = await getExamList()
    console.log('ExamStatus 考试列表返回:', response)
    if (response.code === 200 && response.list) {
      examList.value = response.list
    } else if (response.data) {
      examList.value = Array.isArray(response.data) ? response.data : response.data.list || []
    } else if (response.list) {
      examList.value = response.list
    } else if (Array.isArray(response)) {
      examList.value = response
    }
    console.log('ExamStatus 解析后的考试列表:', examList.value)
    await loadExamDetails()
    await loadScores()
  } catch (error) {
    console.error('获取考试列表失败', error)
    ElMessage.error('获取考试列表失败，请稍后重试')
  } finally {
    loading.value = false
  }
})

onBeforeUnmount(() => {
  mobileMediaQuery?.removeEventListener('change', handleViewportChange)
  document.removeEventListener('keydown', handleNavKeydown)
})

function handleViewportChange(event) {
  if (event.matches) {
    isCollapsed.value = false
  } else {
    mobileOpen.value = false
  }
}

function handleNavKeydown(event) {
  if (event.key === 'Escape') mobileOpen.value = false
}

async function loadExamDetails() {
  for (const exam of examList.value) {
    const examId = exam.exam_id || exam.id
    try {
      const detailRes = await getExamDetail(examId)
      if (detailRes && detailRes.data) {
        exam.start_time = detailRes.data.start_time || exam.start_time
        exam.end_time = detailRes.data.end_time || exam.end_time
        exam.duration = detailRes.data.duration || exam.duration
      } else if (detailRes && detailRes.start_time) {
        exam.start_time = detailRes.start_time || exam.start_time
        exam.end_time = detailRes.end_time || exam.end_time
        exam.duration = detailRes.duration || exam.duration
      }
    } catch {
      // 详情获取失败时继续使用列表中的原始数据。
    }
  }
}

function switchMenu(menu) {
  workbenchMenu.value = menu
  mobileOpen.value = false
  if (learningMenu.value) {
    router.push({ name: 'ExamStatus' })
  }
}

function toggleSubMenu(menu) {
  if (learningMenu.value) {
    expandedMenu.value = menu
    switchSubMenu(menu, 'list')
    return
  }
  if (expandedMenu.value === menu) {
    expandedMenu.value = ''
  } else {
    expandedMenu.value = menu
    workbenchMenu.value = menu
    activeSubMenu.value = 'list'
    if (menu === 'score') {
      loadScores()
    }
  }
}

function switchSubMenu(menu, subMenu) {
  activeSubMenu.value = subMenu
  switchMenu(menu)
  if (menu === 'score') {
    loadScores()
  }
}

function handleDashboardNavigate(target) {
  if (target === 'practice') {
    goToPractice()
  } else if (target === 'collection') {
    goToCollection()
  } else if (target === 'exam') {
    expandedMenu.value = 'exam'
    workbenchMenu.value = 'exam'
    activeSubMenu.value = 'list'
  } else if (target === 'score') {
    expandedMenu.value = 'score'
    workbenchMenu.value = 'score'
    activeSubMenu.value = 'list'
    loadScores()
  }
}

async function loadScores() {
  scoreLoading.value = true
  examScores.value = {}

  try {
    for (const exam of examList.value) {
      const examId = exam.exam_id || exam.id

      try {
        const scoreRes = await getMyScore(examId, { silent: true })
        const data = scoreRes.data || scoreRes

        if (data.score !== undefined && data.score !== null) {
          examScores.value[examId] = {
            score: data.score,
            objective_score: data.objective_score,
            subjective_score: data.subjective_score,
            paper_id: data.paper_id,
          }
        } else if (data.total_score !== undefined) {
          examScores.value[examId] = {
            score: data.total_score,
            objective_score: data.objective_score,
            subjective_score: data.subjective_score,
            paper_id: data.paper_id,
          }
        }
      } catch {
        // 未参加或未批改的考试不写入成绩。
      }
    }
  } catch (error) {
    console.error('加载成绩失败', error)
  } finally {
    scoreLoading.value = false
  }
}

function goToPractice() {
  mobileOpen.value = false
  router.push('/practice')
}

function goToCollection() {
  mobileOpen.value = false
  router.push('/collection')
}

function enterExam(examId) {
  router.push(`/exam-waiting?examId=${examId}`)
}

function canEnterExam(exam) {
  if (exam.exam_status === 'normal') {
    return true
  }
  if (exam.exam_status === 'not_started' && exam.start_time) {
    const startTimestamp = new Date(exam.start_time).getTime()
    const now = Date.now()
    const tenMinutesMs = 10 * 60 * 1000
    return now >= startTimestamp - tenMinutesMs && now < startTimestamp
  }
  return false
}

function viewScoreDetail(item) {
  scoreDetailExamId.value = item.paperId
  scoreDetailExamTitle.value = item.examTitle
}

function closeScoreDetail() {
  scoreDetailExamId.value = null
  scoreDetailExamTitle.value = ''
}

function handleUserCommand(command) {
  if (command === 'logout') {
    handleLogout()
  }
}

function handleLogout() {
  ElMessageBox.confirm('确定要退出登录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning',
  })
    .then(() => {
      localStorage.removeItem('token')
      localStorage.removeItem('userInfo')
      ElMessage.success('退出登录成功')
      router.push('/login')
    })
    .catch(() => {})
}
</script>

<style scoped>
.layout-container {
  display: flex;
  flex-direction: column;
  width: 100%;
  height: 100vh;
  height: 100dvh;
  overflow: hidden;
  color: var(--ink-950);
  background: var(--gradient-page);
}

.top-navbar {
  z-index: 10;
  display: flex;
  flex: 0 0 var(--header-height);
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding: 0 26px;
  background: linear-gradient(90deg, var(--brand-900) 0%, var(--brand-800) 100%);
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.navbar-left {
  display: flex;
  align-items: center;
  min-width: 0;
  gap: 22px;
}

.navbar-right {
  display: flex;
  align-items: center;
  min-width: 0;
}

.mobile-nav-toggle {
  display: none;
  width: 38px;
  height: 38px;
  flex: 0 0 auto;
  color: #ffffff;
  background: rgba(255, 255, 255, 0.07);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: var(--radius-sm);
  cursor: pointer;
  place-items: center;
}

.nav-scrim {
  display: none;
}

.navbar-divider {
  width: 1px;
  height: 24px;
  background: rgba(255, 255, 255, 0.16);
}

.workspace-name {
  color: rgba(226, 241, 252, 0.72);
  font-size: 13px;
  letter-spacing: 0.12em;
  white-space: nowrap;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 6px 8px;
  color: #ffffff;
  background: transparent;
  border: 0;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: background-color 160ms ease;
}

.user-info:hover {
  background: rgba(255, 255, 255, 0.08);
}

.user-avatar {
  display: grid;
  width: 34px;
  height: 34px;
  color: #ffffff;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: 50%;
  place-items: center;
}

.user-name {
  max-width: 140px;
  overflow: hidden;
  font-size: 13px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.dropdown-arrow {
  color: rgba(226, 241, 252, 0.6);
  font-size: 12px;
}

.layout-body {
  display: flex;
  flex: 1;
  min-height: 0;
  overflow: hidden;
}

.sidebar {
  display: flex;
  flex: 0 0 var(--sidebar-width);
  flex-direction: column;
  width: var(--sidebar-width);
  overflow: hidden;
  color: rgba(226, 241, 252, 0.76);
  background: var(--gradient-sidebar);
  border-right: 1px solid rgba(255, 255, 255, 0.06);
  transition: width 220ms var(--ease-out), flex-basis 220ms var(--ease-out);
}

.sidebar.collapsed {
  flex-basis: 72px;
  width: 72px;
}

.sidebar-user {
  display: flex;
  align-items: center;
  gap: 12px;
  min-height: 92px;
  padding: 18px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.sidebar-close {
  display: none;
  width: 32px;
  height: 32px;
  margin-left: auto;
  color: rgba(226, 241, 252, 0.72);
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: var(--radius-sm);
  cursor: pointer;
  place-items: center;
}

.sidebar-avatar {
  display: grid;
  flex: 0 0 38px;
  width: 38px;
  height: 38px;
  color: #d9effc;
  background: rgba(59, 155, 213, 0.24);
  border: 1px solid rgba(139, 197, 231, 0.24);
  border-radius: 50%;
  place-items: center;
}

.sidebar-user-info {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.sidebar.collapsed .sidebar-user-info,
.sidebar.collapsed .menu-text,
.sidebar.collapsed .submenu-arrow {
  display: none;
}

.sidebar-username {
  overflow: hidden;
  color: #ffffff;
  font-size: 14px;
  font-weight: 600;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.sidebar-role {
  margin-top: 2px;
  color: rgba(206, 231, 246, 0.5);
  font-size: 11px;
  white-space: nowrap;
}

.sidebar-menu {
  flex: 1;
  padding: 18px 12px;
  overflow-x: hidden;
  overflow-y: auto;
}

.menu-group {
  width: 100%;
}

.menu-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  min-height: 46px;
  margin: 3px 0;
  padding: 0 14px;
  color: rgba(226, 241, 252, 0.72);
  background: transparent;
  border: 0;
  border-radius: var(--radius-sm);
  font-size: 14px;
  text-align: left;
  cursor: pointer;
  transition: color 160ms ease, background-color 160ms ease;
}

.menu-item:hover {
  color: #ffffff;
  background: rgba(255, 255, 255, 0.07);
}

.menu-item.active {
  color: #ffffff;
  background: var(--gradient-active);
  box-shadow: 0 8px 18px rgba(13, 40, 88, 0.34);
}

.menu-item.active::before {
  position: absolute;
  top: 50%;
  right: 12px;
  left: auto;
  width: 5px;
  height: 5px;
  background: #ffffff;
  border-radius: 50%;
  content: '';
  transform: translateY(-50%);
}

.sidebar.collapsed .menu-item {
  justify-content: center;
  padding: 0;
}

.menu-text {
  flex: 1;
  white-space: nowrap;
}

.submenu-arrow {
  font-size: 12px;
  transition: transform 180ms ease;
}

.submenu-arrow.rotated {
  transform: rotate(180deg);
}

.submenu {
  padding: 2px 0 6px 44px;
}

.submenu-item {
  display: block;
  width: 100%;
  padding: 8px 10px;
  color: rgba(206, 231, 246, 0.56);
  background: transparent;
  border: 0;
  border-radius: 4px;
  font-size: 12px;
  text-align: left;
  cursor: pointer;
}

.submenu-item:hover,
.submenu-item.active {
  color: #ffffff;
  background: rgba(255, 255, 255, 0.06);
}

.collapse-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 48px;
  padding: 0 12px;
  color: rgba(206, 231, 246, 0.58);
  background: transparent;
  border: 0;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
  font-size: 12px;
  cursor: pointer;
}

.collapse-btn:hover {
  color: #ffffff;
  background: rgba(255, 255, 255, 0.05);
}

.main-content {
  flex: 1;
  min-width: 0;
  padding: clamp(20px, 3vw, 38px);
  overflow: auto;
  background: var(--gradient-page);
}

.content-page,
.detail-page {
  width: 100%;
}

.info-card {
  overflow: hidden;
}

.table-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 20px 24px;
  border-bottom: 1px solid var(--line);
}

.section-kicker {
  display: block;
  margin-bottom: 2px;
  color: var(--ink-500);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.16em;
}

.table-heading h2 {
  margin: 0;
  font-family: var(--font-display);
  font-size: 18px;
  letter-spacing: 0.04em;
}

.record-count {
  flex: 0 0 auto;
  padding: 4px 10px;
  color: var(--ink-600);
  background: var(--surface-muted);
  border: 1px solid var(--line);
  border-radius: 999px;
  font-size: 12px;
}

.loading-container {
  display: grid;
  min-height: 260px;
  color: var(--ink-600);
  place-content: center;
  place-items: center;
  text-align: center;
}

.loading-container p {
  margin: 12px 0 0;
}

.loading-icon {
  font-size: 28px;
  animation: rotate 1.8s linear infinite;
}

@keyframes rotate {
  to {
    transform: rotate(360deg);
  }
}

.table-scroll {
  width: 100%;
  overflow-x: auto;
  overscroll-behavior-x: contain;
}

.info-table {
  width: 100%;
  min-width: 790px;
  border-collapse: collapse;
  border-spacing: 0;
}

.score-table {
  min-width: 720px;
}

.info-table th {
  padding: 13px 20px;
  color: var(--ink-600);
  background: var(--surface-muted);
  border-bottom: 1px solid var(--line);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-align: left;
  white-space: nowrap;
}

.info-table td {
  padding: 17px 20px;
  color: var(--ink-800);
  border-bottom: 1px solid var(--line);
  font-size: 13px;
  vertical-align: middle;
}

.info-table tbody tr:last-child td {
  border-bottom: 0;
}

.info-table tbody tr:hover td {
  background: var(--brand-50);
}

.exam-id {
  color: var(--ink-500) !important;
  font-size: 12px !important;
}

.exam-name {
  min-width: 210px;
  color: var(--ink-950) !important;
  font-weight: 600;
}

.score-value {
  color: var(--jade);
  font-size: 16px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.score-pending,
.no-action {
  color: var(--ink-500);
}

.empty-message {
  height: 180px;
  color: var(--ink-500) !important;
  text-align: center;
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

.detail-page {
  padding: clamp(16px, 2vw, 26px);
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-sm);
}

@media (max-width: 960px) {
  .workspace-name,
  .navbar-divider {
    display: none;
  }

  .layout-body {
    flex-direction: column;
  }

  .sidebar,
  .sidebar.collapsed {
    flex: 0 0 auto;
    width: 100%;
    border-right: 0;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  }

  .sidebar-user,
  .collapse-btn {
    display: none;
  }

  .sidebar-menu {
    display: flex;
    gap: 4px;
    padding: 8px 14px;
    overflow-x: auto;
    overflow-y: hidden;
  }

  .menu-group {
    flex: 0 0 auto;
    width: auto;
  }

  .menu-item,
  .sidebar.collapsed .menu-item {
    justify-content: flex-start;
    width: auto;
    min-height: 42px;
    margin: 0;
    padding: 0 14px;
    white-space: nowrap;
  }

  .sidebar.collapsed .menu-text {
    display: inline;
  }

  .submenu-arrow {
    display: none;
  }

  .submenu {
    display: none;
  }

  .menu-item.active::before {
    top: auto;
    right: 14px;
    bottom: 0;
    left: 14px;
    width: auto;
    height: 2px;
    transform: none;
  }

  .main-content {
    padding: 24px;
  }
}

@media (max-width: 860px) {
  .mobile-nav-toggle {
    display: grid;
  }

  .layout-body {
    position: relative;
    flex-direction: row;
  }

  .sidebar,
  .sidebar.collapsed {
    position: fixed;
    z-index: 50;
    top: var(--header-height);
    bottom: 0;
    left: 0;
    display: flex;
    width: min(84vw, 280px);
    flex-direction: column;
    border-right: 1px solid rgba(255, 255, 255, 0.08);
    border-bottom: 0;
    box-shadow: 18px 0 48px rgba(23, 42, 50, 0.24);
    transform: translateX(-102%);
    transition: transform 220ms var(--ease-out);
  }

  .sidebar.is-mobile-open {
    transform: translateX(0);
  }

  .sidebar-user {
    display: flex;
  }

  .sidebar-close {
    display: grid;
  }

  .sidebar-menu {
    display: block;
    padding: 16px 12px;
    overflow-x: hidden;
    overflow-y: auto;
  }

  .menu-group {
    width: 100%;
  }

  .menu-item,
  .sidebar.collapsed .menu-item {
    justify-content: flex-start;
    width: 100%;
    min-height: 46px;
    margin: 3px 0;
    padding: 0 14px;
  }

  .sidebar.collapsed .menu-text,
  .submenu-arrow {
    display: inline-flex;
  }

  .submenu {
    display: block;
  }

  .menu-item.active::before {
    top: 50%;
    right: auto;
    bottom: auto;
    left: 0;
    width: 3px;
    height: 20px;
    transform: translateY(-50%);
  }

  .nav-scrim {
    position: fixed;
    z-index: 45;
    inset: var(--header-height) 0 0;
    display: block;
    background: rgba(23, 42, 50, 0.45);
    border: 0;
    backdrop-filter: blur(2px);
  }
}

@media (max-width: 640px) {
  .top-navbar {
    padding: 0 16px;
  }

  .top-navbar :deep(.brand-copy strong) {
    font-size: 17px;
  }

  .top-navbar :deep(.brand-copy small) {
    display: none;
  }

  .user-name {
    display: none;
  }

  .user-info {
    gap: 5px;
    padding-right: 0;
  }

  .main-content {
    padding: 20px 14px 28px;
  }

  .table-heading {
    padding: 16px;
  }

  .record-count {
    font-size: 11px;
  }

  .detail-page {
    padding: 12px;
  }
}
</style>
