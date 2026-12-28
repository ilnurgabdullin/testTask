const NBSP = '\u00a0'

/** 13178600 → «131 786 ₽». Деньги везде хранятся в целых копейках. */
export function formatKopecks(kopecks: number, currency = 'RUB'): string {
  const sign = kopecks < 0 ? '−' : ''
  const absolute = Math.abs(Math.round(kopecks))
  const rubles = Math.floor(absolute / 100)
  const cents = absolute % 100
  const groups = String(rubles).replace(/\B(?=(\d{3})+(?!\d))/g, NBSP)
  const symbol = currency === 'RUB' ? '₽' : currency
  if (cents === 0) {
    return `${sign}${groups}${NBSP}${symbol}`
  }
  return `${sign}${groups},${String(cents).padStart(2, '0')}${NBSP}${symbol}`
}
