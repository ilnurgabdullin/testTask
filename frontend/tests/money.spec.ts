import { describe, expect, it } from 'vitest'
import { formatKopecks } from '../src/utils/money'

const NBSP = '\u00a0'

describe('formatKopecks', () => {
  it('форматирует итог 131 786 ₽', () => {
    expect(formatKopecks(13_178_600)).toBe(`131${NBSP}786${NBSP}₽`)
  })

  it('группирует разряды и печатает копейки, только когда они есть', () => {
    expect(formatKopecks(203_800)).toBe(`2${NBSP}038${NBSP}₽`)
    expect(formatKopecks(123_456)).toBe(`1${NBSP}234,56${NBSP}₽`)
    expect(formatKopecks(50)).toBe(`0,50${NBSP}₽`)
  })

  it('обрабатывает ноль, большие суммы и отрицательные значения', () => {
    expect(formatKopecks(0)).toBe(`0${NBSP}₽`)
    expect(formatKopecks(10_000_000_000)).toBe(`100${NBSP}000${NBSP}000${NBSP}₽`)
    expect(formatKopecks(-150)).toBe(`−1,50${NBSP}₽`)
  })
})
