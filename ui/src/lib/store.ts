// App state shared across views: which view, which symbol, the plan drafts. Saved in localStorage.
import { useSyncExternalStore } from 'react'
import type { Market, ScanKind, ScreenerGroup, Side } from '../api'

export type View = 'hub' | 'world' | 'home' | 'chart' | 'heatmap' | 'screener' | 'brief' | 'news' | 'insider' | 'tests' | 'plan' | 'desk' | 'atlas'
export const VIEWS: View[] = ['hub', 'world', 'home', 'chart', 'heatmap', 'screener', 'brief', 'news', 'insider', 'tests', 'plan', 'desk', 'atlas']

export type BriefPage = 'brief' | 'crypto' | 'week' | 'stock' | 'coin'

/** A trade plan as typed. Numbers stay strings until they are sent to /api/plan. */
export interface PlanDraft {
  side: Side
  entry: string
  stop: string
  targets: string[]
  thesis: string
  invalidation: string
  against: string // the strongest case against the trade
  confluence: string // 0 to 10
}

export const EMPTY_PLAN: PlanDraft = {
  side: 'long', entry: '', stop: '', targets: [''], thesis: '', invalidation: '', against: '', confluence: '',
}

/** A setup picked in the notification bell: the scan popup opens on it (not saved). */
export interface ScanFocus {
  market: ScreenerGroup
  kind: ScanKind
  symbol: string
  spec: string
  side: Side
  tf: string
  plan: { entry: number | null; stop: number | null; targets: number[] }
}

export interface State {
  view: View
  symbol: string
  tf: string
  searchOpen: boolean
  searchReplace: string | null // the symbol the search is choosing a replacement for (the row's pencil)
  searchAdd: boolean // the search was opened from a watchlist "+": Enter adds the symbol instead of only opening it
  shortcutsOpen: boolean
  plans: Record<string, PlanDraft> // by symbol
  equity: Record<Market, string> // account equity per market, in that market's currency
  strategy: string | null // path of the strategy picked for backtests
  backtestId: string | null // result open in the Tests view
  extraSymbols: string[] // symbols added to the watchlist from the app
  hiddenSymbols: string[] // symbols from config/markets.yaml that were removed from the watchlist in the app
  briefOff: string[] // drawing layers switched off on the brief's charts (levels, structure, trend, fib, patterns)
  scanOpen: boolean // the Screener popup, over any screen (⌘ J; not saved)
  scanFocus: ScanFocus | null
  scanMarket: string // the popup's last chosen market and kind (Intraday, Swing or Pumps), as labelled there; saved
  scanKind: string
  briefPage: BriefPage // the Brief's open tab, and the stock and coin last read there; saved
  briefStock: string // IDX code, like BBRI
  briefCoin: string // a symbol, like BINANCE:BTCUSDT
  explain: boolean // Explain mode: plain sentences under panel headings, and marked words with a definition (D-216); saved
  theoOpen: boolean // Pip's panel; not saved
  theoAsk: string | null // a question typed somewhere else (the hub), for Pip to answer; not saved
}

const KEY = 'terminal.v1'
// `view` is kept for this window only: a reload comes back to the same screen, a new start opens on the hub.
const VIEW_KEY = 'lemma.view'
const SAVED: (keyof State)[] = ['symbol', 'tf', 'plans', 'equity', 'strategy', 'backtestId', 'extraSymbols', 'hiddenSymbols', 'briefOff', 'scanMarket', 'scanKind',
  'briefPage', 'briefStock', 'briefCoin', 'explain']
// What two open windows of the app share while both run. The rest (symbol, tabs, choices) is what each window is looking at.
const SHARED = ['plans', 'equity', 'extraSymbols', 'hiddenSymbols', 'briefOff', 'explain'] as const

