<template>
  <div class="super-admin-layout" :class="{ 'is-collapsed': isCollapsed }">
    <button
      v-if="isMobile && mobileOpen"
      class="sidebar-overlay"
      type="button"
      aria-label="关闭导航菜单"
      @click="mobileOpen = false"
    />

    <aside
      id="super-admin-navigation"
      class="sidebar"
      :class="{ 'is-mobile-open': mobileOpen }"
      :aria-hidden="isMobile && !mobileOpen ? 'true' : undefined"
      :inert="isMobile && !mobileOpen ? true : undefined"
    >
      <div class="sidebar-header">
        <router-link
          class="brand-link"
          to="/super-admin/home"
          aria-label="生情熟知超级管理员工作台"
          @click="mobileOpen = false"
        >
          <AppBrand inverse :compact="isCollapsed && !isMobile" />
        </router-link>
        <button class="mobile-close icon-button" type="button" aria-label="关闭导航" @click="mobileOpen = false">
          <el-icon :size="20"><Close /></el-icon>
        </button>
      </div>

      <div class="console-label" :class="{ 'is-compact': isCollapsed && !isMobile }">
        <span class="console-label__line"></span>
        <span>生情熟知管理端</span>
      </div>

      <nav class="sidebar-nav" aria-label="超级管理员功能导航">
        <div v-for="group in navigation" :key="group.label" class="nav-group">
          <div class="nav-group__label">{{ group.label }}</div>
          <router-link
            v-for="item in group.items"
            :key="item.path"
            :to="item.path"
            class="nav-item"
            :title="isCollapsed && !isMobile ? item.label : undefined"
            @click="mobileOpen = false"
          >
            <el-icon :size="19"><component :is="item.icon" /></el-icon>
            <span class="nav-item__label">{{ item.label }}</span>
            <span class="nav-item__marker" aria-hidden="true"></span>
          </router-link>
        </div>
      </nav>

      <div class="sidebar-footer">
        <div class="archive-note">
          <el-icon :size="18"><Collection /></el-icon>
          <div class="archive-note__copy">
            <strong>考务资料集中管理</strong>
            <span>规范流程，留存有据</span>
          </div>
        </div>
        <button
          class="collapse-button"
          type="button"
          :aria-label="isCollapsed ? '展开侧栏' : '折叠侧栏'"
          :aria-expanded="!isCollapsed"
          @click="isCollapsed = !isCollapsed"
        >
          <el-icon :size="18"><Expand v-if="isCollapsed" /><Fold v-else /></el-icon>
          <span>{{ isCollapsed ? '' : '折叠导航' }}</span>
        </button>
      </div>
    </aside>

    <div class="workspace">
      <header class="workspace-header">
        <div class="workspace-header__left">
          <button
            class="mobile-menu icon-button"
            type="button"
            aria-label="打开导航菜单"
            aria-controls="super-admin-navigation"
            :aria-expanded="mobileOpen"
            @click="mobileOpen = true"
          >
            <el-icon :size="21"><Menu /></el-icon>
          </button>
          <div class="breadcrumb" aria-label="当前位置">
            <router-link to="/super-admin/home">管理工作台</router-link>
            <el-icon v-if="pageTitle !== '管理工作台'" :size="13"><ArrowRight /></el-icon>
            <strong v-if="pageTitle !== '管理工作台'">{{ pageTitle }}</strong>
          </div>
        </div>

        <el-dropdown trigger="click" @command="handleCommand">
          <button class="user-menu" type="button" aria-label="打开用户菜单">
            <span class="user-avatar" aria-hidden="true">管</span>
            <span class="user-copy">
              <strong>超级管理员</strong>
              <small>工号 {{ userStore.userInfo?.jobNumber || userStore.userInfo?.username || '未知' }}</small>
            </span>
            <el-icon class="user-caret" :size="14"><ArrowDown /></el-icon>
          </button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="home">
                <el-icon><HomeFilled /></el-icon>返回工作台
              </el-dropdown-item>
              <el-dropdown-item command="logout" divided>
                <el-icon><SwitchButton /></el-icon>退出登录
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </header>

      <main id="main-content" class="main-content" tabindex="-1">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  ArrowDown,
  ArrowRight,
  Close,
  Collection,
  DocumentAdd,
  DocumentChecked,
  Expand,
  Fold,
  HomeFilled,
  Menu,
  Monitor,
  Search,
  Setting,
  SwitchButton,
  UploadFilled,
} from '@element-plus/icons-vue'
import AppBrand from '@/components/ui/AppBrand.vue'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const isCollapsed = ref(false)
const mobileOpen = ref(false)
const isMobile = ref(false)
let mediaQuery

