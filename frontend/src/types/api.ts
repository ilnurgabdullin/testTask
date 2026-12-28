/** Контракт ответов FastAPI-мока (см. backend/app/models.py и /api/docs). */

export type ProcessingCode = 'received' | 'matching' | 'clarification' | 'offer_ready' | 'shipping' | 'completed'

export type PaymentCode = 'not_issued' | 'unpaid' | 'paid'

export type StepState = 'done' | 'current' | 'upcoming'

export type ActionCode = 'approve_substitution' | 'download_invoice'

export interface Step {
  key: string
  label: string
  state: StepState
  note: string | null
}

export interface ActionButton {
  label: string
  action: ActionCode
  targetScenario: ProcessingCode | null
}

export interface Action {
  title: string
  description: string
  primary: ActionButton | null
  secondaryText: string | null
}

export interface Processing {
  code: ProcessingCode
  title: string
  summary: string
  nextStep: string
  actionRequired: boolean
  action: Action | null
  steps: Step[]
}

export interface Payment {
  code: PaymentCode
  title: string
  note: string
}

export interface Offer {
  supplierName: string
  supplierSku: string
  unitPriceKopecks: number
  lineTotalKopecks: number
  shippingEta: string
}

export interface Item {
  id: number
  clientName: string
  quantity: number
  unit: string
  status: 'matched' | 'pending'
  offer: Offer | null
}

export interface Totals {
  currency: string
  estimatedKopecks: number
  matchedCount: number
  totalCount: number
  pendingCount: number
  pendingQuantity: number
  isPreliminary: boolean
  note: string
}

export interface Invoice {
  available: boolean
  number: string | null
  filename: string | null
  downloadUrl: string | null
  isTraining: boolean
  note: string
}

export interface Payer {
  name: string
  inn: string
  kpp: string
  address: string
  email: string
  isFictional: boolean
  note: string
}

export interface OrderView {
  number: string
  scenario: ProcessingCode
  processing: Processing
  payment: Payment
  totals: Totals
  items: Item[]
  invoice: Invoice
  payer: Payer
}

export interface ScenarioInfo {
  code: ProcessingCode
  title: string
  description: string
  isDefault: boolean
}