const defaults: State = {
  view: 'hub', symbol: 'BINANCE:BTCUSDT', tf: '4h', searchOpen: false, searchAdd: false, searchReplace: null, shortcutsOpen: false,
  plans: {}, equity: { idx: '', us: '', crypto: '', forex: '', commodity: '' }, strategy: null, backtestId: null, extraSymbols: [], hiddenSymbols: [], briefOff: [],
  scanOpen: false, scanFocus: null, scanMarket: 'Crypto', scanKind: 'Swing',
  briefPage: 'brief', briefStock: 'BBRI', briefCoin: 'BINANCE:BTCUSDT', explain: true, theoOpen: false, theoAsk: null,
}

const stored = (): Partial<State> => {
  try { return JSON.parse(localStorage.getItem(KEY) ?? '{}') ?? {} } catch { return {} } // blocked or damaged storage: nothing saved
}
function load(): State {
  const saved = stored()
  // `equity` is merged one level down: state saved before forex and commodities existed has no key for them, and
  // reading `equity.commodity` then broke the chart's plan panel and the Plan tab (2026-11-24)
  return { ...defaults, ...saved, equity: { ...defaults.equity, ...(saved.equity ?? {}) },
    view: defaults.view, searchOpen: false, searchAdd: false, searchReplace: null, shortcutsOpen: false, scanOpen: false, scanFocus: null }
}

/** Nothing was ever saved here and no link asked for a screen: someone's first look at the app. */
export const firstVisit = (() => { try { return localStorage.getItem(KEY) === null && !location.hash } catch { return false } })()

let state = load()
// `#home`, `#chart`, `#heatmap`, `#news`, `#tests`, `#plan`, `#desk` open straight on that view (handy for links and screenshots).
const hashView = location.hash.slice(1) as View
if (VIEWS.includes(hashView)) state = { ...state, view: hashView }
else try {
  const last = sessionStorage.getItem(VIEW_KEY) as View
  if (VIEWS.includes(last)) state = { ...state, view: last }
} catch { /* blocked storage, or the tests: the hub */ }
const listeners = new Set<() => void>()

export function setState(patch: Partial<State> | ((s: State) => Partial<State>)) {
  const was = state
  state = { ...state, ...(typeof patch === 'function' ? patch(state) : patch) }
  if (state.view !== was.view) try { sessionStorage.setItem(VIEW_KEY, state.view) } catch { /* the next reload opens the hub */ }
  try { // only what changed goes over the saved copy: another window may have saved its own changes there
    const changed = SAVED.filter((k) => state[k] !== was[k]).map((k) => [k, state[k]])
    localStorage.setItem(KEY, JSON.stringify({ ...stored(), ...Object.fromEntries(changed) }))
  } catch { /* storage unavailable: state still works for this session */ }
  listeners.forEach((l) => l())
}

// Another window saved something: take over what windows share. The optional call is for the tests: Node has no window.
globalThis.addEventListener?.('storage', (e) => {
  if (e.key !== KEY || !e.newValue) return
  const saved = load(), changed = SHARED.filter((k) => JSON.stringify(saved[k]) !== JSON.stringify(state[k]))
  if (!changed.length) return
  state = { ...state, ...Object.fromEntries(changed.map((k) => [k, saved[k]])) }
  listeners.forEach((l) => l())
})

export const getState = () => state

export const subscribe = (l: () => void) => { listeners.add(l); return () => listeners.delete(l) } // also chart/drawings.ts (undo)

/** Subscribe to one slice; the component re-renders only when that slice changes. */
export function useStore<T>(pick: (s: State) => T): T {
  return useSyncExternalStore(subscribe, () => pick(state))
}

export const planFor = (s: State, symbol: string): PlanDraft => s.plans[symbol] ?? EMPTY_PLAN

export function setPlan(symbol: string, patch: Partial<PlanDraft>) {
  setState((s) => ({ plans: { ...s.plans, [symbol]: { ...planFor(s, symbol), ...patch } } }))
}

export const clearPlan = (symbol: string) =>
  setState((s) => ({ plans: Object.fromEntries(Object.entries(s.plans).filter(([k]) => k !== symbol)) }))
