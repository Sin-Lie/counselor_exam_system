<template>
  <div class="app-brand" :class="{ 'app-brand--inverse': inverse, 'app-brand--compact': compact }">
    <span class="brand-mark" aria-hidden="true">
      <svg viewBox="0 0 40 40" fill="none">
        <path d="M8 10.5c5.2-.7 9.3.4 12 3.3v17c-2.7-2.9-6.8-4-12-3.3v-17Z" />
        <path d="M32 10.5c-5.2-.7-9.3.4-12 3.3v17c2.7-2.9 6.8-4 12-3.3v-17Z" />
        <path d="M20 6v4M15.5 7.5 17 10M24.5 7.5 23 10" />
      </svg>
    </span>
    <span v-if="!compact" class="brand-copy">
      <strong>生情熟知</strong>
      <small>辅导员考试系统</small>
    </span>
  </div>
</template>

<script setup>
defineProps({
  inverse: { type: Boolean, default: false },
  compact: { type: Boolean, default: false },
})
</script>

<style scoped>
.app-brand {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  color: var(--ink-950);
}

.brand-mark {
  display: grid;
  width: 42px;
  height: 42px;
  flex: 0 0 auto;
  place-items: center;
  color: var(--surface);
  background: var(--accent);
  border-radius: 11px 11px 11px 3px;
  box-shadow: 0 6px 16px rgba(184, 81, 62, 0.18);
}

.brand-mark svg {
  width: 31px;
  height: 31px;
  stroke: currentColor;
  stroke-width: 1.5;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.brand-copy {
  display: flex;
  flex-direction: column;
  line-height: 1.25;
}

.brand-copy strong {
  font-family: var(--font-display);
  font-size: 20px;
  letter-spacing: 0.12em;
}

.brand-copy small {
  margin-top: 5px;
  color: var(--ink-600);
  font-size: 10px;
  letter-spacing: 0.18em;
}

.app-brand--inverse {
  color: #fffdf8;
}

.app-brand--inverse .brand-mark {
  color: #fff8ef;
  background: var(--accent);
}

.app-brand--inverse .brand-copy small {
  color: rgba(255, 253, 248, 0.56);
}

.app-brand--compact .brand-mark {
  width: 38px;
  height: 38px;
}
</style>
