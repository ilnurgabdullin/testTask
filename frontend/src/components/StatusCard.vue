<script setup lang="ts">
import { computed } from 'vue'
import ActionBlock from './ActionBlock.vue'
import AppBadge from './AppBadge.vue'
import AppIcon from './AppIcon.vue'
import StatusStepper from './StatusStepper.vue'
import type { IconName } from './icons'
import type { ActionCode, Invoice, Payment, PaymentCode, Processing, ProcessingCode } from '../types/api'

const props = defineProps<{
  number: string
  processing: Processing
  payment: Payment
  invoice: Invoice
}>()

const emit = defineEmits<{ action: [code: ActionCode, target: ProcessingCode | null] }>()

const TONE_BY_CODE: Record<ProcessingCode, 'progress' | 'attention' | 'success'> = {
  received: 'progress',
  matching: 'progress',
  clarification: 'attention',
  offer_ready: 'attention',
  shipping: 'progress',
  completed: 'success',
}

const ICON_BY_CODE: Record<ProcessingCode, IconName> = {
  received: 'inbox',
  matching: 'search',
  clarification: 'alert',
  offer_ready: 'file-check',
  shipping: 'truck',
  completed: 'check-circle',
}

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

const tone = computed(() => TONE_BY_CODE[props.processing.code])
const icon = computed(() => ICON_BY_CODE[props.processing.code])
const paymentTone = computed(() => PAYMENT_TONE[props.payment.code])
const paymentIcon = computed(() => PAYMENT_ICON[props.payment.code])
</script>

<template>
  <section class="status" :class="`status--${tone}`" aria-labelledby="status-title">
    <div class="status__head">
      <div class="status__intro">
        <p class="status__eyebrow">Заявка № {{ number }}</p>
        <div class="status__title-row">
          <span class="status__icon" aria-hidden="true">
            <AppIcon :name="icon" :size="24" />
          </span>
          <h1 id="status-title" class="status__title">{{ processing.title }}</h1>
        </div>
        <p class="status__summary">{{ processing.summary }}</p>

        <div class="status__payment">
          <span class="status__payment-label">Оплата</span>
          <AppBadge :tone="paymentTone" :icon="paymentIcon">{{ payment.title }}</AppBadge>
        </div>
      </div>

      <div class="status__cta">
        <template v-if="invoice.available && invoice.downloadUrl">
          <a class="btn btn--primary status__download" :href="invoice.downloadUrl" :download="invoice.filename ?? undefined">
            <AppIcon name="download" :size="18" />
            Скачать счёт PDF
          </a>
          <p class="status__cta-hint">Счёт № {{ invoice.number }} · PDF</p>
        </template>
        <p v-else class="status__no-invoice">
          <AppIcon name="file-text" :size="16" />
          Счёт ещё не выставлен
        </p>
      </div>
    </div>

    <StatusStepper :steps="processing.steps" class="status__stepper" />

    <div class="status__footer">
      <ActionBlock
        v-if="processing.action"
        class="status__action"
        :action="processing.action"
        :invoice="invoice"
        @action="(code, target) => emit('action', code, target)"
      />
      <div v-else class="status__calm">
        <span class="status__calm-icon" aria-hidden="true">
          <AppIcon name="check" :size="14" />
        </span>
        <p><strong>От вас ничего не требуется.</strong> Мы напишем, когда понадобится ваше участие.</p>
      </div>

      <div class="status__next">
        <p class="status__next-label">
          <AppIcon name="arrow-right" :size="14" />
          Что дальше
        </p>
        <p class="status__next-text">{{ processing.nextStep }}</p>
      </div>
    </div>
  </section>
</template>

<style scoped>
.status {
  --status-accent: var(--color-accent);
  --status-accent-strong: var(--color-accent-strong);
  --status-accent-soft: var(--color-accent-soft);
  --status-accent-border: var(--color-accent-border);

  padding: 26px 26px 22px;
  overflow: hidden;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-top: 4px solid var(--status-accent);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-card);
}

