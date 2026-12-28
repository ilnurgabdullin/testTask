<script setup lang="ts">
import AppIcon from './AppIcon.vue'

defineProps<{ message: string }>()

const emit = defineEmits<{ retry: [] }>()
</script>

<template>
  <section class="error" role="alert">
    <span class="error__icon" aria-hidden="true">
      <AppIcon name="alert" :size="26" />
    </span>
    <h1 class="error__title">Не удалось загрузить заявку</h1>
    <p class="error__text">{{ message }}</p>
    <button type="button" class="btn btn--primary" @click="emit('retry')">
      <AppIcon name="refresh" :size="18" />
      Попробовать снова
    </button>
  </section>
</template>

<style scoped>
.error {
  display: flex;
  flex-direction: column;
  align-items: center;
  max-width: 520px;
  padding: 36px 28px;
  margin: 40px auto 0;
  text-align: center;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-card);
}

.error__icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 56px;
  height: 56px;
  color: var(--color-danger);
  background: var(--color-danger-soft);
  border: 1px solid var(--color-danger-border);
  border-radius: 50%;
}

.error__title {
  margin-top: 16px;
  font-size: var(--text-xl);
  font-weight: 700;
}

.error__text {
  margin: 8px 0 20px;
  font-size: var(--text-sm);
  line-height: 1.55;
  color: var(--color-text-secondary);
}
</style>
