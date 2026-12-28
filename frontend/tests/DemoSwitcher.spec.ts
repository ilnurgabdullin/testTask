import { mount } from '@vue/test-utils'
import { nextTick } from 'vue'
import { describe, expect, it } from 'vitest'
import DemoSwitcher from '../src/components/DemoSwitcher.vue'
import { scenarios } from './helpers'

function mountSwitcher(current: 'matching' | 'offer_ready' = 'matching') {
  return mount(DemoSwitcher, { props: { scenarios, current }, attachTo: document.body })
}

describe('DemoSwitcher', () => {
  it('панель скрыта по умолчанию и открывается по кнопке', async () => {
    const wrapper = mountSwitcher()
    const panel = wrapper.get('#demo-panel')

    expect(panel.isVisible()).toBe(false)

    await wrapper.get('.demo__trigger').trigger('click')

    expect(panel.isVisible()).toBe(true)
    expect(wrapper.get('.demo__trigger').attributes('aria-expanded')).toBe('true')
    wrapper.unmount()
  })

  it('показывает все 6 состояний и отмечает текущее', async () => {
    const wrapper = mountSwitcher('matching')
    await wrapper.get('.demo__trigger').trigger('click')

    const options = wrapper.findAll('.demo__option')
    expect(options).toHaveLength(6)
    expect(options[0].text()).toContain('Заявка получена')
    expect(options[1].text()).toContain('Подбираем товары')
    expect(options[1].text()).toContain('по умолчанию')
    expect(options[1].classes()).toContain('demo__option--active')
    expect(options[1].attributes('aria-pressed')).toBe('true')
    expect(options[3].classes()).not.toContain('demo__option--active')
    wrapper.unmount()
  })

  it('эмитит код выбранного состояния', async () => {
    const wrapper = mountSwitcher('matching')
    await wrapper.get('.demo__trigger').trigger('click')

    await wrapper.findAll('.demo__option')[3].trigger('click')

    expect(wrapper.emitted('select')).toEqual([['offer_ready']])
    wrapper.unmount()
  })

  it('закрывается клавишей Escape', async () => {
    const wrapper = mountSwitcher()
    await wrapper.get('.demo__trigger').trigger('click')

    document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }))
    await nextTick()

    expect(wrapper.get('#demo-panel').isVisible()).toBe(false)
    wrapper.unmount()
  })
})
