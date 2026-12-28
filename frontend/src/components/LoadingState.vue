<template>
  <div class="loading" aria-busy="true" aria-live="polite">
    <p class="loading__text" role="status">Загружаем заявку…</p>

    <div class="loading__skeleton" aria-hidden="true">
      <div class="loading__block loading__block--hero">
        <span class="loading__line loading__line--sm" />
        <span class="loading__line loading__line--lg" />
        <span class="loading__line loading__line--md" />
        <span class="loading__line loading__line--steps" />
      </div>

      <div class="loading__grid">
        <div class="loading__block loading__block--list">
          <span class="loading__line loading__line--md" />
          <span class="loading__line loading__line--card" />
          <span class="loading__line loading__line--card" />
          <span class="loading__line loading__line--card" />
        </div>
        <div class="loading__block loading__block--side">
          <span class="loading__line loading__line--sm" />
          <span class="loading__line loading__line--xl" />
          <span class="loading__line loading__line--md" />
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.loading__text {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
}

.loading__skeleton {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.loading__block {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 24px;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
}

.loading__grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 360px;
  gap: 20px;
  align-items: start;
}

.loading__line {
  display: block;
  height: 14px;
  background: linear-gradient(90deg, #e9edf4 25%, #f4f6fa 50%, #e9edf4 75%);
  background-size: 200% 100%;
  border-radius: 7px;
  animation: loading-shimmer 1.4s ease-in-out infinite;
}

.loading__line--sm {
  width: 30%;
  height: 12px;
}

.loading__line--md {
  width: 60%;
}

.loading__line--lg {
  width: 46%;
  height: 30px;
}

.loading__line--xl {
  width: 70%;
  height: 34px;
}

.loading__line--steps {
  width: 100%;
  height: 56px;
  margin-top: 10px;
}

.loading__line--card {
  width: 100%;
  height: 112px;
  border-radius: 14px;
}

@keyframes loading-shimmer {
  from {
    background-position: 200% 0;
  }

  to {
    background-position: -200% 0;
  }
}

@media (max-width: 960px) {
  .loading__grid {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
