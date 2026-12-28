<script setup lang="ts">
import { computed } from 'vue'
import AppBadge from './AppBadge.vue'
import OrderItemCard from './OrderItemCard.vue'
import { positionsCount, positionsGenitive } from '../utils/plural'
import type { Item, Totals } from '../types/api'

const props = defineProps<{ items: Item[]; totals: Totals }>()

const matchedSummary = computed(
  () => `Подобрано ${props.totals.matchedCount} из ${positionsGenitive(props.totals.totalCount)}`,
)
const pendingLabel = computed(() => `${positionsCount(props.totals.pendingCount)} без цены`)
</script>

<template>
  <section class="items" aria-labelledby="items-title">
    <header class="items__header">
      <div>
        <h2 id="items-title" class="items__title">Товарные позиции</h2>
        <p class="items__subtitle">{{ matchedSummary }}</p>
      </div>
      <AppBadge v-if="totals.pendingCount > 0" tone="warning" icon="clock">{{ pendingLabel }}</AppBadge>
      <AppBadge v-else tone="success" icon="check">Все позиции подобраны</AppBadge>
    </header>

    <div class="items__list">
      <OrderItemCard v-for="item in items" :key="item.id" :item="item" />
    </div>
  </section>
</template>

<style scoped>
.items__header {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 16px;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 14px;
}

.items__title {
  font-size: var(--text-xl);
  font-weight: 700;
  line-height: 1.25;
}

.items__subtitle {
  margin-top: 2px;
  font-size: var(--text-sm);
  color: var(--color-text-secondary);
}

.items__list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
</style>
