// A tiny external store (same shape as lib/store.ts) plus guarded localStorage access.
// Private windows and blocked storage throw, so every read and write goes through try/catch.
import { useSyncExternalStore } from 'react'

export function createStore<T extends object>(init: T, persist?: (s: T) => void) {
  let s = init
  const listeners = new Set<() => void>()
  const subscribe = (l: () => void) => { listeners.add(l); return () => { listeners.delete(l) } }
  return {
    get: () => s,
    set(patch: Partial<T>) {
      s = { ...s, ...patch }
      persist?.(s)
      listeners.forEach((l) => l())
    },
    subscribe,
    /** Pick a primitive or a stable reference, never a new object. */
    use: <R,>(pick: (s: T) => R): R => useSyncExternalStore(subscribe, () => pick(s)),
  }
}

export const newId = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7)

export function readJson(key: string): unknown {
  try {
    const raw = localStorage.getItem(key)
    return raw ? JSON.parse(raw) : null
  } catch {
    return null
  }
}

export function writeJson(key: string, value: unknown) {
  try { localStorage.setItem(key, JSON.stringify(value)) } catch { /* storage unavailable: it still works this session */ }
}

export const isNum = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v)
