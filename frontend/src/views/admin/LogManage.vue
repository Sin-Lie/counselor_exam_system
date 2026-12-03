<template>
  <div class="app-page manage-page">
    <PageHeader
      eyebrow="ACTIVITY RECORDS"
      title="日志管理"
      description="集中查阅登录、考试异常、切屏与批改记录，为业务追溯保留完整线索。"
    />

    <section class="log-panel surface-panel surface-panel--flush">
      <div class="log-heading">
        <div><h2>业务留痕</h2><p>选择记录类型查看对应日志</p></div>
        <span class="log-heading__count">当前共 {{ pagination.total }} 条记录</span>
      </div>
      <el-tabs v-model="activeTab" class="log-tabs" @tab-change="handleTabChange">
        <el-tab-pane label="登录日志" name="login">
          <el-table v-loading="loading" :data="loginLogs" element-loading-text="正在读取登录日志" style="width: 100%">
            <el-table-column prop="username" label="用户名" min-width="140"><template #default="{ row }"><strong class="primary-cell">{{ row.username || '—' }}</strong></template></el-table-column>
            <el-table-column prop="role" label="角色" width="120" />
            <el-table-column prop="ip" label="IP 地址" min-width="140"><template #default="{ row }"><span class="mono-data secondary-data">{{ row.ip || '—' }}</span></template></el-table-column>
            <el-table-column prop="userAgent" label="浏览器" min-width="240" show-overflow-tooltip />
            <el-table-column prop="loginTime" label="登录时间" width="180"><template #default="{ row }"><span class="secondary-data">{{ row.loginTime || '—' }}</span></template></el-table-column>
            <template #empty><el-empty description="暂无登录日志" :image-size="84" /></template>
          </el-table>
        </el-tab-pane>

        <el-tab-pane label="异常日志" name="exception">
          <el-table v-loading="loading" :data="exceptionLogs" element-loading-text="正在读取异常日志" style="width: 100%">
            <el-table-column prop="examTitle" label="考试名称" min-width="180" show-overflow-tooltip />
            <el-table-column prop="studentName" label="学生姓名" width="120"><template #default="{ row }"><strong class="primary-cell">{{ row.studentName || '—' }}</strong></template></el-table-column>
            <el-table-column prop="exceptionType" label="异常类型" width="130"><template #default="{ row }"><StatusBadge status="failed" :label="row.exceptionType || '异常'" /></template></el-table-column>
            <el-table-column prop="detail" label="异常详情" min-width="240" show-overflow-tooltip />
            <el-table-column prop="createTime" label="发生时间" width="180"><template #default="{ row }"><span class="secondary-data">{{ row.createTime || '—' }}</span></template></el-table-column>
            <template #empty><el-empty description="暂无异常日志" :image-size="84" /></template>
          </el-table>
        </el-tab-pane>

        <el-tab-pane label="切屏记录" name="focus">
          <el-table v-loading="loading" :data="focusLogs" element-loading-text="正在读取切屏记录" style="width: 100%">
            <el-table-column prop="examTitle" label="考试名称" min-width="180" show-overflow-tooltip />
            <el-table-column prop="studentName" label="学生姓名" width="120"><template #default="{ row }"><strong class="primary-cell">{{ row.studentName || '—' }}</strong></template></el-table-column>
            <el-table-column prop="leaveCount" label="切屏次数" width="110" align="right"><template #default="{ row }"><span class="count-data mono-data">{{ row.leaveCount ?? 0 }}</span></template></el-table-column>
            <el-table-column prop="firstLeaveTime" label="首次切屏时间" width="180"><template #default="{ row }"><span class="secondary-data">{{ row.firstLeaveTime || '—' }}</span></template></el-table-column>
            <el-table-column prop="lastLeaveTime" label="最后切屏时间" width="180"><template #default="{ row }"><span class="secondary-data">{{ row.lastLeaveTime || '—' }}</span></template></el-table-column>
            <template #empty><el-empty description="暂无切屏记录" :image-size="84" /></template>
          </el-table>
        </el-tab-pane>

        <el-tab-pane label="批改日志" name="correct">
          <el-table v-loading="loading" :data="correctLogs" element-loading-text="正在读取批改日志" style="width: 100%">
            <el-table-column prop="adminName" label="管理员" width="120" />
            <el-table-column prop="studentName" label="学生姓名" width="120"><template #default="{ row }"><strong class="primary-cell">{{ row.studentName || '—' }}</strong></template></el-table-column>
            <el-table-column prop="score" label="评分" width="90" align="right"><template #default="{ row }"><span class="score-data mono-data">{{ row.score ?? '—' }}</span></template></el-table-column>
            <el-table-column prop="comment" label="评语" min-width="240" show-overflow-tooltip><template #default="{ row }">{{ row.comment || '未填写评语' }}</template></el-table-column>
            <el-table-column prop="createTime" label="批改时间" width="180"><template #default="{ row }"><span class="secondary-data">{{ row.createTime || '—' }}</span></template></el-table-column>
            <template #empty><el-empty description="暂无批改日志" :image-size="84" /></template>
          </el-table>
        </el-tab-pane>
      </el-tabs>
      <div v-if="pagination.total > 0" class="pagination-bar">
        <span>日志记录分页</span>
        <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.pageSize" :total="pagination.total" :page-sizes="[10, 20, 50]" layout="total, sizes, prev, pager, next, jumper" @size-change="handleSizeChange" @current-change="handlePageChange" />
      </div>
    </section>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import PageHeader from '@/components/ui/PageHeader.vue'
