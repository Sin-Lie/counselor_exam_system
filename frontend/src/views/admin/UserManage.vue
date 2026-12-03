<template>
  <div class="app-page manage-page">
    <PageHeader
      eyebrow="PERSONNEL REGISTER"
      title="用户管理"
      description="维护辅导员与管理员账号，统一处理角色、账号状态及密码安全。"
    >
    </PageHeader>

    <section class="filter-panel surface-panel">
      <div class="filter-title">
        <span class="filter-title__mark">筛</span>
        <div><h2>人员检索</h2><p>按角色或关键词定位账号档案</p></div>
      </div>
      <el-form :inline="true" :model="filterForm" class="filter-form" @submit.prevent>
        <el-form-item label="角色">
          <el-select
            v-model="filterForm.role"
            placeholder="全部角色"
            clearable
            style="width: 150px"
            @change="handleSearch"
          >
            <el-option label="全部" value="" />
            <el-option label="辅导员" :value="1" />
            <el-option label="管理员" :value="2" />
            <el-option label="超级管理员" :value="3" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input
            v-model="filterForm.keyword"
            placeholder="搜索姓名或工号"
            clearable
            style="width: 220px"
            @keyup.enter="handleSearch"
            @clear="handleSearch"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" plain @click="handleSearch">查询</el-button>
        </el-form-item>
      </el-form>
    </section>

    <section class="table-panel surface-panel surface-panel--flush">
      <div class="table-heading">
        <div><h2>账号名册</h2><p>共 {{ pagination.total }} 条用户记录</p></div>
        <span class="table-heading__note">账号状态实时生效</span>
      </div>
      <el-table v-loading="loading" :data="users" element-loading-text="正在读取用户名册" style="width: 100%">
        <el-table-column prop="name" label="姓名" min-width="120">
          <template #default="{ row }">
            <div class="person-cell">
              <span class="person-avatar">{{ (row.name || '用').slice(0, 1) }}</span>
              <strong>{{ row.name || '—' }}</strong>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="jobNumber" label="工号" min-width="130">
          <template #default="{ row }"><span class="mono-data secondary-data">{{ row.jobNumber || '—' }}</span></template>
        </el-table-column>
        <el-table-column prop="phone" label="手机号" min-width="140">
          <template #default="{ row }"><span class="mono-data">{{ row.phone || '—' }}</span></template>
        </el-table-column>
        <el-table-column prop="role" label="角色" width="130">
          <template #default="{ row }">
            <span class="role-badge" :class="`role-${row.role}`">{{ getRoleText(row.role) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="账号状态" width="110">
          <template #default="{ row }">
            <StatusBadge :status="row.enabled ? 'normal' : 'closed'" :label="row.enabled ? '已启用' : '已禁用'" />
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="创建时间" width="180">
          <template #default="{ row }"><span class="secondary-data">{{ row.createdAt || '—' }}</span></template>
        </el-table-column>
        <el-table-column label="操作" width="190" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="handleToggleStatus(row)">{{ row.enabled ? '禁用' : '启用' }}</el-button>
            <el-button size="small" type="primary" plain @click="handleResetPassword(row)">重置密码</el-button>
          </template>
        </el-table-column>
        <template #empty><el-empty description="未找到符合条件的用户" :image-size="84" /></template>
      </el-table>
      <div v-if="pagination.total > 0" class="pagination-bar">
        <span>用户名册分页</span>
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
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import PageHeader from '@/components/ui/PageHeader.vue'
import StatusBadge from '@/components/ui/StatusBadge.vue'
import { getUserList, setUserStatus, resetUserPassword } from '@/api/system'

const loading = ref(false)
const users = ref([])
const filterForm = reactive({ role: '', keyword: '' })
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })

onMounted(() => { loadUsers() })

async function loadUsers() {
  loading.value = true
  try {
    const params = { page: pagination.page, size: pagination.pageSize, ...filterForm }
    const res = await getUserList(params)
    users.value = res.data || res.list || []
    pagination.total = res.total || 0
  } catch (error) {
    console.error('加载用户列表失败', error)
  } finally {
    loading.value = false
  }
}

