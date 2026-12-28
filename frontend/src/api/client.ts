import type { OrderView, ProcessingCode, ScenarioInfo } from '../types/api'

const API_BASE = '/api'

export class ApiError extends Error {
  readonly status: number

  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

async function request<T>(path: string, signal?: AbortSignal): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${API_BASE}${path}`, { signal, headers: { Accept: 'application/json' } })
  } catch (error) {
    if (signal?.aborted) throw error
    throw new ApiError('Не удалось связаться с сервером. Проверьте подключение и попробуйте ещё раз.', 0)
  }

  if (!response.ok) {
    throw new ApiError(await readErrorMessage(response), response.status)
  }
  return (await response.json()) as T
}

async function readErrorMessage(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as { detail?: unknown }
    if (typeof body.detail === 'string') return body.detail
  } catch {
    // тело не JSON — ниже вернём общий текст
  }
  return `Сервер ответил ошибкой ${response.status}. Попробуйте ещё раз.`
}

export function fetchOrderScenarios(signal?: AbortSignal): Promise<ScenarioInfo[]> {
  return request<ScenarioInfo[]>('/demo/scenarios', signal)
}

export function fetchOrder(
  number: string,
  scenario: ProcessingCode | null,
  signal?: AbortSignal,
): Promise<OrderView> {
  const query = scenario ? `?state=${encodeURIComponent(scenario)}` : ''
  return request<OrderView>(`/orders/${encodeURIComponent(number)}${query}`, signal)
}
