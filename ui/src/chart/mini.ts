// A tiny external store (same shape as lib/store.ts) plus guarded localStorage access.
// Private windows and blocked storage throw, so every read and write goes through try/catch.
import { useSyncExternalStore } from 'react'

/** A part of a store kept in localStorage. `read`: that part as another window has just saved it, cleaned as on load. */
export interface Saved<T> { key: string; pick: (s: T) => unknown; read?: () => Partial<T> }

export function createStore<T extends object>(init: T, ...saved: Saved<T>[]) {
  let s = init
  const last = saved.map((p) => JSON.stringify(p.pick(s)))
  const listeners = new Set<() => void>()
  const subscribe = (l: () => void) => { listeners.add(l); return () => { listeners.delete(l) } }
  // Another window saved a change: take it in, or this window's next save would put its older copy back.
  // The optional call is for the tests: Node has no window.
  saved.forEach((p, i) => p.read && globalThis.addEventListener?.('storage', (e) => {
    if (e.key !== p.key || !e.newValue) return
    s = { ...s, ...p.read!() }
    last[i] = JSON.stringify(p.pick(s))
    listeners.forEach((l) => l())
  }))
  return {
    get: () => s,
    set(patch: Partial<T>) {
      s = { ...s, ...patch }
      saved.forEach((p, i) => { // only what changed: a hover or an open menu must not write this window's copy over another's
        const now = JSON.stringify(p.pick(s))
        if (now !== last[i]) { last[i] = now; write(p.key, now) }
      })
      listeners.forEach((l) => l())
    },
    subscribe,
    /** Pick a primitive or a stable reference, never a new object. */
    use: <R,>(pick: (s: T) => R): R => useSyncExternalStore(subscribe, () => pick(s)),
  }
}

/** A value as text whatever the order of its keys: a drawing made here and the same one read back list them differently. */
const flat = (v: unknown) => JSON.stringify(v, (_, x) => (x && typeof x === 'object' && !Array.isArray(x) ? Object.fromEntries(Object.entries(x).sort(([p], [q]) => (p < q ? -1 : 1))) : x))
/** `snap` with every symbol that differs between `was` and `now` as it is in `now`: an undo step after another window's change. */
export function takeIn<S extends object>(snap: S, was: S, now: S, fields: readonly (keyof S)[]): S {
  const out = { ...snap }
  for (const f of fields) {
    const a = was[f] as Record<string, unknown>, b = now[f] as Record<string, unknown>, c = { ...snap[f] } as Record<string, unknown>
    for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) {
      if (flat(a[k]) === flat(b[k])) continue
      if (k in b) c[k] = b[k]; else delete c[k]
    }
    out[f] = c as S[keyof S]
  }
  return out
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

/** state.ts makes this a toast: with the storage full, nothing drawn from then on is kept. */
export const saveFailed = { notify: () => {} }
function write(key: string, text: string) {
  try { localStorage.setItem(key, text) } catch (e) { // storage unavailable: it still works this session
    if (e instanceof DOMException && e.name === 'QuotaExceededError') saveFailed.notify()
  }
}
export const writeJson = (key: string, value: unknown) => write(key, JSON.stringify(value))

export const isNum = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v)
