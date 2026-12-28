import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import App from '../src/App.vue'
import { clarificationOrder, matchingOrder, offerReadyOrder, plain, receivedOrder, scenarios } from './helpers'
import type { OrderView } from '../src/types/api'

const ordersByScenario: Record<string, OrderView> = {
  received: receivedOrder,
  matching: matchingOrder,
  clarification: clarificationOrder,
  offer_ready: offerReadyOrder,
}

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })
}

function stubApi() {
  const fetchMock = vi.fn(async (input: RequestInfo | URL) => {
    const url = String(input)
    if (url === '/api/demo/scenarios') return jsonResponse(scenarios)
    const match = /^\/api\/orders\/853933\?state=([a-z_]+)$/.exec(url)
    if (match && ordersByScenario[match[1]]) return jsonResponse(ordersByScenario[match[1]])
    return jsonResponse({ detail: 'Заявка не найдена' }, 404)
  })
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

beforeEach(() => {
  window.history.replaceState(null, '', '/')
})

afterEach(() => {
  vi.unstubAllGlobals()
  window.history.replaceState(null, '', '/')
})

describe('App', () => {
  it('загружает заявку и показывает базовое состояние с итогом 131 786 ₽', async () => {
    const fetchMock = stubApi()
    const wrapper = mount(App)
    await flushPromises()

    const text = plain(wrapper.text())
    expect(text).toContain('Подбираем товары')
    expect(text).toContain('131 786 ₽')
    expect(text).toContain('Скачать счёт PDF')
    expect(text).toContain('ООО Учебный покупатель')
    expect(text).toContain('Пока не подобрано')
    expect(fetchMock.mock.calls.map((call) => call[0])).toEqual([
      '/api/demo/scenarios',
      '/api/orders/853933?state=matching',
    ])
    wrapper.unmount()
  })

  it('открывает состояние из адреса ?state=clarification', async () => {
    window.history.replaceState(null, '', '/?state=clarification')
    stubApi()
    const wrapper = mount(App)
    await flushPromises()

    const text = plain(wrapper.text())
    expect(text).toContain('Нужно ваше уточнение')
    expect(text).toContain('Согласовать замену')
    wrapper.unmount()
  })

  it('неизвестное состояние в адресе игнорируется — показывается базовое', async () => {
    window.history.replaceState(null, '', '/?state=unknown')
    stubApi()
    const wrapper = mount(App)
    await flushPromises()

    expect(plain(wrapper.text())).toContain('Подбираем товары')
    wrapper.unmount()
  })

  it('переключение через демо-панель обновляет адрес, запрос и содержимое', async () => {
    const fetchMock = stubApi()
    const wrapper = mount(App)
    await flushPromises()

    await wrapper.get('.demo__trigger').trigger('click')
    const option = wrapper.findAll('.demo__option').find((item) => item.text().includes('Предложение готово'))
    expect(option).toBeTruthy()
    await option!.trigger('click')
    await flushPromises()

    expect(window.location.search).toBe('?state=offer_ready')
    expect(fetchMock.mock.calls.at(-1)?.[0]).toBe('/api/orders/853933?state=offer_ready')
    const text = plain(wrapper.text())
    expect(text).toContain('Предложение готово')
    expect(text).toContain('136 746 ₽')
    expect(text).toContain('Проверьте предложение и оплатите счёт')
    wrapper.unmount()
  })

  it('кнопка «Согласовать замену» переводит демо в состояние «Предложение готово»', async () => {
    window.history.replaceState(null, '', '/?state=clarification')
    stubApi()
    const wrapper = mount(App)
    await flushPromises()

    await wrapper.get('.action-block__demo-button').trigger('click')
    await flushPromises()

    expect(window.location.search).toBe('?state=offer_ready')
    const text = plain(wrapper.text())
    expect(text).toContain('Предложение готово')
    expect(text).toContain('Замена согласована (демо)')
    wrapper.unmount()
  })

  it('при ошибке загрузки показывает экран ошибки, а «Попробовать снова» перезагружает заявку', async () => {
    stubApi()
    const realFetch = globalThis.fetch
    const failingFetch = vi.fn().mockRejectedValue(new TypeError('Failed to fetch'))
    vi.stubGlobal('fetch', failingFetch)

    const wrapper = mount(App)
    await flushPromises()

    expect(plain(wrapper.text())).toContain('Не удалось загрузить заявку')
    expect(plain(wrapper.text())).toContain('Не удалось связаться с сервером')

    vi.stubGlobal('fetch', realFetch)
    await wrapper.get('.error button').trigger('click')
    await flushPromises()

    expect(plain(wrapper.text())).toContain('Подбираем товары')
    wrapper.unmount()
  })
})