.status--attention {
  --status-accent: #d98a1c;
  --status-accent-strong: var(--color-warning-strong);
  --status-accent-soft: var(--color-warning-soft);
  --status-accent-border: var(--color-warning-border);
}

.status--success {
  --status-accent: var(--color-success);
  --status-accent-strong: var(--color-success);
  --status-accent-soft: var(--color-success-soft);
  --status-accent-border: var(--color-success-border);
}

.status__head {
  display: flex;
  gap: 24px;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 24px;
}

.status__intro {
  min-width: 0;
}

.status__eyebrow {
  margin-bottom: 6px;
  font-size: var(--text-sm);
  font-weight: 600;
  color: var(--color-text-muted);
}

.status__title-row {
  display: flex;
  gap: 12px;
  align-items: center;
}

.status__icon {
  display: inline-flex;
  flex: none;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 44px;
  color: var(--status-accent-strong);
  background: var(--status-accent-soft);
  border: 1px solid var(--status-accent-border);
  border-radius: 12px;
}

.status__title {
  font-size: clamp(1.5rem, 1.2vw + 1.1rem, 2rem);
  font-weight: 800;
  line-height: 1.15;
  letter-spacing: -0.01em;
}

.status__summary {
  max-width: 640px;
  margin-top: 12px;
  font-size: 1.0625rem;
  line-height: 1.5;
  color: var(--color-text-secondary);
}

.status__payment {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  margin-top: 14px;
}

.status__payment-label {
  font-size: var(--text-xs);
  font-weight: 600;
  color: var(--color-text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.status__cta {
  display: flex;
  flex: none;
  flex-direction: column;
  align-items: flex-end;
  gap: 8px;
}

.status__download {
  padding: 13px 20px;
  white-space: nowrap;
}

.status__cta-hint {
  font-size: var(--text-xs);
  color: var(--color-text-muted);
}

.status__no-invoice {
  display: inline-flex;
  gap: 8px;
  align-items: center;
  padding: 11px 14px;
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--color-text-secondary);
  background: var(--color-surface-muted);
  border: 1px dashed var(--color-border-strong);
  border-radius: 10px;
  white-space: nowrap;
}

.status__stepper {
  padding: 18px 8px 4px;
  margin-bottom: 22px;
  border-top: 1px solid var(--color-border);
}

.status__footer {
  display: grid;
  grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr);
  gap: 14px;
  align-items: stretch;
}

.status__calm {
  display: flex;
  gap: 10px;
  align-items: flex-start;
  padding: 16px 18px;
  font-size: var(--text-sm);
  line-height: 1.5;
  color: var(--color-text-secondary);
  background: var(--color-success-soft);
  border: 1px solid var(--color-success-border);
  border-radius: 14px;
}

.status__calm strong {
  color: var(--color-text);
}

.status__calm-icon {
  display: inline-flex;
  flex: none;
  align-items: center;
  justify-content: center;
  width: 22px;
  height: 22px;
  margin-top: 1px;
  color: #ffffff;
  background: var(--color-success);
  border-radius: 50%;
}

.status__next {
  padding: 16px 18px;
  background: var(--color-surface-muted);
  border: 1px solid var(--color-border);
  border-radius: 14px;
}

.status__next-label {
  display: flex;
  gap: 6px;
  align-items: center;
  margin-bottom: 6px;
  font-size: var(--text-xs);
  font-weight: 700;
  color: var(--color-text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.status__next-text {
  font-size: var(--text-sm);
  line-height: 1.55;
  color: var(--color-text);
}

@media (max-width: 860px) {
  .status__head {
    flex-direction: column;
    gap: 16px;
  }

  .status__cta {
    flex-direction: row;
    flex-wrap: wrap;
    align-items: center;
    width: 100%;
  }

  .status__footer {
    grid-template-columns: minmax(0, 1fr);
  }
}

@media (max-width: 640px) {
  .status {
    padding: 20px 16px 16px;
  }

  .status__stepper {
    padding: 16px 0 2px;
    overflow-x: auto;
  }

  .status__download {
    width: 100%;
  }

  .status__cta-hint {
    width: 100%;
    text-align: center;
  }
}
</style>
