<script setup lang="ts">
import AppIcon from './AppIcon.vue'
import type { Action, ActionCode, Invoice, ProcessingCode } from '../types/api'

defineProps<{ action: Action; invoice: Invoice }>()

const emit = defineEmits<{ action: [code: ActionCode, target: ProcessingCode | null] }>()
</script>

<template>
  <div class="action-block" role="group" aria-label="Требуется ваше действие">
    <p class="action-block__kicker">
      <AppIcon name="alert" :size="15" />
      Нужно ваше участие
    </p>
    <h2 class="action-block__title">{{ action.title }}</h2>
    <p class="action-block__text">{{ action.description }}</p>

    <div v-if="action.primary" class="action-block__buttons">
      <a
        v-if="action.primary.action === 'download_invoice' && invoice.downloadUrl"
        class="btn btn--primary"
        :href="invoice.downloadUrl"
        :download="invoice.filename ?? undefined"
      >
        <AppIcon name="download" :size="18" />
        {{ action.primary.label }}
      </a>
      <button
        v-else
        type="button"
        class="btn btn--primary action-block__demo-button"
        @click="emit('action', action.primary.action, action.primary.targetScenario)"
      >
        <AppIcon name="check" :size="18" />
        {{ action.primary.label }}
      </button>
    </div>

    <p v-if="action.secondaryText" class="action-block__secondary">{{ action.secondaryText }}</p>
  </div>
</template>

<style scoped>
.action-block {
  padding: 18px;
  background: var(--color-warning-soft);
  border: 1px solid var(--color-warning-border);
  border-radius: 14px;
}

.action-block__kicker {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 6px;
  font-size: var(--text-xs);
  font-weight: 700;
  letter-spacing: 0.05em;
  color: var(--color-warning-strong);
  text-transform: uppercase;
}

.action-block__title {
  margin-bottom: 6px;
  font-size: var(--text-lg);
  font-weight: 700;
  line-height: 1.3;
}

.action-block__text {
  font-size: var(--text-sm);
  line-height: 1.55;
  color: var(--color-text-secondary);
}

.action-block__buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 14px;
}

.action-block__secondary {
  margin-top: 10px;
  font-size: var(--text-sm);
  color: var(--color-text-secondary);
}

.action-block__demo-button {
  background: var(--color-accent);
}

@media (max-width: 480px) {
  .action-block__buttons .btn {
    width: 100%;
  }
}
</style>
