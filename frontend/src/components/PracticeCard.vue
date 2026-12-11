<template>
  <el-card shadow="never" class="question learning-card">
    <template #header>
      <div class="question-heading">
        <div class="question-meta">
          <span class="question-number">第 {{ number }} 题</span>
          <el-tag size="small" round effect="plain">{{ typeLabel }}</el-tag>
        </div>
        <el-button
          v-if="canCollect"
          :type="question.favorite_id ? 'primary' : 'default'"
          :icon="question.favorite_id ? StarFilled : Star"
          plain
          :disabled="busy"
          @click="$emit('favorite')"
        >{{ question.favorite_id ? '取消收藏' : '收藏题目' }}</el-button>
      </div>
    </template>
    <h3>{{ question.title }}</h3>
    <el-input
      v-if="question.question_type === 'essay'"
      :model-value="modelValue || ''"
      @update:model-value="$emit('update:modelValue', $event)"
      type="textarea"
      :rows="4"
      maxlength="2000"
      placeholder="请输入简答内容"
      :disabled="busy || locked || !!result"
    />
    <component
      v-else
      :is="question.question_type === 'multi' ? ElCheckboxGroup : ElRadioGroup"
      :model-value="selection"
      :disabled="busy || locked || !!result"
      @update:model-value="$emit('update:modelValue', $event)"
      :class="{ 'has-photos': options.some(([, value]) => isImage(value)) }"
      class="options"
    >
      <component
        :is="question.question_type === 'multi' ? ElCheckbox : ElRadio"
        v-for="[key, value] in options"
        :key="key"
        :value="key"
        :class="{
          correct: answerKeys.includes(key),
          wrong: result?.is_correct === false && submittedKeys.includes(key) && !answerKeys.includes(key),
        }"
      >
        <span>{{ key }}.</span>
        <template v-if="isImage(value)">
          <img v-if="images[key]" :src="images[key]" :alt="'选项 ' + key + ' 图片'" />
          <span v-else>{{ missing.includes(key) ? '图片不可用' : '图片加载中' }}</span>
        </template>
        <span v-else>{{ value }}</span>
      </component>
    </component>
    <section v-if="result" class="feedback" :class="feedbackStyle" aria-live="polite">
      <strong>{{ !result.user_answer ? '未作答' : result.is_correct === null ? '简答题 · 请对照参考答案' : result.is_correct ? '回答正确' : '回答错误' }}</strong>
      <div v-if="result.correct_answer">正确答案 {{ answerKeys.join('、') }}</div>
      <dl v-if="Object.keys(result.reference_answer || {}).length" class="reference">
        <template v-for="(value, label) in result.reference_answer" :key="label">
          <dt>{{ label }}</dt><dd>{{ value || '未填写' }}</dd>
        </template>
      </dl>
      <p v-if="result.analysis">{{ result.analysis }}</p>
    </section>
    <div class="question-actions"><slot /></div>
  </el-card>
</template>

<script setup>
import { computed, ref, watchEffect } from 'vue'
import { ElCheckbox, ElCheckboxGroup, ElRadio, ElRadioGroup } from 'element-plus'
import { Star, StarFilled } from '@element-plus/icons-vue'
import { getPracticeOptionImage } from '@/api/practice'

const props = defineProps({
  question: { type: Object, required: true },
  number: { type: Number, default: 1 },
  modelValue: { type: [String, Array], default: '' },
  result: { type: Object, default: null },
  busy: Boolean,
  locked: Boolean,
  canCollect: Boolean,
  sessionId: String,
  favoriteId: Number,
})
defineEmits(['update:modelValue', 'favorite'])

