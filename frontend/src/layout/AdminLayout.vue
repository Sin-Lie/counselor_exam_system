<template>
  <div class="admin-layout" :class="{ 'is-mobile': isMobile }">
    <aside
      class="admin-sidebar"
      :class="{
        'is-collapsed': sidebarCompact,
        'is-mobile-open': isMobile && mobileOpen,
      }"
      :aria-label="'管理员导航'"
    >
      <div class="sidebar-brand">
        <AppBrand :inverse="true" :compact="sidebarCompact" />
      </div>

      <div class="nav-caption">{{ sidebarCompact ? '导航' : '功能导航' }}</div>
      <el-menu
        :default-active="activeMenu"
        :collapse="sidebarCompact"
        :collapse-transition="false"
        router
        class="admin-menu"
      >
        <el-menu-item index="/admin/correct-list">
          <el-icon><Edit /></el-icon>
          <template #title>阅卷管理</template>
        </el-menu-item>
        <el-menu-item index="/admin/statistics">
          <el-icon><DataAnalysis /></el-icon>
          <template #title>考试统计</template>
        </el-menu-item>
        <el-menu-item index="/admin/user-manage">
          <el-icon><User /></el-icon>
          <template #title>用户管理</template>
        </el-menu-item>
        <el-menu-item index="/admin/question-manage">
          <el-icon><Document /></el-icon>
          <template #title>题库管理</template>
        </el-menu-item>
        <el-menu-item index="/admin/exam-manage">
          <el-icon><Files /></el-icon>
          <template #title>考试管理</template>
        </el-menu-item>
        <el-menu-item index="/admin/log-manage">
          <el-icon><Clock /></el-icon>
          <template #title>日志管理</template>
        </el-menu-item>
      </el-menu>

      <div class="sidebar-footer">
        <div v-if="!sidebarCompact" class="archive-note">
          <span class="archive-note__mark">档</span>
          <div>
            <strong>考务管理</strong>
            <span>规范留痕 · 有序管理</span>
          </div>
        </div>
        <button
          v-if="!isMobile"
          class="collapse-button"
          type="button"
          :aria-label="isCollapse ? '展开侧栏' : '收起侧栏'"
          :title="isCollapse ? '展开侧栏' : '收起侧栏'"
          @click="toggleCollapse"
        >
          <el-icon><DArrowRight v-if="isCollapse" /><DArrowLeft v-else /></el-icon>
          <span v-if="!isCollapse">收起导航</span>
        </button>
        <button
          v-else
          class="collapse-button mobile-close"
          type="button"
          aria-label="关闭导航"
          @click="mobileOpen = false"
        >
          <el-icon><Close /></el-icon>
          <span>关闭导航</span>
        </button>
      </div>
    </aside>

    <button
      v-if="isMobile && mobileOpen"
      class="sidebar-scrim"
      type="button"
      aria-label="关闭导航遮罩"
      @click="mobileOpen = false"
    ></button>

    <section class="admin-workspace">
      <header class="admin-topbar">
        <div class="topbar-context">
          <button
            v-if="isMobile"
            class="mobile-menu-button"
            type="button"
            aria-label="打开导航"
            @click="mobileOpen = true"
          >
            <el-icon><Menu /></el-icon>
          </button>
          <div class="context-copy">
            <el-breadcrumb separator="/" class="admin-breadcrumb">
              <el-breadcrumb-item :to="{ path: '/admin' }">管理中心</el-breadcrumb-item>
              <el-breadcrumb-item v-if="route.meta.title && route.meta.title !== '首页'">
                {{ route.meta.title }}
              </el-breadcrumb-item>
            </el-breadcrumb>
          </div>
        </div>

        <el-dropdown trigger="click" @command="handleCommand">
          <button class="user-trigger" type="button" aria-label="打开用户菜单">
            <el-avatar :size="36" class="user-avatar">
              {{ userInitial }}
            </el-avatar>
            <span class="user-copy">
              <strong>{{ userStore.userName || '管理员' }}</strong>
              <small>{{ userStore.isSuperAdmin ? '超级管理员' : '管理员' }}</small>
            </span>
            <el-icon class="user-chevron"><ArrowDown /></el-icon>
          </button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="logout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </header>

      <main class="admin-content">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </section>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Edit,
  DataAnalysis,
  User,
  Document,
  Files,
  Clock,
  ArrowDown,
  DArrowLeft,
  DArrowRight,
  Menu,
  Close,
} from '@element-plus/icons-vue'
import AppBrand from '@/components/ui/AppBrand.vue'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const isCollapse = ref(false)
const isMobile = ref(false)
const mobileOpen = ref(false)
let mediaQuery

