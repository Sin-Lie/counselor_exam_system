<template>
  <div class="learning-page collection" v-loading="loading">
    <PageHeader title="我的收藏" description="查找收藏的试题，复习或重新作答。">
      <template #actions>
        <el-button @click="router.push('/exam-status')">返回工作台</el-button>
        <el-button type="primary" plain @click="router.push('/practice')">返回练习</el-button>
      </template>
    </PageHeader>
    <el-alert v-if="error" :title="error" type="error" :closable="false" show-icon />

    <el-card shadow="never" class="learning-card collection-filter">
      <el-form @submit.prevent="search" class="collection-tools">
        <el-input v-model="keyword" aria-label="学生姓名" placeholder="输入姓名搜索" clearable @clear="search" />
        <el-select v-model="sort" aria-label="排序" @change="search">
          <el-option label="最新收藏" value="time_desc" />
          <el-option label="最早收藏" value="time_asc" />
          <el-option label="学生姓名" value="name_asc" />
        </el-select>
        <el-button type="primary" :icon="Search" native-type="submit" :disabled="loading">搜索</el-button>
      </el-form>
      <el-button link type="danger" :disabled="loading || !total" @click="clear">清空收藏</el-button>
    </el-card>

    <el-card v-if="!items.length" shadow="never" class="learning-card">
      <el-empty description="没有符合条件的收藏题目" />
    </el-card>

    <div v-else class="collection-grid">
      <el-card shadow="never" class="learning-card collection-list">
        <template #header>
          <div class="learning-card-heading">
            <h2>收藏题目</h2>
            <el-tag round effect="plain">共 {{ total }} 题</el-tag>
          </div>
        </template>
        <div class="favorites">
          <button
            v-for="item in items" :key="item.favorite_id" type="button"
            :class="{ active: current?.favorite_id === item.favorite_id }"
            :aria-pressed="current?.favorite_id === item.favorite_id"
            :disabled="loading" @click="select(item)"
          >
            <span><strong>{{ item.student_name }}</strong><span class="learning-muted">{{ item.create_time?.slice(0, 10) }}</span></span>
            <span class="favorite-title">{{ item.question_title }}</span>
          </button>
        </div>
        <el-pagination
          v-if="total > size" :current-page="page" :page-size="size" :total="total"
          layout="prev, pager, next" :pager-count="5" @current-change="load"
        />
      </el-card>

      <PracticeCard
        v-if="current"
        :key="current.favorite_id"
        v-model="draft"
        :question="{ ...current, title: current.question_title }"
        :favorite-id="current.favorite_id"
        :result="result"
        :busy="loading"
        can-collect
        @favorite="remove"
      >
        <el-button v-if="!result" type="primary" :loading="loading" :disabled="!answer" @click="replay(false)">提交重练答案</el-button>
        <el-button v-if="!result" :disabled="loading" @click="replay(true)">查看答案</el-button>
        <el-button v-else type="primary" :disabled="loading" @click="select(current)">再练一次</el-button>
      </PracticeCard>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import PageHeader from '@/components/ui/PageHeader.vue'
import '@/styles/counselor-learning.css'
import PracticeCard from '@/components/PracticeCard.vue'
import { clearCollection, getCollectionList, removeCollection, replayCollection } from '@/api/practice'

const router = useRouter()
const items = ref([])
const current = ref(null)
const result = ref(null)
const draft = ref('')
const keyword = ref('')
const sort = ref('time_desc')
const page = ref(1)
const size = 10
const total = ref(0)
const loading = ref(false)
const error = ref('')
const answer = computed(() => Array.isArray(draft.value) ? draft.value.join(',') : String(draft.value || '').trim())

function select(item) {
  current.value = item
  result.value = null
  draft.value = ''
}
async function run(action) {
  if (loading.value) return
  loading.value = true
  error.value = ''
  try {
    await action()
  } catch (err) {
    error.value = err.response?.data?.msg || err.message || '操作失败，请重试'
  } finally {
    loading.value = false
  }
}
async function fetchPage(nextPage) {
  const data = await getCollectionList({ page: nextPage, size, sort_type: sort.value, keyword: keyword.value.trim() })
  page.value = data.page
  total.value = data.total
  items.value = data.list
  select(items.value[0] || null)
}
function load(nextPage) { return run(() => fetchPage(nextPage)) }
function search() { return load(1) }
onMounted(search)

function replay(reveal) {
  return run(async () => {
    const userAnswer = reveal ? '' : answer.value
    const data = await replayCollection({ favorite_id: current.value.favorite_id, user_answer: userAnswer })
    result.value = { ...data, user_answer: userAnswer }
  })
}
function remove() {
  return run(async () => {
    await removeCollection(current.value.favorite_id)
    await fetchPage(page.value)
  })
}
async function clear() {
  try {
    await ElMessageBox.confirm('确定清空全部收藏？此操作会移除所有收藏题目。', '清空收藏', {
      type: 'warning', confirmButtonText: '清空', cancelButtonText: '取消',
    })
  } catch {
    return
  }
  await run(async () => {
    await clearCollection()
    await fetchPage(1)
  })
}
</script>
