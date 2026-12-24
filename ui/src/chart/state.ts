// State only the Chart screen needs: the price-scale mirror, the backtest shown as evidence,
// the search seed, the toast, and a handle the keymap uses to drive the chart.
import { useSyncExternalStore } from 'react'
import { api, fetchCached, type Backtest, type Market, type Meta } from '../api'
import { marketOf } from '../lib/format'
import { getState, setState } from '../lib/store'
import { saveFailed } from './mini'

export interface ScaleState { log: boolean; percent: boolean; invert: boolean; auto: boolean }

export interface ChartUi {
  scale: ScaleState // the right price scale, mirrored from the chart for the bottom bar's toggles
  pendingRange: { key: string; span: number | 'all' } | null // a range button waiting for its timeframe's bars to load
  evidence: Backtest | null // the saved result the evidence panel is showing
  showTrades: boolean
  searchSeed: string // the letter typed to open the search
  toast: string | null
  prompt: 'interval' | 'date' | null
  promptSeed: string
  indDialog: string | null // the indicator whose settings dialog is open (its legend line: double-click the name, or the gear) // picking a candle range for the profiles: the first bar's time once clicked
}

let ui: ChartUi = { scale: { log: false, percent: false, invert: false, auto: true }, pendingRange: null, evidence: null, showTrades: false, searchSeed: '', toast: null, prompt: null, promptSeed: '', indDialog: null }
const listeners = new Set<() => void>()
const subscribe = (l: () => void) => { listeners.add(l); return () => listeners.delete(l) }

export const getUi = () => ui
export function setUi(patch: Partial<ChartUi>) { ui = { ...ui, ...patch }; listeners.forEach((l) => l()) }
/** Pick a primitive or a stable reference, never a new object. */
export const useUi = <T,>(pick: (s: ChartUi) => T): T => useSyncExternalStore(subscribe, () => pick(ui))

let toastTimer = 0
export function toast(text: string) {
  clearTimeout(toastTimer)
  setUi({ toast: text })
  toastTimer = window.setTimeout(() => setUi({ toast: null }), 2200)
}

saveFailed.notify = () => toast('Not saved: this browser\'s storage is full. Delete an image drawing or an old layout.')

/** What the keymap can ask of the chart. Set by PriceChart while it is mounted. */
export interface ChartHandle {
  scrollBars(n: number): void
  scrollFar(dir: 1 | -1): void
  zoom(factor: number): void
  reset(): void
  toggle(what: 'invert' | 'log' | 'percent' | 'auto'): void
  showRange(span: number | 'all'): string | null // seconds back from the last bar; returns a note when the loaded bars fall short
  snapshot(): Promise<void>
  goToDate(day: string): string | null // YYYY-MM-DD in the display timezone; returns a problem or null
  bounds(): { first: number; last: number } | null
  /** the symbol on the chart, its live price and 14-bar ATR; null while its bars load */
  live(): { symbol: string; price: number; atr: number | null } | null
}
export const chartHandle: { current: ChartHandle | null } = { current: null }

// ── candles: one cache key for the chart and the prefetch ────────────────────
export const BARS = 500
export const candleKey = (symbol: string, tf: string) => `candles:${symbol}:${tf}:${BARS}`
/** Cold loads took 0.1-7.7 s (measured 2026-12-04). A request a stuck API worker never answers would keep the chart blank,
 *  since every refresh shares it (fetchCached), so the chart stops waiting here and shows the error with Try again. */
const CANDLE_WAIT_MS = 45_000
const waitLimit = () => ({ signal: AbortSignal.timeout(CANDLE_WAIT_MS) })
export const loadCandles = (symbol: string, tf: string) => api.candles(symbol, tf, BARS, undefined, waitLimit())
export const loadOlder = (symbol: string, tf: string, end: number) => api.candles(symbol, tf, BARS, end, waitLimit())

/** `older` then `newer`, dropping older bars at or after newer's first: the live window slides over the history. */
export const joinBars = <T extends { t: number }>(older: T[], newer: T[]): T[] =>
  newer.length ? [...older.filter((b) => b.t < newer[0].t), ...newer] : older

/** The bars held so far with a refreshed window on their end. After a long gap (the Mac slept) the window no longer reaches
 *  them: joining would leave a hole nothing fills, so the window starts again and older bars load by scrolling, as at first. */
export const slideBars = <T extends { t: number }>(held: T[], live: T[]): T[] =>
  held.length && live.length && held[held.length - 1].t < live[0].t ? live : joinBars(held, live)

