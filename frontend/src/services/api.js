const API_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/$/, '')

export class ApiError extends Error {
  constructor(message, code = 'network_error', status = 0) {
    super(message)
    this.name = 'ApiError'
    this.code = code
    this.status = status
  }
}

async function request(path, options = {}) {
  const controller = new AbortController()
  const timeout = setTimeout(() => controller.abort(), options.timeout || 120000)
  try {
    const response = await fetch(`${API_URL}${path}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      signal: controller.signal,
    })
    const payload = await response.json().catch(() => ({}))
    if (!response.ok) {
      throw new ApiError(
        payload.detail || `Request failed with status ${response.status}`,
        payload.code || 'request_failed',
        response.status,
      )
    }
    return payload
  } catch (error) {
    if (error instanceof ApiError) throw error
    if (error.name === 'AbortError') {
      throw new ApiError('The request timed out. Check the backend and provider status.', 'timeout', 0)
    }
    throw new ApiError(
      'Cannot reach the MemoryCode backend. Ensure it is running and try again.',
      'network_error',
      0,
    )
  } finally {
    clearTimeout(timeout)
  }
}

export const api = {
  health: () => request('/health', { timeout: 10000 }),
  review: (payload) => request('/review', { method: 'POST', body: JSON.stringify(payload) }),
  feedback: (payload) => request('/feedback', { method: 'POST', body: JSON.stringify(payload) }),
  retainPreference: (payload) => request('/preferences', { method: 'POST', body: JSON.stringify(payload) }),
  memories: (params = {}) => {
    const query = new URLSearchParams()
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== '') query.set(key, value)
    })
    const suffix = query.toString() ? `?${query}` : ''
    return request(`/memories${suffix}`)
  },
  reviews: (params = {}) => {
    const query = new URLSearchParams(params)
    return request(`/reviews?${query}`)
  },
  stats: () => request('/stats'),
  demoCompare: (payload) => request('/demo/compare', { method: 'POST', body: JSON.stringify(payload) }),
  latestDemo: () => request('/demo/compare'),
}

export { API_URL }