const navigation = [
  {
    label: '总览',
    items: [{ path: '/super-admin/home', label: '管理工作台', icon: HomeFilled }],
  },
  {
    label: '考务与成绩',
    items: [
      { path: '/super-admin/inquire', label: '成绩查询', icon: Search },
      { path: '/super-admin/setexam', label: '考试配置', icon: Setting },
      { path: '/super-admin/checkexamstate', label: '考试监控', icon: Monitor },
      { path: '/super-admin/exam-check', label: '试卷检查', icon: DocumentChecked },
    ],
  },
  {
    label: '基础资源',
    items: [
      { path: '/super-admin/question-manage', label: '题库管理', icon: DocumentAdd },
      { path: '/super-admin/import-database', label: '基础数据导入', icon: UploadFilled },
    ],
  },
]

const pageTitle = computed(() => (route.path === '/super-admin/home' ? '管理工作台' : route.meta.title || '管理工作台'))

watch(
  () => route.path,
  () => {
    mobileOpen.value = false
  },
)

function syncViewport(event) {
  isMobile.value = event.matches
  if (!event.matches) mobileOpen.value = false
}

function handleKeydown(event) {
  if (event.key === 'Escape' && mobileOpen.value) mobileOpen.value = false
}

onMounted(() => {
  mediaQuery = window.matchMedia('(max-width: 900px)')
  syncViewport(mediaQuery)
  mediaQuery.addEventListener('change', syncViewport)
  window.addEventListener('keydown', handleKeydown)
})

onBeforeUnmount(() => {
  mediaQuery?.removeEventListener('change', syncViewport)
  window.removeEventListener('keydown', handleKeydown)
})

function handleCommand(command) {
  if (command === 'home') router.push('/super-admin/home')
  if (command === 'logout') handleLogout()
}

async function handleLogout() {
  try {
    await ElMessageBox.confirm('确定要退出登录吗？', '退出登录', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    })
    await userStore.logout()
    ElMessage.success('已退出登录')
    router.push('/login')
  } catch {
    // 用户取消退出时保留当前页面。
  }
}
</script>

<style scoped>
.super-admin-layout {
  --current-sidebar-width: var(--sidebar-width);
  display: flex;
  width: 100%;
  min-height: 100vh;
  min-height: 100dvh;
  background: var(--paper);
}

.sidebar {
  position: fixed;
  inset: 0 auto 0 0;
  z-index: 30;
  display: flex;
  width: var(--current-sidebar-width);
  min-height: 100vh;
  min-height: 100dvh;
  flex-direction: column;
  overflow: hidden;
  color: #f6fbff;
  background: linear-gradient(180deg, var(--brand-900) 0%, var(--brand-950) 100%);
  border-right: 1px solid rgba(255, 255, 255, 0.06);
  transition: width 240ms var(--ease-out), transform 240ms var(--ease-out);
}

.sidebar::after {
  position: absolute;
  right: -54px;
  bottom: 92px;
  width: 150px;
  height: 150px;
  border: 1px solid rgba(255, 255, 255, 0.035);
  border-radius: 50%;
  box-shadow: 0 0 0 24px rgba(255, 255, 255, 0.018), 0 0 0 48px rgba(255, 255, 255, 0.012);
  content: '';
  pointer-events: none;
}

