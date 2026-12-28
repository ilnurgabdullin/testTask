import { describe, expect, it } from 'vitest'
import { pluralRu, positionsCount, positionsGenitive } from '../src/utils/plural'

const FORMS = ['позиция', 'позиции', 'позиций'] as const

describe('pluralRu', () => {
  it.each([
    [0, 'позиций'],
    [1, 'позиция'],
    [2, 'позиции'],
    [4, 'позиции'],
    [5, 'позиций'],
    [11, 'позиций'],
    [12, 'позиций'],
    [21, 'позиция'],
    [22, 'позиции'],
    [102, 'позиции'],
    [111, 'позиций'],
  ])('%i → %s', (count, expected) => {
    expect(pluralRu(count, FORMS)).toBe(expected)
  })
})

describe('positionsCount / positionsGenitive', () => {
  it('согласует количество без предлога', () => {
    expect(positionsCount(1)).toBe('1 позиция')
    expect(positionsCount(2)).toBe('2 позиции')
    expect(positionsCount(5)).toBe('5 позиций')
  })

  it('согласует родительный падеж после «из»', () => {
    expect(positionsGenitive(1)).toBe('1 позиции')
    expect(positionsGenitive(10)).toBe('10 позиций')
    expect(positionsGenitive(21)).toBe('21 позиции')
    expect(positionsGenitive(22)).toBe('22 позиций')
  })
})
