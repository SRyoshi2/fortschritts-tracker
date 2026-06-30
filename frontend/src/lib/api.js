/**
 * API-Client – alle Anfragen an das FastAPI-Backend
 */
import { isAuthenticated } from './store.js'

const BASE = '/api'

async function request(method, path, body) {
  const opts = {
    method,
    headers: { 'Content-Type': 'application/json' },
    credentials: 'same-origin', // Session-Cookie mitsenden
  }
  if (body !== undefined) opts.body = JSON.stringify(body)

  const res = await fetch(`${BASE}${path}`, opts)

  // Bei 401: Benutzer ausloggen und zur Login-Seite weiterleiten
  if (res.status === 401 && path !== '/auth/login' && path !== '/auth/me') {
    isAuthenticated.set(false)
    throw new Error('Sitzung abgelaufen.')
  }

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Unbekannter Fehler' }))
    throw new Error(err.detail || `HTTP ${res.status}`)
  }
  if (res.status === 204) return null
  return res.json()
}

// ── Auth ───────────────────────────────────────────────────────────────────────
export const api = {
  auth: {
    login: (username, password) => request('POST', '/auth/login', { username, password }),
    logout: () => request('POST', '/auth/logout'),
    me: () => request('GET', '/auth/me'),
  },

  // ── Ziele ──────────────────────────────────────────────────────────────────
  goals: {
    list: () => request('GET', '/goals/'),
    get: (id) => request('GET', `/goals/${id}`),
    create: (data) => request('POST', '/goals/', data),
    update: (id, data) => request('PATCH', `/goals/${id}`, data),
    delete: (id) => request('DELETE', `/goals/${id}`),
    progress: (id) => request('GET', `/goals/${id}/progress`),
  },
  items: {
    add: (goalId, data) => request('POST', `/goals/${goalId}/items`, data),
    update: (goalId, itemId, data) => request('PATCH', `/goals/${goalId}/items/${itemId}`, data),
    delete: (goalId, itemId) => request('DELETE', `/goals/${goalId}/items/${itemId}`),
  },
  entries: {
    add: (goalId, data) => request('POST', `/goals/${goalId}/entries`, data),
    delete: (goalId, entryId) => request('DELETE', `/goals/${goalId}/entries/${entryId}`),
  },
  settings: {
    getSmtp: () => request('GET', '/settings/smtp'),
    updateSmtp: (data) => request('PUT', '/settings/smtp', data),
  },
}