.sidebar-header {
  display: flex;
  min-height: 88px;
  align-items: center;
  justify-content: space-between;
  padding: 20px 22px;
}

.brand-link {
  display: inline-flex;
  min-width: 0;
}

.console-label {
  display: flex;
  align-items: center;
  gap: 9px;
  margin: 0 22px 22px;
  color: rgba(213, 236, 250, 0.6);
  font-size: 10px;
  letter-spacing: 0.11em;
  white-space: nowrap;
}

.console-label__line {
  width: 16px;
  height: 1px;
  flex: 0 0 auto;
  background: var(--brand-300, #8bc0e2);
}

.sidebar-nav {
  position: relative;
  z-index: 1;
  flex: 1;
  overflow-x: hidden;
  overflow-y: auto;
  padding: 0 14px 24px;
}

.nav-group + .nav-group {
  margin-top: 22px;
}

.nav-group__label {
  height: 26px;
  padding: 0 12px;
  color: rgba(190, 223, 243, 0.5);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.16em;
  white-space: nowrap;
}

.nav-item {
  position: relative;
  display: flex;
  min-height: 46px;
  align-items: center;
  gap: 12px;
  margin: 3px 0;
  padding: 10px 12px;
  color: rgba(226, 241, 252, 0.72);
  border: 1px solid transparent;
  border-radius: 8px;
  font-size: 14px;
  transition: color 160ms ease, background-color 160ms ease, border-color 160ms ease;
  white-space: nowrap;
}

.nav-item:hover {
  color: #ffffff;
  background: rgba(255, 255, 255, 0.07);
}

.nav-item.router-link-active {
  color: #ffffff;
  background: rgba(59, 155, 213, 0.26);
  border-color: rgba(139, 197, 231, 0.24);
}

.nav-item.router-link-active .el-icon {
  color: #eaf6ff;
}

.nav-item__marker {
  position: absolute;
  right: 10px;
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: transparent;
}

.nav-item.router-link-active .nav-item__marker {
  background: var(--brand-200);
}

.sidebar-footer {
  position: relative;
  z-index: 1;
  padding: 16px 14px 18px;
  border-top: 1px solid rgba(255, 255, 255, 0.07);
}

.archive-note {
  display: flex;
  align-items: center;
  gap: 11px;
  margin: 0 8px 16px;
  color: rgba(190, 223, 243, 0.56);
}

.archive-note__copy {
  display: flex;
  flex-direction: column;
  white-space: nowrap;
}

.archive-note strong {
  color: rgba(232, 246, 253, 0.82);
  font-size: 11px;
  font-weight: 600;
}

.archive-note span {
  margin-top: 2px;
  font-size: 10px;
}

.collapse-button {
  display: flex;
  width: 100%;
  min-height: 38px;
  align-items: center;
  justify-content: center;
  gap: 9px;
  color: rgba(213, 236, 250, 0.6);
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.09);
  border-radius: 7px;
  cursor: pointer;
  font-size: 12px;
}

.collapse-button:hover {
  color: #ffffff;
  background: rgba(255, 255, 255, 0.07);
}

.workspace {
  width: calc(100% - var(--current-sidebar-width));
  min-width: 0;
  min-height: 100vh;
  margin-left: var(--current-sidebar-width);
  transition: width 240ms var(--ease-out), margin-left 240ms var(--ease-out);
}

.workspace-header {
  position: sticky;
  top: 0;
  z-index: 20;
  display: flex;
  height: var(--header-height);
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding: 0 clamp(20px, 3vw, 42px);
  background: rgba(255, 255, 255, 0.94);
  border-bottom: 1px solid var(--border);
  backdrop-filter: blur(12px);
}

.workspace-header__left,
.breadcrumb,
.user-menu {
  display: flex;
  align-items: center;
}

.breadcrumb {
  gap: 9px;
  color: var(--ink-500);
  font-size: 12px;
}

.breadcrumb a {
  color: var(--ink-600);
}

