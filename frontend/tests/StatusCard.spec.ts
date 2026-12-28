import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import StatusCard from '../src/components/StatusCard.vue'
import { clarificationOrder, completedOrder, matchingOrder, offerReadyOrder, receivedOrder, plain } from './helpers'
import type { OrderView } from '../src/types/api'

function mountCard(order: OrderView) {
  return mount(StatusCard, {
    props: {
      number: order.number,
      processing: order.processing,
      payment: order.payment,
      invoice: order.invoice,
    },
  })
}

describe('StatusCard', () => {
  it('показывает текущий статус, пройденные этапы и «что дальше»', () => {
    const wrapper = mountCard(matchingOrder)
    const text = plain(wrapper.text())

    expect(wrapper.get('h1').text()).toBe('Подбираем товары')
    expect(text).toContain('Заявка № 853933')
    expect(text).toContain('уже подобрано 9 из 10 позиций')
    expect(text).toContain('От вас ничего не требуется')
    expect(text).toContain('Что дальше')
    expect(text).not.toContain('Нужно ваше участие')

    const steps = wrapper.findAll('.stepper__item')
    expect(steps).toHaveLength(5)
    expect(steps[0].classes()).toContain('stepper__item--done')
    expect(steps[1].classes()).toContain('stepper__item--current')
    expect(steps[1].attributes('aria-current')).toBe('step')
    expect(steps[1].text()).toContain('9 из 10')
    expect(steps[2].classes()).toContain('stepper__item--upcoming')
  })

  it('показывает статус оплаты отдельно от статуса обработки', () => {
    const wrapper = mountCard(matchingOrder)

    expect(wrapper.text()).toContain('Оплата')
    expect(wrapper.text()).toContain('Не оплачен')
  })

  it('кнопка скачивания счёта — настоящая ссылка на PDF', () => {
    const wrapper = mountCard(matchingOrder)
    const link = wrapper.get('a[download]')

    expect(link.attributes('href')).toBe('/api/orders/853933/invoice')
    expect(link.attributes('download')).toBe('invoice-demo.pdf')
    expect(link.text()).toContain('Скачать счёт PDF')
  })

  it('в состоянии «Заявка получена» счёт ещё не выставлен', () => {
    const wrapper = mountCard(receivedOrder)
    const text = plain(wrapper.text())

    expect(wrapper.find('a[download]').exists()).toBe(false)
    expect(text).toContain('Счёт ещё не выставлен')
    expect(text).toContain('Счёт не выставлен')
  })

  it('в состоянии «Нужно уточнение» показывает действие и передаёт его наверх', async () => {
    const wrapper = mountCard(clarificationOrder)
    const text = plain(wrapper.text())

    expect(text).toContain('Нужно ваше участие')
    expect(text).toContain('Согласуйте замену по позиции № 10')
    expect(wrapper.findAll('.stepper__item')[1].text()).toContain('Нужно уточнение')

    const button = wrapper.get('.action-block__demo-button')
    expect(button.text()).toContain('Согласовать замену')
    await button.trigger('click')

    expect(wrapper.emitted('action')).toEqual([['approve_substitution', 'offer_ready']])
  })

  it('в состоянии «Предложение готово» действие ведёт на скачивание счёта', () => {
    const wrapper = mountCard(offerReadyOrder)

    expect(wrapper.text()).toContain('Проверьте предложение и оплатите счёт')
    expect(wrapper.findAll('a[download]').length).toBeGreaterThanOrEqual(2)
    expect(wrapper.find('.action-block__demo-button').exists()).toBe(false)
  })

  it('в завершённом состоянии все шаги пройдены, оплата отмечена', () => {
    const wrapper = mountCard(completedOrder)
    const steps = wrapper.findAll('.stepper__item')

    expect(steps.every((step) => step.classes().includes('stepper__item--done'))).toBe(true)
    expect(wrapper.find('[aria-current="step"]').exists()).toBe(false)
    expect(wrapper.get('.badge--success').text()).toContain('Оплачен')
  })
})
