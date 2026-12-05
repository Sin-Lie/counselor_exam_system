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
  ongoing: ['进行中', 'success'],
  submitted: ['已提交', 'info'],
  ended: ['已结束', 'neutral'],
  closed: ['已关闭', 'warning'],
  not_started: ['未开始', 'pending'],
  published: ['已发布', 'success'],
  draft: ['草稿', 'neutral'],
  pending: ['待批改', 'pending'],
  corrected: ['已批改', 'success'],
  uncorrected: ['待批改', 'pending'],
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
  color: var(--success);
  background: var(--success-soft);
  border-color: #c9e5db;
}

.status-badge--pending,
.status-badge--warning {
  color: var(--warning);
  background: var(--warning-soft);
  border-color: #f0dcb8;
}

.status-badge--danger {
  color: var(--danger);
  background: var(--danger-soft);
  border-color: #f0d2d2;
}

.status-badge--info {
  color: var(--brand-800);
  background: var(--brand-50);
  border-color: var(--brand-200);
}

.status-badge--neutral {
  color: var(--text-secondary);
  background: var(--surface-muted);
  border-color: var(--border);
}
</style>