import StatusBadge from '@/components/ui/StatusBadge.vue'
import { getLoginLogs, getExamExceptionLogs, getFocusLeaveLogs, getCorrectLogs } from '@/api/system'

const loading = ref(false)
const activeTab = ref('login')
const loginLogs = ref([])
const exceptionLogs = ref([])
const focusLogs = ref([])
const correctLogs = ref([])
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })

onMounted(() => { loadLogs() })
async function loadLogs() {
  loading.value = true
  try {
    const params = { page: pagination.page, size: pagination.pageSize }
    let res
    switch (activeTab.value) {
      case 'login':
        res = await getLoginLogs(params)
        loginLogs.value = res.data || res.list || []
        break
      case 'exception':
        res = await getExamExceptionLogs(params)
        exceptionLogs.value = res.data || res.list || []
        break
      case 'focus':
        res = await getFocusLeaveLogs(params)
        focusLogs.value = res.data || res.list || []
        break
      case 'correct':
        res = await getCorrectLogs(params)
        correctLogs.value = res.data || res.list || []
        break
    }
    pagination.total = res.total || 0
  } catch (error) { console.error('加载日志失败', error) }
  finally { loading.value = false }
}
function handleTabChange() { pagination.page = 1; loadLogs() }
function handleSizeChange() { pagination.page = 1; loadLogs() }
function handlePageChange() { loadLogs() }
</script>

<style scoped>
.log-heading { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 18px 20px; border-bottom: 1px solid var(--line); }
.log-heading h2 { margin: 0; font-family: var(--font-display); font-size: 16px; }
.log-heading p { margin: 2px 0 0; color: var(--ink-600); font-size: 11px; }
.log-heading__count { color: var(--ink-500); font-size: 11px; }
.log-tabs :deep(.el-tabs__header) { margin: 0; padding: 0 20px; background: var(--surface-muted); border-bottom: 1px solid var(--line); }
.log-tabs :deep(.el-tabs__nav-wrap::after) { display: none; }
.log-tabs :deep(.el-tabs__item) { height: 48px; color: var(--ink-600); font-size: 12px; }
.log-tabs :deep(.el-tabs__item.is-active) { color: var(--accent); font-weight: 700; }
.log-tabs :deep(.el-tabs__active-bar) { background: var(--accent); }
.log-tabs :deep(.el-tabs__content) { overflow: visible; }
.primary-cell { color: var(--ink-900); font-weight: 600; }
.secondary-data { color: var(--ink-600); font-size: 12px; }
.count-data, .score-data { color: var(--accent); font-size: 16px; font-weight: 700; }
.pagination-bar { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 16px 20px; overflow-x: auto; border-top: 1px solid var(--line); }
.pagination-bar > span { color: var(--ink-500); font-size: 10px; letter-spacing: .08em; white-space: nowrap; }
@media (max-width: 560px) { .log-heading__count, .pagination-bar > span { display: none; } .log-tabs :deep(.el-tabs__header) { padding: 0 10px; overflow-x: auto; } .log-tabs :deep(.el-tabs__item) { padding: 0 12px; } .pagination-bar { justify-content: flex-start; padding: 14px 12px; } }
</style>