const sidebarCompact = computed(() => !isMobile.value && isCollapse.value)
const activeMenu = computed(() => {
  if (route.path.startsWith('/admin/correct')) return '/admin/correct-list'
  return route.path
})
const userInitial = computed(() => (userStore.userName || '管').slice(0, 1))

function toggleCollapse() {
  isCollapse.value = !isCollapse.value
}

function handleMediaChange(event) {
  isMobile.value = event.matches
  if (!event.matches) mobileOpen.value = false
}

function handleKeydown(event) {
  if (event.key === 'Escape') mobileOpen.value = false
}

watch(
  () => route.path,
  () => {
    mobileOpen.value = false
  },
)

onMounted(() => {
  mediaQuery = window.matchMedia('(max-width: 860px)')
  isMobile.value = mediaQuery.matches
  mediaQuery.addEventListener('change', handleMediaChange)
  window.addEventListener('keydown', handleKeydown)
})

onBeforeUnmount(() => {
  mediaQuery?.removeEventListener('change', handleMediaChange)
  window.removeEventListener('keydown', handleKeydown)
})

async function handleCommand(command) {
  if (command === 'logout') {
    try {
      await ElMessageBox.confirm('确定要退出登录吗？', '退出登录', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      })
      await userStore.logout()
      ElMessage.success('已退出登录')
      router.push('/login')
    } catch (e) {
      // 用户取消操作，不做任何处理
    }
  }
}
</script>

<style scoped>
.admin-layout {
  --admin-sidebar: var(--sidebar-width);
  display: flex;
  min-height: 100vh;
  background: var(--paper);
}

.admin-sidebar {
  position: fixed;
  z-index: 40;
  inset: 0 auto 0 0;
  display: flex;
  width: var(--admin-sidebar);
  flex-direction: column;
  overflow: hidden;
  color: #f6fbff;
  background: linear-gradient(180deg, var(--brand-900) 0%, var(--brand-950) 100%);
  border-right: 1px solid rgba(255, 255, 255, 0.06);
  transition: width 240ms var(--ease-out), transform 240ms var(--ease-out);
}

.admin-sidebar::after {
  position: absolute;
  right: 18px;
  bottom: 106px;
  width: 74px;
  height: 74px;
  border: 1px solid rgba(255, 255, 255, 0.035);
  border-radius: 50%;
  content: '';
  pointer-events: none;
}

.admin-sidebar.is-collapsed {
  --admin-sidebar: 78px;
}

.sidebar-brand {
  display: flex;
  min-height: var(--header-height);
  align-items: center;
  padding: 0 22px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.09);
}

.is-collapsed .sidebar-brand {
  justify-content: center;
  padding: 0;
}

.nav-caption {
  min-height: 48px;
  padding: 24px 26px 10px;
  overflow: hidden;
  color: rgba(226, 241, 252, 0.48);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.18em;
  white-space: nowrap;
}

.is-collapsed .nav-caption {
  padding-right: 0;
  padding-left: 0;
  text-align: center;
  letter-spacing: 0.08em;
}

.admin-menu {
  flex: 1;
  padding: 4px 12px;
  overflow-x: hidden;
  overflow-y: auto;
  background: transparent;
  border-right: 0;
}

.admin-menu:not(.el-menu--collapse) {
  width: 100%;
}

.admin-menu :deep(.el-menu-item) {
  height: 48px;
  margin: 4px 0;
  padding: 0 14px !important;
  color: rgba(226, 241, 252, 0.72);
  border: 1px solid transparent;
  border-radius: var(--radius-sm);
  font-size: 14px;
  transition: color 160ms ease, background-color 160ms ease, border-color 160ms ease;
}

.admin-menu :deep(.el-menu-item .el-icon) {
  color: rgba(190, 223, 243, 0.62);
  font-size: 18px;
}

.admin-menu :deep(.el-menu-item:hover) {
  color: #ffffff;
  background: rgba(255, 255, 255, 0.07);
}

.admin-menu :deep(.el-menu-item.is-active) {
  color: #ffffff;
  background: rgba(59, 155, 213, 0.26);
  border-color: rgba(139, 197, 231, 0.24);
}

.admin-menu :deep(.el-menu-item.is-active::before) {
  position: absolute;
  left: -13px;
  width: 3px;
  height: 22px;
  background: var(--brand-200);
  border-radius: 0 2px 2px 0;
  content: '';
}

.admin-menu :deep(.el-menu-item.is-active .el-icon) {
  color: #eaf6ff;
}

.admin-menu.el-menu--collapse {
  width: 100%;
  padding: 4px 11px;
}

.admin-menu.el-menu--collapse :deep(.el-menu-item) {
  justify-content: center;
  padding: 0 !important;
}

.sidebar-footer {
  position: relative;
  z-index: 1;
  padding: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}

.archive-note {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 14px;
  padding: 0 4px;
}

