<script setup lang="ts">
import AppIcon from './AppIcon.vue'
import type { Step } from '../types/api'

defineProps<{ steps: Step[] }>()
</script>

<template>
  <ol class="stepper" aria-label="Этапы обработки заявки">
    <li
      v-for="(step, index) in steps"
      :key="step.key"
      class="stepper__item"
      :class="`stepper__item--${step.state}`"
      :aria-current="step.state === 'current' ? 'step' : undefined"
    >
      <span class="stepper__marker" aria-hidden="true">
        <AppIcon v-if="step.state === 'done'" name="check" :size="15" />
        <span v-else class="stepper__number">{{ index + 1 }}</span>
      </span>
      <span class="stepper__text">
        <span class="stepper__label">{{ step.label }}</span>
        <span v-if="step.note" class="stepper__note">{{ step.note }}</span>
      </span>
    </li>
  </ol>
</template>

<style scoped>
.stepper {
  display: flex;
  align-items: flex-start;
  width: 100%;
}

.stepper__item {
  position: relative;
  display: flex;
  flex: 1 1 0;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  min-width: 0;
  padding: 0 4px;
  text-align: center;
}

/* Линия от предыдущего этапа к текущему */
.stepper__item + .stepper__item::before {
  position: absolute;
  top: 13px;
  right: calc(50% + 20px);
  left: calc(-50% + 20px);
  height: 2px;
  content: '';
  background: var(--color-border-strong);
  border-radius: 2px;
}

.stepper__item--done::before,
.stepper__item--current::before {
  background: #8fcea3;
}

.stepper__marker {
  position: relative;
  z-index: 1;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  font-size: 0.8125rem;
  font-weight: 700;
}

.stepper__item--done .stepper__marker {
  color: #ffffff;
  background: var(--color-success);
}

.stepper__item--current .stepper__marker {
  color: #ffffff;
  background: var(--color-accent);
  box-shadow: 0 0 0 4px var(--color-accent-soft);
}

.stepper__item--upcoming .stepper__marker {
  color: var(--color-text-muted);
  background: var(--color-surface);
  border: 1.5px solid var(--color-border-strong);
}

.stepper__text {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.stepper__label {
  font-size: 0.8125rem;
  font-weight: 600;
  line-height: 1.3;
}

.stepper__item--done .stepper__label {
  color: var(--color-text-secondary);
  font-weight: 500;
}

.stepper__item--upcoming .stepper__label {
  color: var(--color-text-muted);
  font-weight: 500;
}

.stepper__note {
  font-size: var(--text-xs);
  font-weight: 600;
  line-height: 1.3;
  color: var(--color-accent-strong);
}

.stepper__item--done .stepper__note {
  color: var(--color-success);
}

.stepper__item--upcoming .stepper__note {
  color: var(--color-text-muted);
  font-weight: 500;
}

@media (max-width: 640px) {
  .stepper__item {
    padding: 0 2px;
  }

  .stepper__item + .stepper__item::before {
    right: calc(50% + 17px);
    left: calc(-50% + 17px);
  }

  .stepper__marker {
    width: 24px;
    height: 24px;
    font-size: 0.75rem;
  }

  .stepper__item + .stepper__item::before {
    top: 11px;
  }

  .stepper__label {
    font-size: 0.6875rem;
  }

  .stepper__note {
    font-size: 0.6875rem;
  }
}
</style>
