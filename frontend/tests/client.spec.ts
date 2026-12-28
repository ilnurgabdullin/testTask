import { afterEach, describe, expect, it, vi } from 'vitest'
import { ApiError, fetchOrder, fetchOrderScenarios } from '../src/api/client'
import { matchingOrder, scenarios } from './helpers'

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('API-клиент', () => {
  it('запрашивает заявку с выбранным демо-состоянием', async () => {
    const fetchMock = vi.fn().mockResolvedValue(jsonResponse(matchingOrder))
    vi.stubGlobal('fetch', fetchMock)

    const order = await fetchOrder('853933', 'matching')

    expect(order.number).toBe('853933')
    expect(fetchMock).toHaveBeenCalledWith(
      '/api/orders/853933?state=matching',
      expect.objectContaining({ headers: { Accept: 'application/json' } }),
    )
  })

  it('не добавляет state, если состояние не выбрано', async () => {
    const fetchMock = vi.fn().mockResolvedValue(jsonResponse(matchingOrder))
    vi.stubGlobal('fetch', fetchMock)

    await fetchOrder('853933', null)

    expect(fetchMock.mock.calls[0]?.[0]).toBe('/api/orders/853933')
  })

  it('загружает список демо-состояний', async () => {
    const fetchMock = vi.fn().mockResolvedValue(jsonResponse(scenarios))
    vi.stubGlobal('fetch', fetchMock)

    const list = await fetchOrderScenarios()

    expect(fetchMock.mock.calls[0]?.[0]).toBe('/api/demo/scenarios')
    expect(list.map((entry) => entry.code)).toContain('offer_ready')
  })

  it('показывает сообщение сервера при ошибке 404', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(jsonResponse({ detail: 'Заявка не найдена' }, 404)))

    const error = await fetchOrder('000000', null).catch((caught: unknown) => caught)

    expect(error).toBeInstanceOf(ApiError)
    expect((error as ApiError).message).toBe('Заявка не найдена')
    expect((error as ApiError).status).toBe(404)
  })

  it('сообщает, если сервер недоступен', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')))

    await expect(fetchOrderScenarios()).rejects.toThrow('Не удалось связаться с сервером')
  })
})
