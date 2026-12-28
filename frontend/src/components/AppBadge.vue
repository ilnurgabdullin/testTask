<script setup lang="ts">
import AppIcon from './AppIcon.vue'
import type { IconName } from './icons'

withDefaults(
  defineProps<{
    tone?: 'success' | 'warning' | 'neutral' | 'info' | 'danger'
    icon?: IconName
    size?: 'md' | 'sm'
  }>(),
  { tone: 'neutral', size: 'md' },
)
</script>

<template>
  <span class="badge" :class="[`badge--${tone}`, `badge--${size}`]">
    <AppIcon v-if="icon" :name="icon" :size="size === 'sm' ? 13 : 15" />
    <slot />
  </span>
</template>

<style scoped>
.badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border: 1px solid transparent;
  border-radius: var(--radius-pill);
  font-weight: 600;
  white-space: nowrap;
}

.badge--md {
  padding: 4px 11px 4px 9px;
  font-size: var(--text-xs);
  line-height: 1.4;
}

.badge--sm {
  padding: 2px 8px;
  font-size: 0.6875rem;
  line-height: 1.4;
}

.badge--success {
  color: var(--color-success);
  background: var(--color-success-soft);
  border-color: var(--color-success-border);
}

.badge--warning {
  color: var(--color-warning-strong);
  background: var(--color-warning-soft);
  border-color: var(--color-warning-border);
}

.badge--neutral {
  color: var(--color-text-secondary);
  background: var(--color-neutral-soft);
  border-color: var(--color-neutral-border);
}

.badge--info {
  color: var(--color-accent-strong);
  background: var(--color-accent-soft);
  border-color: var(--color-accent-border);
}

.badge--danger {
  color: var(--color-danger);
  background: var(--color-danger-soft);
  border-color: var(--color-danger-border);
}
</style>
