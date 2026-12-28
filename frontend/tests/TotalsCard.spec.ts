import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import TotalsCard from '../src/components/TotalsCard.vue'
import { matchingOrder, offerReadyOrder, plain, receivedOrder, shippingOrder } from './helpers'
import type { OrderView } from '../src/types/api'

function mountTotals(order: OrderView) {
  return mount(TotalsCard, {
    props: { totals: order.totals, payment: order.payment, invoice: order.invoice },
  })
}

describe('TotalsCard', () => {
  it('показывает 131 786 ₽ и объясняет, что итог предварительный', () => {
    const wrapper = mountTotals(matchingOrder)
    const text = plain(wrapper.text())

    expect(text).toContain('Итог по подобранным позициям')
    expect(text).toContain('131 786 ₽')
    expect(text).toContain('Подобрано 9 из 10 позиций')
    expect(wrapper.get('[role="progressbar"]').attributes('aria-valuenow')).toBe('90')
    expect(text).toContain('Позиция № 10 (4 шт.) пока без цены')
    expect(text).toContain('может измениться')
  })

  it('счёт и оплата показаны отдельным блоком, кнопка скачивания ведёт на PDF', () => {
    const wrapper = mountTotals(matchingOrder)
    const text = plain(wrapper.text())

    expect(text).toContain('Счёт и оплата')
    expect(wrapper.get('.badge--warning').text()).toBe('Не оплачен')
    expect(text).toContain('Счёт № DEMO-853933')
    expect(text).toContain('Учебный счёт. Не для реальных платежей.')

    const link = wrapper.get('a[download]')
    expect(link.attributes('href')).toBe('/api/orders/853933/invoice')
    expect(link.attributes('download')).toBe('invoice-demo.pdf')
  })

  it('в состоянии «Предложение готово» итог окончательный и включает все позиции', () => {
    const wrapper = mountTotals(offerReadyOrder)
    const text = plain(wrapper.text())

    expect(text).toContain('Итог заявки')
    expect(text).toContain('136 746 ₽')
    expect(text).toContain('Итог окончательный: все 10 позиций подобраны')
    expect(text).not.toContain('может измениться')
    expect(wrapper.get('[role="progressbar"]').attributes('aria-valuenow')).toBe('100')
  })

  it('в состоянии «Заявка получена» стоимость ещё не рассчитана и счёта нет', () => {
    const wrapper = mountTotals(receivedOrder)
    const text = plain(wrapper.text())

    expect(text).toContain('Пока не рассчитан')
    expect(text).not.toContain('₽')
    expect(wrapper.find('a[download]').exists()).toBe(false)
    expect(wrapper.get('.badge--neutral').text()).toBe('Счёт не выставлен')
    expect(text).toContain('Счёт появится после того, как мы подберём товары.')
  })

  it('в оплаченном состоянии показывает «Оплачен»', () => {
    const wrapper = mountTotals(shippingOrder)

    expect(wrapper.get('.badge--success').text()).toBe('Оплачен')
    expect(wrapper.text()).not.toContain('Не оплачен')
  })
})
