/**
 * Svelte-Store für globalen App-Zustand
 */
import { writable } from 'svelte/store'

// Authentifizierungs-Status
export const isAuthenticated = writable(false)
export const currentUser = writable(null)

// Aktuelle Seite: 'home' | 'create' | 'detail' | 'settings'
export const currentPage = writable('home')

// ID des aktuell geöffneten Ziels
export const selectedGoalId = writable(null)

// Alle geladenen Ziele
export const goals = writable([])

// Hilfsfunktion: Navigieren
export function navigate(page, goalId = null) {
  selectedGoalId.set(goalId)
  currentPage.set(page)
  window.scrollTo(0, 0)
}
