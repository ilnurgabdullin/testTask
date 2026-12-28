<script setup lang="ts">
import { computed } from 'vue'
import AppBadge from './AppBadge.vue'
import AppIcon from './AppIcon.vue'
import type { IconName } from './icons'
import { formatKopecks } from '../utils/money'
import { positionsGenitive } from '../utils/plural'
import type { Invoice, Payment, PaymentCode, Totals } from '../types/api'

const props = defineProps<{ totals: Totals; payment: Payment; invoice: Invoice }>()

const PAYMENT_TONE: Record<PaymentCode, 'neutral' | 'warning' | 'success'> = {
  not_issued: 'neutral',
  unpaid: 'warning',
  paid: 'success',
}

const PAYMENT_ICON: Record<PaymentCode, IconName> = {
  not_issued: 'file-text',
  unpaid: 'credit-card',
  paid: 'check-circle',
}

const hasEstimate = computed(() => props.totals.matchedCount > 0)
const amountLabel = computed(() => (props.totals.isPreliminary ? 'Итог по подобранным позициям' : 'Итог заявки'))
const amount = computed(() => formatKopecks(props.totals.estimatedKopecks, props.totals.currency))
const progress = computed(() =>
  Math.round((props.totals.matchedCount / Math.max(props.totals.totalCount, 1)) * 100),
)
const paymentTone = computed(() => PAYMENT_TONE[props.payment.code])
const paymentIcon = computed(() => PAYMENT_ICON[props.payment.code])
const noteIcon = computed<IconName>(() => (props.totals.isPreliminary ? 'info' : 'check-circle'))
</script>

<template>
  <section class="totals" aria-labelledby="totals-title">
    <h2 id="totals-title" class="totals__title">Итог заявки</h2>

    <p class="totals__caption">{{ amountLabel }}</p>
    <p v-if="hasEstimate" class="totals__amount numeric">{{ amount }}</p>
    <p v-else class="totals__amount totals__amount--empty">Пока не рассчитан</p>

    <div v-if="totals.matchedCount > 0" class="totals__progress">
      <div class="totals__progress-head">
        <span>Подобрано {{ totals.matchedCount }} из {{ positionsGenitive(totals.totalCount) }}</span>
        <span class="numeric">{{ progress }}%</span>
      </div>
      <div
        class="totals__bar"
        role="progressbar"
        :aria-valuenow="progress"
        aria-valuemin="0"
        aria-valuemax="100"
        :aria-label="`Подобрано ${progress}% позиций`"
      >
        <span class="totals__bar-fill" :style="{ width: `${progress}%` }" />
      </div>
    </div>

    <p class="totals__note" :class="totals.isPreliminary ? 'totals__note--warning' : 'totals__note--success'">
      <span class="totals__note-icon"><AppIcon :name="noteIcon" :size="17" /></span>
      <span>{{ totals.note }}</span>
    </p>

    <hr class="totals__divider" />

    <h3 class="totals__subtitle">Счёт и оплата</h3>

    <div class="totals__row">
      <span class="totals__row-label">Оплата</span>
      <AppBadge :tone="paymentTone" :icon="paymentIcon">{{ payment.title }}</AppBadge>
    </div>
    <p class="totals__payment-note">{{ payment.note }}</p>

    <template v-if="invoice.available && invoice.downloadUrl">
      <div class="totals__invoice">
        <span class="totals__invoice-icon" aria-hidden="true">
          <AppIcon name="file-text" :size="20" />
        </span>
        <div>
          <p class="totals__invoice-title">Счёт № {{ invoice.number }}</p>
          <p class="totals__invoice-file">{{ invoice.filename }}</p>
        </div>
      </div>

      <a class="btn btn--primary btn--block" :href="invoice.downloadUrl" :download="invoice.filename ?? undefined">
        <AppIcon name="download" :size="18" />
        Скачать счёт PDF
      </a>
      <p class="totals__fineprint">{{ invoice.note }}</p>
    </template>
    <p v-else class="totals__no-invoice">{{ invoice.note }}</p>
  </section>
</template>

<style scoped>
.totals {
  padding: 22px;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-card);
}

.totals__title {
  margin-bottom: 12px;
  font-size: 1.0625rem;
  font-weight: 700;
}

.totals__caption {
  font-size: var(--text-sm);
  color: var(--color-text-secondary);
}

.totals__amount {
  margin: 2px 0 14px;
  font-size: clamp(1.9rem, 1.2vw + 1.4rem, 2.3rem);
  font-weight: 800;
  line-height: 1.15;
  letter-spacing: -0.015em;
}

.totals__amount--empty {
  font-size: 1.5rem;
  color: var(--color-text-muted);
  letter-spacing: 0;
}

.totals__progress {
  margin-bottom: 14px;
}

.totals__progress-head {
  display: flex;
  justify-content: space-between;
  margin-bottom: 6px;
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--color-text-secondary);
}

.totals__bar {
  height: 6px;
  overflow: hidden;
  background: var(--color-neutral-soft);
  border-radius: var(--radius-pill);
}

.totals__bar-fill {
  display: block;
  height: 100%;
  background: var(--color-accent);
  border-radius: var(--radius-pill);
  transition: width 0.3s ease;
}

.totals__note {
  display: flex;
  gap: 10px;
  align-items: flex-start;
  padding: 12px 14px;
  font-size: var(--text-sm);
  line-height: 1.5;
  border: 1px solid transparent;
  border-radius: 12px;
}

.totals__note--warning {
  color: var(--color-text);
  background: var(--color-warning-soft);
  border-color: var(--color-warning-border);
}

.totals__note--warning .totals__note-icon {
  color: var(--color-warning);
}

.totals__note--success {
  color: var(--color-text);
  background: var(--color-success-soft);
  border-color: var(--color-success-border);
}

.totals__note--success .totals__note-icon {
  color: var(--color-success);
}

.totals__note-icon {
  display: inline-flex;
  flex: none;
  margin-top: 2px;
}

.totals__divider {
  height: 1px;
  margin: 20px 0 16px;
  background: var(--color-border);
  border: 0;
}

.totals__subtitle {
  margin-bottom: 12px;
  font-size: var(--text-base);
  font-weight: 700;
}

.totals__row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  justify-content: space-between;
}

.totals__row-label {
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--color-text-secondary);
}

.totals__payment-note {
  margin: 8px 0 16px;
  font-size: var(--text-sm);
  line-height: 1.5;
  color: var(--color-text-secondary);
}

.totals__invoice {
  display: flex;
  gap: 12px;
  align-items: center;
  padding: 12px 14px;
  margin-bottom: 12px;
  background: var(--color-surface-muted);
  border: 1px solid var(--color-border);
  border-radius: 12px;
}

.totals__invoice-icon {
  display: inline-flex;
  flex: none;
  align-items: center;
  justify-content: center;
  width: 38px;
  height: 38px;
  color: var(--color-accent-strong);
  background: var(--color-accent-soft);
  border-radius: 10px;
}

.totals__invoice-title {
  font-size: 0.9375rem;
  font-weight: 600;
  line-height: 1.3;
}

.totals__invoice-file {
  font-size: var(--text-xs);
  color: var(--color-text-muted);
}

.totals__fineprint {
  margin-top: 10px;
  font-size: var(--text-xs);
  line-height: 1.45;
  color: var(--color-text-muted);
  text-align: center;
}

.totals__no-invoice {
  padding: 12px 14px;
  font-size: var(--text-sm);
  line-height: 1.5;
  color: var(--color-text-secondary);
  background: var(--color-surface-muted);
  border: 1px dashed var(--color-border-strong);
  border-radius: 12px;
}
</style>