function handleSearch() { pagination.page = 1; loadUsers() }

async function handleToggleStatus(row) {
  try {
    await setUserStatus({ user_id: row.id, status: row.enabled ? 0 : 1 })
    ElMessage.success(row.enabled ? '已禁用' : '已启用')
    loadUsers()
  } catch (error) { console.error('操作失败', error) }
}

async function handleResetPassword(row) {
  try {
    const { value } = await ElMessageBox.prompt(
      `请为 ${row.name || '该用户'} 设置新密码，至少 6 位。`,
      '重置密码',
      {
        confirmButtonText: '确认重置',
        cancelButtonText: '取消',
        inputType: 'password',
        inputPattern: /^.{6,}$/,
        inputErrorMessage: '密码至少需要 6 位',
      },
    )
    await resetUserPassword({ user_id: row.id, new_password: value })
    ElMessage.success('密码已重置')
  } catch (error) {
    if (error !== 'cancel') console.error('重置密码失败', error)
  }
}

function handleSizeChange() { pagination.page = 1; loadUsers() }
function handlePageChange() { loadUsers() }
function getRoleText(role) { return { 1: '辅导员', 2: '管理员', 3: '超级管理员' }[role] || role }
</script>

<style scoped>
.filter-panel { display: flex; align-items: center; justify-content: space-between; gap: 20px; padding: 18px 20px; }
.filter-title { display: flex; align-items: center; gap: 11px; flex: 0 0 auto; }
.filter-title__mark { display: grid; width: 34px; height: 34px; place-items: center; color: var(--accent); background: var(--accent-soft); border: 1px solid #ecd2c9; border-radius: var(--radius-sm); font-family: var(--font-display); font-size: 12px; }
.filter-title h2, .table-heading h2 { margin: 0; font-family: var(--font-display); font-size: 16px; }
.filter-title p, .table-heading p { margin: 2px 0 0; color: var(--ink-600); font-size: 11px; }
.filter-form { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 10px 12px; }
.filter-form :deep(.el-form-item) { margin: 0; }
.filter-form :deep(.el-form-item__label) { color: var(--ink-700); font-size: 12px; }
.table-panel { margin-top: 18px; }
.table-heading { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 18px 20px; border-bottom: 1px solid var(--line); }
.table-heading__note { color: var(--ink-500); font-size: 10px; }
.person-cell { display: flex; align-items: center; gap: 9px; }
.person-cell strong { color: var(--ink-900); font-weight: 600; }
.person-avatar { display: grid; width: 30px; height: 30px; flex: 0 0 auto; place-items: center; color: var(--ink-700); background: var(--info-soft); border: 1px solid #dce5e8; border-radius: 50%; font-family: var(--font-display); font-size: 12px; }
.secondary-data { color: var(--ink-600); font-size: 12px; }
.role-badge { display: inline-flex; padding: 3px 9px; color: var(--ink-700); background: var(--info-soft); border: 1px solid #dce5e8; border-radius: 4px; font-size: 11px; font-weight: 600; }
.role-badge.role-2 { color: var(--amber); background: var(--amber-soft); border-color: #ebdfc9; }
.role-badge.role-3 { color: var(--accent); background: var(--accent-soft); border-color: #ecd2c9; }
.pagination-bar { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 16px 20px; overflow-x: auto; border-top: 1px solid var(--line); }
.pagination-bar > span { color: var(--ink-500); font-size: 10px; letter-spacing: .08em; white-space: nowrap; }
@media (max-width: 900px) { .filter-panel { align-items: flex-start; flex-direction: column; } .filter-form { justify-content: flex-start; } }
@media (max-width: 560px) { .filter-form, .filter-form :deep(.el-form-item), .filter-form :deep(.el-form-item__content) { width: 100%; } .filter-form :deep(.el-input), .filter-form :deep(.el-select) { width: 100% !important; } .filter-form :deep(.el-button) { width: 100%; } .table-heading__note, .pagination-bar > span { display: none; } .pagination-bar { justify-content: flex-start; padding: 14px 12px; } }
</style>
