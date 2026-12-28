<script setup lang="ts">
import { computed } from 'vue'
import AppBadge from './AppBadge.vue'
import AppIcon from './AppIcon.vue'
import { formatKopecks } from '../utils/money'
import type { Item } from '../types/api'

const props = defineProps<{ item: Item }>()

const isMatched = computed(() => props.item.offer !== null)
const quantityLabel = computed(() => `${props.item.quantity} ${props.item.unit}`)
</script>

<template>
  <article class="item" :class="isMatched ? 'item--matched' : 'item--pending'" :aria-label="`Позиция № ${item.id}`">
    <header class="item__head">
      <span class="item__number">№ {{ item.id }}</span>
      <AppBadge v-if="isMatched" tone="success" icon="check">Подобрано</AppBadge>
      <AppBadge v-else tone="warning" icon="clock">Пока не подобрано</AppBadge>
    </header>

    <div class="item__body">
      <div class="item__block">
        <p class="item__label">Ваша позиция</p>
        <p class="item__name">{{ item.clientName }}</p>
        <p class="item__qty">
          Количество: <strong class="numeric">{{ quantityLabel }}</strong>
        </p>
      </div>

      <div class="item__connector" aria-hidden="true">
        <AppIcon :name="isMatched ? 'arrow-right' : 'clock'" :size="18" />
      </div>

      <div v-if="item.offer" class="item__block">
        <p class="item__label">
          Предложение поставщика
          <span class="item__sku">арт. {{ item.offer.supplierSku }}</span>
        </p>
        <p class="item__name">{{ item.offer.supplierName }}</p>
      </div>
      <div v-else class="item__block">
        <p class="item__label">Предложение поставщика</p>
        <p class="item__pending-title">Ещё подбираем товар у поставщика</p>
        <p class="item__pending-text">Предложение появится здесь, когда менеджер его подготовит.</p>
      </div>
    </div>

    <dl v-if="item.offer" class="item__figures">
      <div class="item__figure">
        <dt>Цена за ед.</dt>
        <dd class="numeric">{{ formatKopecks(item.offer.unitPriceKopecks) }}</dd>
      </div>
      <div class="item__figure">
        <dt>Сумма по позиции</dt>
        <dd class="numeric item__figure-total">{{ formatKopecks(item.offer.lineTotalKopecks) }}</dd>
      </div>
      <div class="item__figure item__figure--eta">
        <dt>Срок отгрузки</dt>
        <dd>
          <AppIcon name="truck" :size="16" />
          <span>{{ item.offer.shippingEta }}</span>
        </dd>
      </div>
    </dl>

    <div v-else class="item__pending-footer">
      <p>
        <AppIcon name="info" :size="16" />
        <span><strong>Стоимость не рассчитана:</strong> позиция пока не входит в итог.</span>
      </p>
      <p>
        <AppIcon name="truck" :size="16" />
        <span><strong>Срок отгрузки</strong> определим после подбора.</span>
      </p>
    </div>
  </article>
</template>

<style scoped>
.item {
  padding: 18px 20px;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  box-shadow: 0 1px 2px rgba(24, 32, 51, 0.04);
}

.item--pending {
  background: #fffdf8;
  border-color: var(--color-warning-border);
}

.item__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 14px;
}

.item__number {
  font-size: 0.8125rem;
  font-weight: 700;
  color: var(--color-text-secondary);
}

.item__body {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 36px minmax(0, 1.1fr);
  align-items: start;
}

.item__block {
  min-width: 0;
}

.item__label {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 8px;
  align-items: baseline;
  margin-bottom: 4px;
  font-size: var(--text-xs);
  font-weight: 600;
  letter-spacing: 0.04em;
  color: var(--color-text-muted);
  text-transform: uppercase;
}

.item__sku {
  padding: 1px 7px;
  font-size: 0.6875rem;
  font-weight: 600;
  letter-spacing: 0;
  color: var(--color-text-secondary);
  text-transform: none;
  background: var(--color-neutral-soft);
  border-radius: 6px;
}

.item__name {
  font-size: 1rem;
  font-weight: 600;
  line-height: 1.4;
  overflow-wrap: anywhere;
}

.item__qty {
  margin-top: 8px;
  font-size: var(--text-sm);
  color: var(--color-text-secondary);
}

.item__qty strong {
  color: var(--color-text);
}

.item__connector {
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding-top: 26px;
  color: var(--color-text-muted);
}

.item--matched .item__connector {
  color: var(--color-accent);
}

.item--pending .item__connector {
  color: var(--color-warning);
}

.item__pending-title {
  font-size: 0.9375rem;
  font-weight: 600;
  line-height: 1.4;
}

.item__pending-text {
  margin-top: 2px;
  font-size: var(--text-sm);
  line-height: 1.45;
  color: var(--color-text-secondary);
}

.item__figures {
  display: grid;
  grid-template-columns: minmax(0, 0.8fr) minmax(0, 0.9fr) minmax(0, 1.3fr);
  gap: 12px 20px;
  padding-top: 14px;
  margin-top: 16px;
  border-top: 1px dashed var(--color-border-strong);
}

.item__figure dt {
  margin-bottom: 3px;
  font-size: var(--text-xs);
  font-weight: 600;
  letter-spacing: 0.04em;
  color: var(--color-text-muted);
  text-transform: uppercase;
}

.item__figure dd {
  font-size: 0.9375rem;
  font-weight: 600;
  line-height: 1.35;
}

.item__figure-total {
  font-size: 1.0625rem !important;
  font-weight: 700 !important;
}

.item__figure--eta dd {
  display: flex;
  gap: 6px;
  align-items: flex-start;
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--color-text-secondary);
}

.item__figure--eta .icon {
  margin-top: 1px;
  color: var(--color-text-muted);
}

.item__pending-footer {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding-top: 12px;
  margin-top: 16px;
  font-size: var(--text-sm);
  line-height: 1.45;
  color: var(--color-text-secondary);
  border-top: 1px dashed var(--color-warning-border);
}

.item__pending-footer p {
  display: flex;
  gap: 8px;
  align-items: flex-start;
}

.item__pending-footer .icon {
  margin-top: 2px;
  color: var(--color-warning);
}

.item__pending-footer strong {
  color: var(--color-text);
}

@media (max-width: 640px) {
  .item {
    padding: 16px;
  }

  .item__body {
    grid-template-columns: minmax(0, 1fr);
  }

  .item__connector {
    justify-content: flex-start;
    padding: 6px 0 6px 2px;
  }

  .item__connector .icon {
    transform: rotate(90deg);
  }

  .item__figures {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
    gap: 12px 16px;
  }

  .item__figure--eta {
    grid-column: 1 / -1;
  }
}
</style>
