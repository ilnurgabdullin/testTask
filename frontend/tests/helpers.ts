import type { OrderView, ScenarioInfo } from '../src/types/api'
import clarificationRaw from './fixtures/order-clarification.json'
import completedRaw from './fixtures/order-completed.json'
import matchingRaw from './fixtures/order-matching.json'
import offerReadyRaw from './fixtures/order-offer-ready.json'
import receivedRaw from './fixtures/order-received.json'
import shippingRaw from './fixtures/order-shipping.json'
import scenariosRaw from './fixtures/scenarios.json'

// Фикстуры — это реальные ответы FastAPI-мока (см. backend/app/service.py).
export const matchingOrder = matchingRaw as unknown as OrderView
export const clarificationOrder = clarificationRaw as unknown as OrderView
export const offerReadyOrder = offerReadyRaw as unknown as OrderView
export const receivedOrder = receivedRaw as unknown as OrderView
export const shippingOrder = shippingRaw as unknown as OrderView
export const completedOrder = completedRaw as unknown as OrderView
export const scenarios = scenariosRaw as unknown as ScenarioInfo[]

/** Заменяет неразрывные пробелы обычными, чтобы удобно сравнивать текст. */
export function plain(text: string): string {
  return text.replace(/\u00a0/g, ' ')
}
