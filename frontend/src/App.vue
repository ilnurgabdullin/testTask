<script setup lang="ts">
import { onBeforeUnmount, ref } from 'vue'
import AppFooter from './components/AppFooter.vue'
import AppHeader from './components/AppHeader.vue'
import DemoSwitcher from './components/DemoSwitcher.vue'
import ErrorState from './components/ErrorState.vue'
import LoadingState from './components/LoadingState.vue'
import OrderItemsSection from './components/OrderItemsSection.vue'
import PayerCard from './components/PayerCard.vue'
import StatusCard from './components/StatusCard.vue'
import TotalsCard from './components/TotalsCard.vue'
import { useDemoScenario } from './composables/useDemoScenario'
import { useOrderView } from './composables/useOrderView'
import type { ActionCode, ProcessingCode } from './types/api'

const { requestedState, setScenario } = useDemoScenario()
const { order, scenarios, loading, error, reload } = useOrderView(requestedState)

const toast = ref<string | null>(null)
let toastTimer: ReturnType<typeof setTimeout> | undefined

function showToast(message: string) {
  toast.value = message
  if (toastTimer) clearTimeout(toastTimer)
  toastTimer = setTimeout(() => {
    toast.value = null
  }, 4500)
}

onBeforeUnmount(() => {
  if (toastTimer) clearTimeout(toastTimer)
})

function handleAction(code: ActionCode, target: ProcessingCode | null) {
  if (code === 'approve_substitution') {
    // В прототипе ответ покупателя не сохраняется: просто показываем следующее состояние.
    setScenario(target ?? 'offer_ready')
    showToast('Замена согласована (демо): подбор завершён, счёт пересчитан.')
  }
}

function handleSelectScenario(code: ProcessingCode) {
  setScenario(code)
}
</script>

<template>
  <div class="app">
    <AppHeader :order-number="order?.number ?? null">
      <DemoSwitcher
        :scenarios="scenarios"
        :current="order?.scenario ?? null"
        :busy="loading && order !== null"
        @select="handleSelectScenario"
      />
    </AppHeader>

    <main class="page">
      <ErrorState v-if="error" :message="error" @retry="reload" />

      <div v-else-if="order" class="page__content" :class="{ 'page__content--busy': loading }">
        <StatusCard
          class="page__status"
          :number="order.number"
          :processing="order.processing"
          :payment="order.payment"
          :invoice="order.invoice"
          @action="handleAction"
        />

        <div class="layout">
          <OrderItemsSection class="layout__items" :items="order.items" :totals="order.totals" />
          <aside class="layout__side">
            <TotalsCard
              class="layout__totals"
              :totals="order.totals"
              :payment="order.payment"
              :invoice="order.invoice"
            />
            <PayerCard class="layout__payer" :payer="order.payer" />
          </aside>
        </div>
      </div>

      <LoadingState v-else />
    </main>

    <AppFooter />

    <Transition name="toast">
      <div v-if="toast" class="toast" role="status" aria-live="polite">{{ toast }}</div>
    </Transition>
  </div>
</template>

<style scoped>
.app {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.page {
  flex: 1;
  width: 100%;
  max-width: var(--container-width);
  padding: 28px 20px 56px;
  margin: 0 auto;
}

.page__content {
  transition: opacity 0.15s ease;
}

.page__content--busy {
  opacity: 0.6;
}

.page__status {
  margin-bottom: 20px;
}

.layout {
  display: grid;
  grid-template-areas: 'items side';
  grid-template-columns: minmax(0, 1fr) 360px;
  gap: 20px;
  align-items: start;
}

.layout__items {
  grid-area: items;
}

.layout__side {
  display: flex;
  flex-direction: column;
  grid-area: side;
  gap: 20px;
  min-width: 0;
}

.toast {
  position: fixed;
  bottom: 24px;
  left: 50%;
  z-index: 60;
  max-width: calc(100vw - 32px);
  padding: 12px 18px;
  font-size: var(--text-sm);
  color: #ffffff;
  text-align: center;
  background: #1c2438;
  border-radius: 12px;
  box-shadow: var(--shadow-popover);
  transform: translateX(-50%);
}

.toast-enter-active,
.toast-leave-active {
  transition:
    opacity 0.2s ease,
    transform 0.2s ease;
}

.toast-enter-from,
.toast-leave-to {
  opacity: 0;
  transform: translate(-50%, 8px);
}

@media (max-width: 960px) {
  .page {
    padding: 20px 14px 44px;
  }

  /* На узком экране итог идёт до списка позиций, реквизиты — после. */
  .layout {
    grid-template-areas:
      'totals'
      'items'
      'payer';
    grid-template-columns: minmax(0, 1fr);
  }

  .layout__side {
    display: contents;
  }

  .layout__totals {
    grid-area: totals;
  }

  .layout__payer {
    grid-area: payer;
  }

}
</style>
