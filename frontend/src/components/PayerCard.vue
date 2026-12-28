<script setup lang="ts">
import AppIcon from './AppIcon.vue'
import type { Payer } from '../types/api'

defineProps<{ payer: Payer }>()
</script>

<template>
  <section class="payer" aria-labelledby="payer-title">
    <h2 id="payer-title" class="payer__title">Покупатель и плательщик</h2>

    <dl class="payer__list">
      <div class="payer__row">
        <dt>Организация</dt>
        <dd>{{ payer.name }}</dd>
      </div>
      <div class="payer__row">
        <dt>ИНН</dt>
        <dd class="numeric">{{ payer.inn }}</dd>
      </div>
      <div class="payer__row">
        <dt>КПП</dt>
        <dd class="numeric">{{ payer.kpp }}</dd>
      </div>
      <div class="payer__row">
        <dt>Адрес</dt>
        <dd>{{ payer.address }}</dd>
      </div>
      <div class="payer__row">
        <dt>Email</dt>
        <dd>{{ payer.email }}</dd>
      </div>
    </dl>

    <p class="payer__note">
      <span class="payer__note-icon" aria-hidden="true"><AppIcon name="info" :size="16" /></span>
      <span>{{ payer.note }}</span>
    </p>
  </section>
</template>

<style scoped>
.payer {
  padding: 22px;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-card);
}

.payer__title {
  margin-bottom: 12px;
  font-size: 1.0625rem;
  font-weight: 700;
}

.payer__list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.payer__row {
  display: grid;
  grid-template-columns: 112px minmax(0, 1fr);
  gap: 12px;
  align-items: baseline;
}

.payer__row dt {
  font-size: var(--text-sm);
  color: var(--color-text-muted);
}

.payer__row dd {
  font-size: 0.9375rem;
  font-weight: 500;
  line-height: 1.4;
  overflow-wrap: anywhere;
}

.payer__note {
  display: flex;
  gap: 8px;
  align-items: flex-start;
  padding-top: 14px;
  margin-top: 14px;
  font-size: var(--text-sm);
  line-height: 1.45;
  color: var(--color-text-secondary);
  border-top: 1px solid var(--color-border);
}

.payer__note-icon {
  display: inline-flex;
  flex: none;
  margin-top: 2px;
  color: var(--color-text-muted);
}
</style>
