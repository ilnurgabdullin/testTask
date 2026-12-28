<script setup lang="ts">
import AppIcon from './AppIcon.vue'

defineProps<{ orderNumber: string | null }>()
</script>

<template>
  <header class="header">
    <div class="header__inner">
      <a class="header__brand" href="/" aria-label="Кабинет покупателя — к заявке">
        <span class="header__logo" aria-hidden="true">
          <AppIcon name="package" :size="20" />
        </span>
        <span class="header__name">Кабинет покупателя</span>
      </a>

      <div class="header__meta">
        <span v-if="orderNumber" class="header__order">Заявка № {{ orderNumber }}</span>
        <span class="header__demo">Учебный прототип</span>
        <slot />
      </div>
    </div>
  </header>
</template>

<style scoped>
.header {
  background: var(--color-surface);
  border-bottom: 1px solid var(--color-border);
}

.header__inner {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 16px;
  align-items: center;
  justify-content: space-between;
  max-width: var(--container-width);
  padding: 14px 20px;
  margin: 0 auto;
}

.header__brand {
  display: inline-flex;
  gap: 10px;
  align-items: center;
  color: var(--color-text);
  text-decoration: none;
}

.header__logo {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  color: #ffffff;
  background: var(--color-accent);
  border-radius: 10px;
}

.header__name {
  font-size: 1.0625rem;
  font-weight: 700;
  letter-spacing: -0.01em;
}

.header__meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}

.header__order {
  font-size: var(--text-sm);
  font-weight: 600;
  color: var(--color-text-secondary);
}

.header__demo {
  padding: 4px 10px;
  font-size: var(--text-xs);
  font-weight: 600;
  color: var(--color-warning-strong);
  background: var(--color-warning-soft);
  border: 1px solid var(--color-warning-border);
  border-radius: var(--radius-pill);
}

@media (max-width: 640px) {
  .header__inner {
    padding: 12px 14px;
  }

  /* Номер заявки и так крупно показан в карточке статуса */
  .header__order {
    display: none;
  }
}
</style>