.breadcrumb strong {
  color: var(--ink-800);
  font-weight: 600;
}

.user-menu {
  gap: 10px;
  padding: 6px 8px;
  color: var(--ink-900);
  background: transparent;
  border: 0;
  border-radius: 8px;
  cursor: pointer;
  text-align: left;
}

.user-menu:hover {
  background: var(--surface-muted);
}

.user-avatar {
  display: grid;
  width: 36px;
  height: 36px;
  flex: 0 0 auto;
  place-items: center;
  color: #ffffff;
  background: linear-gradient(150deg, var(--brand-600), var(--brand-800));
  border-radius: 9px 9px 9px 3px;
  font-family: var(--font-display);
  font-size: 15px;
  font-weight: 600;
}

.user-copy {
  display: flex;
  flex-direction: column;
  line-height: 1.35;
}

.user-copy strong {
  font-size: 13px;
}

.user-copy small {
  margin-top: 3px;
  color: var(--ink-500);
  font-size: 10px;
}

.user-caret {
  color: var(--ink-500);
}

.main-content {
  min-height: calc(100vh - var(--header-height));
  padding: 30px clamp(20px, 3vw, 42px) 48px;
  outline: none;
}

.icon-button {
  display: inline-grid;
  width: 40px;
  height: 40px;
  place-items: center;
  color: inherit;
  background: transparent;
  border: 0;
  border-radius: 8px;
  cursor: pointer;
}

.mobile-menu,
.mobile-close,
.sidebar-overlay {
  display: none;
}

.is-collapsed {
  --current-sidebar-width: 80px;
}

.is-collapsed .sidebar-header {
  justify-content: center;
  padding-inline: 16px;
}

.is-collapsed .console-label {
  justify-content: center;
  margin-inline: 16px;
}

.is-collapsed .console-label span:last-child,
.is-collapsed .nav-item__label,
.is-collapsed .nav-item__marker,
.is-collapsed .archive-note__copy,
.is-collapsed .collapse-button span {
  display: none;
}

.is-collapsed .nav-group__label {
  height: 12px;
  padding: 0;
  color: transparent;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

.is-collapsed .nav-group {
  margin-top: 18px;
}

.is-collapsed .nav-item {
  justify-content: center;
  padding-inline: 0;
}

.is-collapsed .archive-note {
  justify-content: center;
  margin-inline: 0;
}

@media (max-width: 900px) {
  .super-admin-layout,
  .is-collapsed {
    --current-sidebar-width: 0px;
  }

  .sidebar {
    width: min(286px, 86vw);
    transform: translateX(-100%);
    box-shadow: 18px 0 50px rgba(15, 53, 86, 0.24);
  }

  .sidebar.is-mobile-open {
    transform: translateX(0);
  }

  .sidebar-overlay {
    position: fixed;
    inset: 0;
    z-index: 29;
    display: block;
    width: 100%;
    height: 100%;
    padding: 0;
    background: rgba(15, 53, 86, 0.46);
    border: 0;
    backdrop-filter: blur(2px);
  }

  .mobile-menu,
  .mobile-close {
    display: inline-grid;
  }

  .mobile-menu {
    margin-left: -8px;
    color: var(--ink-800);
  }

  .mobile-close {
    color: rgba(236, 247, 253, 0.8);
  }

  .workspace-header__left {
    gap: 8px;
  }

  .workspace {
    width: 100%;
    margin-left: 0;
  }

  .main-content {
    padding-top: 24px;
  }
}

@media (max-width: 560px) {
  .workspace-header {
    padding-inline: 16px;
  }

  .breadcrumb a,
  .breadcrumb .el-icon,
  .user-copy,
  .user-caret {
    display: none;
  }

  .breadcrumb strong {
    font-family: var(--font-display);
    font-size: 14px;
    font-weight: 600;
  }

  .user-menu {
    padding: 3px;
  }

  .main-content {
    padding: 20px 14px 36px;
  }
}
</style>
