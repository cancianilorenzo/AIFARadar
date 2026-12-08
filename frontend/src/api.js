// Development talks directly to Uvicorn; the production Nginx container proxies
// same-origin /api requests to the API container.
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? (import.meta.env.DEV ? 'http://127.0.0.1:8000' : '')

async function request(path, signal) {
  let response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, { signal })
  } catch {
    throw new Error('SERVER_UNAVAILABLE')
  }
  if (!response.ok) {
    if (response.status === 404) throw new Error('NOT_FOUND')
    throw new Error('REQUEST_FAILED')
  }
  return response.json()
}

export const api = {
  activeShortages: (search, signal) => request(`/api/v1/shortages/active?search=${encodeURIComponent(search)}&page_size=30`, signal),
  drugHistory: (aic, signal) => request(`/api/v1/shortages/history/${encodeURIComponent(aic)}`, signal),
  analytics: (signal) => request('/api/v1/analytics/overview', signal),
}