.archive-note__mark {
  display: grid;
  width: 30px;
  height: 30px;
  flex: 0 0 auto;
  place-items: center;
  color: #d7eefa;
  border: 1px solid rgba(187, 221, 242, 0.34);
  border-radius: 4px;
  font-family: var(--font-display);
  font-weight: 600;
}

.archive-note div {
  display: flex;
  min-width: 0;
  flex-direction: column;
}

.archive-note strong {
  color: rgba(236, 247, 253, 0.86);
  font-size: 12px;
  font-weight: 600;
}

.archive-note div span {
  color: rgba(206, 231, 246, 0.52);
  font-size: 10px;
  letter-spacing: 0.06em;
}

.collapse-button {
  display: flex;
  width: 100%;
  height: 36px;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: rgba(213, 236, 250, 0.62);
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.09);
  border-radius: var(--radius-sm);
  cursor: pointer;
  font-size: 12px;
}

.collapse-button:hover {
  color: #ffffff;
  background: rgba(255, 255, 255, 0.08);
}

.admin-workspace {
  width: calc(100% - var(--admin-sidebar));
  min-width: 0;
  min-height: 100vh;
  margin-left: var(--admin-sidebar);
  transition: width 240ms var(--ease-out), margin-left 240ms var(--ease-out);
}

.admin-layout:has(.admin-sidebar.is-collapsed) {
  --admin-sidebar: 78px;
}

.admin-topbar {
  position: sticky;
  z-index: 30;
  top: 0;
  display: flex;
  height: var(--header-height);
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding: 0 30px;
  background: rgba(255, 255, 255, 0.96);
  border-bottom: 1px solid var(--border);
}

.topbar-context,
.user-trigger {
  display: flex;
  align-items: center;
}

.topbar-context {
  min-width: 0;
  gap: 12px;
}

.context-copy {
  min-width: 0;
}

.admin-breadcrumb {
  line-height: 1.4;
}

.admin-breadcrumb :deep(.el-breadcrumb__inner) {
  color: var(--ink-600);
  font-size: 12px;
  font-weight: 500;
}

.admin-breadcrumb :deep(.el-breadcrumb__item:last-child .el-breadcrumb__inner) {
  color: var(--ink-950);
  font-weight: 700;
}

.user-trigger {
  gap: 10px;
  padding: 5px 7px;
  color: var(--ink-950);
  background: transparent;
  border: 0;
  border-radius: var(--radius-sm);
  cursor: pointer;
  text-align: left;
}

.user-trigger:hover {
  background: var(--surface-muted);
}

.user-avatar {
  flex: 0 0 auto;
  color: #ffffff;
  background: linear-gradient(150deg, var(--brand-600), var(--brand-800));
  font-family: var(--font-display);
  font-size: 15px;
  font-weight: 600;
}

.user-copy {
  display: flex;
  min-width: 88px;
  flex-direction: column;
  line-height: 1.35;
}

.user-copy strong {
  overflow: hidden;
  font-size: 13px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.user-copy small {
  margin-top: 2px;
  color: var(--ink-600);
  font-size: 10px;
}

.user-chevron {
  color: var(--ink-500);
  font-size: 12px;
}

.admin-content {
  min-height: calc(100vh - var(--header-height));
  padding: 28px 30px 40px;
}

.mobile-menu-button {
  display: grid;
  width: 38px;
  height: 38px;
  flex: 0 0 auto;
  place-items: center;
  color: var(--ink-800);
  background: var(--surface-muted);
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  cursor: pointer;
  font-size: 20px;
}

.sidebar-scrim {
  display: none;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 180ms ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

@media (max-width: 860px) {
  .admin-layout,
  .admin-layout:has(.admin-sidebar.is-collapsed) {
    --admin-sidebar: min(84vw, 280px);
  }

  .admin-sidebar {
    width: var(--admin-sidebar);
    transform: translateX(-100%);
    box-shadow: var(--shadow-md);
  }

  .admin-sidebar.is-mobile-open {
    transform: translateX(0);
  }

  .admin-workspace {
    width: 100%;
    margin-left: 0;
  }

  .sidebar-scrim {
    position: fixed;
    z-index: 35;
    inset: 0;
    display: block;
    background: rgba(15, 53, 86, 0.46);
    border: 0;
    backdrop-filter: blur(2px);
  }

  .admin-topbar {
    padding: 0 18px;
  }

  .admin-content {
    padding: 22px 18px 32px;
  }
}

@media (max-width: 520px) {
  .admin-topbar {
    gap: 10px;
    padding: 0 12px;
  }

  .user-copy,
  .user-chevron {
    display: none;
  }

  .user-trigger {
    padding: 4px;
  }

  .admin-content {
    padding: 18px 12px 28px;
  }
}
</style>
