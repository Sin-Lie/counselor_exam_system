<template>
  <span class="status-badge" :class="`status-badge--${tone}`">
    <span class="status-badge__dot" aria-hidden="true"></span>
    {{ label || statusText }}
  </span>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  status: { type: String, default: '' },
  label: { type: String, default: '' },
})

const statuses = {
  normal: ['进行中', 'success'],
  submitted: ['已提交', 'info'],
  ended: ['已结束', 'neutral'],
  closed: ['已关闭', 'warning'],
  not_started: ['未开始', 'pending'],
  published: ['已发布', 'success'],
  draft: ['草稿', 'neutral'],
  pending: ['待处理', 'pending'],
  success: ['已完成', 'success'],
  failed: ['失败', 'danger'],
}

const statusText = computed(() => statuses[props.status]?.[0] || props.status || '未知')
const tone = computed(() => statuses[props.status]?.[1] || 'neutral')
</script>

<style scoped>
.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  min-height: 26px;
  padding: 3px 10px;
  border: 1px solid transparent;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
  line-height: 1.4;
  white-space: nowrap;
}

.status-badge__dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: currentColor;
}

.status-badge--success {
  color: var(--jade);
  background: var(--jade-soft);
  border-color: #d4e6df;
}

.status-badge--pending,
.status-badge--warning {
  color: var(--amber);
  background: var(--amber-soft);
  border-color: #eee0c8;
}

.status-badge--danger {
  color: var(--danger);
  background: var(--danger-soft);
  border-color: #efd5d1;
}

.status-badge--info {
  color: var(--ink-700);
  background: var(--info-soft);
  border-color: #dce5e8;
}

.status-badge--neutral {
  color: var(--ink-600);
  background: var(--surface-muted);
  border-color: var(--line);
}
</style>