const prefetched = new Map<string, number>()
export function prefetchCandles(symbol: string, tf: string) {
  const key = candleKey(symbol, tf)
  if (Date.now() - (prefetched.get(key) ?? 0) < 30_000) return // the chart refreshes every 30 s anyway
  prefetched.set(key, Date.now())
  fetchCached(key, () => loadCandles(symbol, tf)).catch(() => prefetched.delete(key))
}

// ── the watchlist, in display order ──────────────────────────────────────────
const GROUPS: { market: Market; label: string }[] = [
  { market: 'idx', label: 'IDX' }, { market: 'us', label: 'US' }, { market: 'crypto', label: 'Crypto' },
  { market: 'forex', label: 'Forex' }, { market: 'commodity', label: 'Commodities' },
]

export interface WatchGroup { label: string; rows: { symbol: string; removable: boolean }[] }

export function watchGroups(meta: Meta, extras: string[], hidden: string[] = getState().hiddenSymbols): WatchGroup[] {
  const base = meta.watchlist.map((w) => w.symbol)
  const all = [...base, ...extras.filter((s) => !base.includes(s))].filter((s) => !hidden.includes(s))
  return GROUPS.map(({ market, label }) => ({
    label,
    rows: all.filter((s) => marketOf(s) === market).map((s) => ({ symbol: s, removable: true })), // every row can be removed: a listed one is hidden, an added one is dropped
  })).filter((g) => g.rows.length)
}

export const watchOrder = (meta: Meta, extras: string[], hidden: string[] = getState().hiddenSymbols) => watchGroups(meta, extras, hidden).flatMap((g) => g.rows.map((r) => r.symbol))

// Where a symbol trades, from its prefix. The API has no company names.
const VENUES: Record<string, string> = {
  IDX: 'IDX Jakarta', BINANCE: 'Binance', BYBIT: 'Bybit', OKX: 'OKX', COINBASE: 'Coinbase', KRAKEN: 'Kraken',
  NASDAQ: 'Nasdaq', NYSE: 'NYSE', AMEX: 'NYSE American', US: 'US listed', SYNTH: 'Synthetic data', DEX: 'DEX',
  FX: 'Forex', TVC: 'Index', COMEX: 'COMEX futures', NYMEX: 'NYMEX futures', CBOT: 'CBOT futures', ICEUS: 'ICE US futures', CME: 'CME futures',
}
export function venueOf(symbol: string, meta: Meta): string {
  const prefix = symbol.split(':')[0].toUpperCase()
  if (symbol.toUpperCase() === 'IDX:COMPOSITE') return 'IHSG · IDX Composite index'
  let venue = VENUES[prefix] ?? meta.markets[marketOf(symbol)]?.name ?? prefix
  if (/1!$/.test(symbol)) venue += ', front month' // TradingView's continuous contract
  return symbol.toUpperCase().endsWith('.P') ? `${venue} perpetual` : venue // TradingView's .P: a USDT perpetual
}

export const PREFIXES = ['IDX', 'US', 'NASDAQ', 'NYSE', 'AMEX', 'BINANCE', 'BYBIT', 'OKX', 'COINBASE', 'KRAKEN', 'SYNTH', 'DEX', 'FX', 'TVC', 'COMEX', 'NYMEX', 'CBOT', 'ICEUS', 'CME']

export const inWatchlist = (symbol: string, meta: Meta, extras: string[], hidden: string[] = getState().hiddenSymbols) =>
  !hidden.includes(symbol) && (meta.watchlist.some((w) => w.symbol === symbol) || extras.includes(symbol))

/** Adds the symbol to store.extraSymbols (or brings back a listed one that was removed); false when it was already there. */
export function addSymbol(symbol: string, meta: Meta): boolean {
  if (getState().hiddenSymbols.includes(symbol)) { setState((s) => ({ hiddenSymbols: s.hiddenSymbols.filter((x) => x !== symbol) })); return true }
  if (inWatchlist(symbol, meta, getState().extraSymbols)) return false
  setState((s) => ({ extraSymbols: [...s.extraSymbols, symbol] }))
  return true
}

/** Takes a symbol off the watchlist: an added one is dropped, one from config/markets.yaml is hidden (adding it again brings it back). */
export function removeSymbol(symbol: string, meta: Meta) {
  setState((s) => ({
    extraSymbols: s.extraSymbols.filter((x) => x !== symbol),
    hiddenSymbols: meta.watchlist.some((w) => w.symbol === symbol) && !s.hiddenSymbols.includes(symbol) ? [...s.hiddenSymbols, symbol] : s.hiddenSymbols,
  }))
}

/** Swaps one symbol for another; the new one joins the end of its market's group. */
export function replaceSymbol(old: string, next: string, meta: Meta): boolean {
  removeSymbol(old, meta)
  return addSymbol(next, meta)
}
