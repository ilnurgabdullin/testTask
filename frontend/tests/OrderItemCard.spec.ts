import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import OrderItemCard from '../src/components/OrderItemCard.vue'
import OrderItemsSection from '../src/components/OrderItemsSection.vue'
import { matchingOrder, plain } from './helpers'

const matchedItem = matchingOrder.items[0]
const pendingItem = matchingOrder.items[9]

describe('OrderItemCard', () => {
  it('для подобранной позиции показывает позицию клиента, предложение, цены и срок', () => {
    const wrapper = mount(OrderItemCard, { props: { item: matchedItem } })
    const text = plain(wrapper.text())

    expect(text).toContain('№ 1')
    expect(wrapper.get('.badge--success').text()).toBe('Подобрано')
    expect(text).toContain('Ваша позиция')
    expect(text).toContain('Труба НПВХ для наружной канализации SN4 Ду110, 3 м')
    expect(text).toContain('Предложение поставщика')
    expect(text).toContain('арт. DEMO-001')
    expect(text).toContain('Труба ПВХ Sinikon DN110×3,2 SN4, 3000 мм')
    expect(text).toContain('8 шт.')
    expect(text).toContain('Цена за ед.')
    expect(text).toContain('2 038 ₽')
    expect(text).toContain('Сумма по позиции')
    expect(text).toContain('16 304 ₽')
    expect(text).toContain('2-3 рабочих дня после оплаты')
  })

  it('неподобранная позиция не выглядит бесплатной или ошибочной', () => {
    const wrapper = mount(OrderItemCard, { props: { item: pendingItem } })
    const text = plain(wrapper.text())

    expect(text).toContain('№ 10')
    expect(wrapper.get('.badge--warning').text()).toBe('Пока не подобрано')
    expect(wrapper.find('.badge--success').exists()).toBe(false)
    expect(text).toContain('Тройник DN160/110 45°')
    expect(text).toContain('4 шт.')
    expect(text).toContain('Ещё подбираем товар у поставщика')
    expect(text).toContain('Стоимость не рассчитана: позиция пока не входит в итог')
    expect(text).not.toContain('₽')
    expect(text).not.toMatch(/бесплат/i)
    expect(wrapper.find('dl').exists()).toBe(false)
  })
})

describe('OrderItemsSection', () => {
  it('показывает все 10 позиций и сводку по подобранным', () => {
    const wrapper = mount(OrderItemsSection, {
      props: { items: matchingOrder.items, totals: matchingOrder.totals },
    })

    expect(wrapper.findAll('article')).toHaveLength(10)
    const text = plain(wrapper.text())
    expect(text).toContain('Товарные позиции')
    expect(text).toContain('Подобрано 9 из 10 позиций')
    expect(wrapper.get('.badge--warning').text()).toBe('1 позиция без цены')
  })
})
