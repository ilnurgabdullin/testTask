import { onUnmounted, ref } from 'vue'
import type { ProcessingCode } from '../types/api'

const STATE_PARAM = 'state'

function readRequestedState(): string | null {
  return new URLSearchParams(window.location.search).get(STATE_PARAM)
}

/**
 * Демо-состояние хранится в адресе страницы: ?state=offer_ready.
 * Ссылку на конкретное состояние можно скопировать и открыть у проверяющего.
 */
export function useDemoScenario() {
  const requestedState = ref<string | null>(readRequestedState())

  function onPopState() {
    requestedState.value = readRequestedState()
  }
  window.addEventListener('popstate', onPopState)
  onUnmounted(() => window.removeEventListener('popstate', onPopState))

  function setScenario(code: ProcessingCode | null) {
    const url = new URL(window.location.href)
    if (code) {
      url.searchParams.set(STATE_PARAM, code)
    } else {
      url.searchParams.delete(STATE_PARAM)
    }
    window.history.replaceState(null, '', url)
    requestedState.value = code
  }

  return { requestedState, setScenario }
}