const images = ref({})
const missing = ref([])
const typeLabel = computed(() => ({
  single: '单选题', multi: '多选题', judge: '判断题', essay: '简答题',
})[props.question.question_type] || props.question.question_type)
const options = computed(() => Object.entries(props.question.options || {}).filter(([, value]) => value))
function keys(answer) {
  return (Array.isArray(answer) ? answer.join(',') : String(answer || '')).toUpperCase().match(/[A-D]/g) || []
}
const answerKeys = computed(() => keys(props.result?.correct_answer))
const submittedKeys = computed(() => keys(props.result?.user_answer))
const feedbackStyle = computed(() => {
  if (!props.result?.user_answer) return ''
  if (props.result.is_correct === true) return 'is-correct'
  return props.result.is_correct === false ? 'is-incorrect' : ''
})
const selection = computed(() => {
  const answer = props.result?.user_answer ?? props.modelValue
  return props.question.question_type === 'multi' ? keys(answer) : answer
})
const isImage = (value) => typeof value === 'string' && /\/students_photo\/.+\.(?:png|jpe?g|gif|webp|bmp)$/i.test(value)

watchEffect((cleanup) => {
  const { sessionId, favoriteId, question } = props
  let active = true
  const urls = []
  images.value = {}
  missing.value = []
  cleanup(() => {
    active = false
    urls.forEach((url) => URL.revokeObjectURL(url))
  })
  for (const [option, value] of options.value) {
    if (!isImage(value)) continue
    getPracticeOptionImage({ sessionId, favoriteId, questionId: question.question_id, option })
      .then((blob) => {
        if (!active) return
        if (!blob.type.startsWith('image/')) {
          missing.value.push(option)
          return
        }
        const url = URL.createObjectURL(blob)
        urls.push(url)
        images.value[option] = url
      })
      .catch(() => { if (active) missing.value.push(option) })
  }
})
</script>

<style scoped>
.question-heading, .question-meta, .question-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.question-heading { justify-content: space-between; }
.question-number { font-weight: 600; color: var(--learning-blue); }
h3 { margin: 0 0 16px; font-size: 18px; line-height: 1.55; overflow-wrap: anywhere; }
.options { display: grid; gap: 8px; }
.options :deep(.el-radio), .options :deep(.el-checkbox) {
  margin: 0;
  height: auto;
  min-height: 44px;
  padding: 9px 12px;
  border: 1px solid var(--learning-line);
  border-radius: 8px;
}
.options :deep(.el-radio__label), .options :deep(.el-checkbox__label) {
  display: flex;
  gap: 8px;
  align-items: center;
  color: var(--learning-ink);
  white-space: normal;
  overflow-wrap: anywhere;
}
.options :deep(.is-checked:not(.is-disabled)) {
  background: var(--learning-blue-soft);
  border-color: #7db5e8;
}
.options .correct {
  background: var(--learning-good-soft);
  border-color: #95cfae;
}
.options .correct :deep(.el-radio__label), .options .correct :deep(.el-checkbox__label) { color: var(--learning-good); }
.options .wrong { background: var(--learning-error-soft); border-color: #ecc0c8; }
.options .wrong :deep(.el-radio__label), .options .wrong :deep(.el-checkbox__label) { color: var(--learning-error); }
.options.has-photos { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.options img { max-width: min(100%, 120px); max-height: 120px; object-fit: contain; border-radius: 6px; }
.options.has-photos :deep(.el-radio__label), .options.has-photos :deep(.el-checkbox__label) { min-width: 0; }
.feedback {
  margin-top: 14px;
  padding: 12px 14px;
  border: 1px solid #b8d5ed;
  border-radius: 8px;
  background: var(--learning-blue-soft);
  line-height: 1.65;
}
.feedback.is-correct { color: var(--learning-good); background: var(--learning-good-soft); border-color: #abd9bd; }
.feedback.is-incorrect { color: var(--learning-error); background: var(--learning-error-soft); border-color: #f1bec6; }
.feedback p { margin: 4px 0; white-space: pre-wrap; }
.reference { display: grid; grid-template-columns: max-content 1fr; gap: 4px 12px; margin: 8px 0 0; }
.reference dd { margin: 0; overflow-wrap: anywhere; }
.question-actions { margin-top: 14px; }
.question-actions > .el-button { margin-left: 0; }
@media (max-width: 600px) {
  h3 { font-size: 16px; }
  .options :deep(.el-radio), .options :deep(.el-checkbox) { padding: 7px; }
  .options.has-photos :deep(.el-radio__label), .options.has-photos :deep(.el-checkbox__label) { gap: 3px; padding-left: 4px; }
}
</style>
