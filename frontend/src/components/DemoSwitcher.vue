<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import AppBadge from './AppBadge.vue'
import AppIcon from './AppIcon.vue'
import type { ProcessingCode, ScenarioInfo } from '../types/api'

defineProps<{
  scenarios: ScenarioInfo[]
  current: ProcessingCode | null
  busy?: boolean
}>()

const emit = defineEmits<{ select: [code: ProcessingCode] }>()

const isOpen = ref(false)
const root = ref<HTMLElement | null>(null)

function close() {
  isOpen.value = false
}

function select(code: ProcessingCode) {
  emit('select', code)
}

function onDocumentPointerDown(event: Event) {
  if (!isOpen.value) return
  if (root.value && event.target instanceof Node && !root.value.contains(event.target)) {
    close()
  }
}

function onDocumentKeydown(event: KeyboardEvent) {
  if (event.key === 'Escape') close()
}

onMounted(() => {
  document.addEventListener('pointerdown', onDocumentPointerDown)
  document.addEventListener('keydown', onDocumentKeydown)
})

onBeforeUnmount(() => {
  document.removeEventListener('pointerdown', onDocumentPointerDown)
  document.removeEventListener('keydown', onDocumentKeydown)
})
</script>

<template>
  <div ref="root" class="demo">
    <button
      type="button"
      class="demo__trigger"
      :aria-expanded="isOpen"
      aria-controls="demo-panel"
      @click="isOpen = !isOpen"
    >
      <AppIcon :name="isOpen ? 'x' : 'layers'" :size="15" />
      <span>Демо-состояния</span>
    </button>

    <Transition name="demo-pop">
      <section v-show="isOpen" id="demo-panel" class="demo__panel" aria-label="Демонстрация состояний заявки">
        <header class="demo__header">
          <div>
            <p class="demo__kicker">Демо-режим</p>
            <h2 class="demo__title">Состояния заявки</h2>
          </div>
          <button type="button" class="demo__close" aria-label="Закрыть панель состояний" @click="close">
            <AppIcon name="x" :size="18" />
          </button>
        </header>

        <p class="demo__hint">
          Выберите этап обработки, чтобы посмотреть, как меняется страница. Ссылка с параметром
          <code>?state=…</code> сразу откроет нужное состояние.
        </p>

        <ul class="demo__list">
          <li v-for="scenario in scenarios" :key="scenario.code">
            <button
              type="button"
              class="demo__option"
              :class="{ 'demo__option--active': scenario.code === current }"
              :aria-pressed="scenario.code === current"
              :disabled="busy"
              @click="select(scenario.code)"
            >
              <span class="demo__radio" aria-hidden="true" />
              <span class="demo__option-text">
                <span class="demo__option-title">
                  {{ scenario.title }}
                  <AppBadge v-if="scenario.isDefault" tone="info" size="sm">по умолчанию</AppBadge>
                </span>
                <span class="demo__option-desc">{{ scenario.description }}</span>
              </span>
            </button>
          </li>
        </ul>
      </section>
    </Transition>
  </div>
</template>

<style scoped>
.demo {
  position: relative;
  display: inline-flex;
}

.demo__trigger {
  display: inline-flex;
  gap: 6px;
  align-items: center;
  padding: 6px 12px;
  font-size: var(--text-xs);
  font-weight: 600;
  line-height: 1.4;
  color: var(--color-text);
  background: var(--color-surface);
  border: 1px solid var(--color-border-strong);
  border-radius: var(--radius-pill);
  transition:
    border-color 0.15s ease,
    background-color 0.15s ease,
    color 0.15s ease;
}

.demo__trigger:hover {
  border-color: var(--color-accent);
  color: var(--color-accent-strong);
}

.demo__trigger[aria-expanded='true'] {
  color: var(--color-accent-strong);
  background: var(--color-accent-soft);
  border-color: var(--color-accent);
}

/* Панель вынесена из потока шапки: на десктопе раскрывается под кнопкой справа,
   на узких экранах — как шторка у нижнего края. */
.demo__panel {
  position: fixed;
  top: 74px;
  right: max(20px, calc((100vw - 1180px) / 2));
  z-index: 55;
  width: min(400px, calc(100vw - 24px));
  max-height: min(70vh, 600px);
  padding: 18px;
  overflow-y: auto;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: 16px;
  box-shadow: var(--shadow-popover);
}

.demo__header {
  display: flex;
  gap: 12px;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 8px;
}

.demo__kicker {
  font-size: var(--text-xs);
  font-weight: 700;
  letter-spacing: 0.05em;
  color: var(--color-accent-strong);
  text-transform: uppercase;
}

.demo__title {
  font-size: var(--text-lg);
  font-weight: 700;
  line-height: 1.25;
}

.demo__close {
  display: inline-flex;
  flex: none;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  color: var(--color-text-secondary);
  background: var(--color-surface-muted);
  border: 1px solid var(--color-border);
  border-radius: 8px;
}

.demo__close:hover {
  color: var(--color-text);
  border-color: var(--color-border-strong);
}

.demo__hint {
  margin-bottom: 12px;
  font-size: var(--text-sm);
  line-height: 1.45;
  color: var(--color-text-secondary);
}

.demo__hint code {
  padding: 1px 5px;
  font-size: 0.8125rem;
  background: var(--color-neutral-soft);
  border-radius: 5px;
}

.demo__list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.demo__option {
  display: flex;
  gap: 10px;
  align-items: flex-start;
  width: 100%;
  padding: 10px 12px;
  text-align: left;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: 12px;
  transition:
    border-color 0.15s ease,
    background-color 0.15s ease;
}

.demo__option:hover:not(:disabled) {
  border-color: var(--color-accent);
}

.demo__option:disabled {
  cursor: progress;
  opacity: 0.7;
}

.demo__option--active {
  background: var(--color-accent-soft);
  border-color: var(--color-accent);
}

.demo__radio {
  position: relative;
  flex: none;
  width: 16px;
  height: 16px;
  margin-top: 2px;
  background: var(--color-surface);
  border: 2px solid var(--color-border-strong);
  border-radius: 50%;
}

.demo__option--active .demo__radio {
  border-color: var(--color-accent);
}

.demo__option--active .demo__radio::after {
  position: absolute;
  inset: 2px;
  content: '';
  background: var(--color-accent);
  border-radius: 50%;
}

.demo__option-text {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.demo__option-title {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 8px;
  align-items: center;
  font-size: var(--text-sm);
  font-weight: 600;
  line-height: 1.35;
}

.demo__option-desc {
  font-size: var(--text-xs);
  line-height: 1.45;
  color: var(--color-text-secondary);
}

.demo-pop-enter-active,
.demo-pop-leave-active {
  transition:
    opacity 0.15s ease,
    transform 0.15s ease;
}

.demo-pop-enter-from,
.demo-pop-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

@media (max-width: 960px) {
  .demo__panel {
    top: auto;
    right: 12px;
    bottom: 12px;
    left: 12px;
    width: auto;
    max-height: 72vh;
  }
}
</style>
