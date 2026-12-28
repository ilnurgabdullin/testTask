import { onBeforeUnmount, ref, watch, type Ref } from 'vue'
import { ApiError, fetchOrder, fetchOrderScenarios } from '../api/client'
import { ORDER_NUMBER } from '../config'
import type { OrderView, ProcessingCode, ScenarioInfo } from '../types/api'

/**
 * Загружает список демо-состояний и view-модель заявки под выбранное состояние.
 * Если в адресе неизвестное состояние — показывается базовое, без ошибки.
 */
export function useOrderView(requestedState: Ref<string | null>) {
  const order = ref<OrderView | null>(null)
  const scenarios = ref<ScenarioInfo[]>([])
  const loading = ref(true)
  const error = ref<string | null>(null)

  let controller: AbortController | null = null
  let knownScenarios: ScenarioInfo[] | null = null

  async function load() {
    controller?.abort()
    controller = new AbortController()
    const { signal } = controller
    loading.value = true
    error.value = null

    try {
      if (!knownScenarios) {
        knownScenarios = await fetchOrderScenarios(signal)
        scenarios.value = knownScenarios
      }
      const defaultCode = knownScenarios.find((entry) => entry.isDefault)?.code ?? knownScenarios[0]?.code ?? 'matching'
      const requested = knownScenarios.find((entry) => entry.code === requestedState.value)?.code
      const scenario: ProcessingCode = requested ?? defaultCode
      order.value = await fetchOrder(ORDER_NUMBER, scenario, signal)
    } catch (caught) {
      if (signal.aborted) return
      if (caught instanceof ApiError) {
        error.value = caught.message
      } else {
        error.value = 'Не удалось загрузить заявку. Попробуйте ещё раз.'
      }
    } finally {
      if (!signal.aborted) loading.value = false
    }
  }

  watch(requestedState, () => {
    void load()
  })
  void load()
  onBeforeUnmount(() => controller?.abort())

  return { order, scenarios, loading, error, reload: load }
}
