// What the trader chose for the chart: chart type, indicators, the open side panel, collapsed watchlist groups.
// Saved in localStorage under terminal.chart.v1 (drawings have their own key, see drawings.ts).
import { DFP_DEFAULTS, DFP_LIMITS, type DfpOpts } from './deltaflow'
import { createStore, isNum, readJson, writeJson } from './mini'

export type ChartType = 'candles' | 'bars' | 'line' | 'area' | 'baseline'
export const CHART_TYPES: { id: ChartType; label: string }[] = [
  { id: 'candles', label: 'Candles' }, { id: 'bars', label: 'Bars' }, { id: 'line', label: 'Line' },
  { id: 'area', label: 'Area' }, { id: 'baseline', label: 'Baseline' },
]

/** Indicators computed in the browser from the loaded closes. `color` is a token name. */
export interface IndicatorDef { id: string; label: string; kind: 'ema' | 'sma'; n: number; color: string }
export const INDICATORS: IndicatorDef[] = [
  { id: 'ema50', label: 'EMA 50', kind: 'ema', n: 50, color: '--ind-1' },
  { id: 'ema200', label: 'EMA 200', kind: 'ema', n: 200, color: '--ind-2' },
  { id: 'sma20', label: 'SMA 20', kind: 'sma', n: 20, color: '--ind-3' },
  { id: 'sma50', label: 'SMA 50', kind: 'sma', n: 50, color: '--ind-4' },
]

export type PanelId = 'watchlist' | 'plan' | 'evidence' | 'liq'
const PANELS: PanelId[] = ['watchlist', 'plan', 'evidence', 'liq']

export interface Prefs {
  type: ChartType
  volume: boolean
  indicators: string[]
  dfp: DfpOpts // the Delta Flow Profile (deltaflow.ts)
  panel: PanelId | null
  collapsed: string[] // watchlist group labels
}

const KEY = 'terminal.chart.v1'
const defaults: Prefs = { type: 'candles', volume: true, indicators: ['ema50', 'ema200'], dfp: DFP_DEFAULTS, panel: 'watchlist', collapsed: [] }

/** Saved or typed settings made safe: unknown values fall back to the default, numbers are rounded into their limits. */
export function cleanDfp(v: unknown): DfpOpts {
  const r = (v && typeof v === 'object' ? v : {}) as Partial<Record<keyof DfpOpts, unknown>>
  const n = (k: keyof typeof DFP_LIMITS) => (isNum(r[k]) ? Math.min(DFP_LIMITS[k][1], Math.max(DFP_LIMITS[k][0], Math.round(r[k] as number))) : DFP_DEFAULTS[k])
  return {
    on: r.on === true, money: r.money !== false, delta: r.delta === true,
    polarity: r.polarity === 'pressure' ? 'pressure' : 'bar',
    level: r.level === 'off' || r.level === 'final' ? r.level : 'developing',
    lookback: n('lookback'), rows: n('rows'), width: n('width'),
  }
}

function load(): Prefs {
  const raw = readJson(KEY) as Partial<Prefs> | null
  if (!raw || typeof raw !== 'object') return defaults
  const strings = (v: unknown) => (Array.isArray(v) ? v.filter((x): x is string => typeof x === 'string') : null)
  return {
    type: CHART_TYPES.some((t) => t.id === raw.type) ? raw.type! : defaults.type,
    volume: typeof raw.volume === 'boolean' ? raw.volume : defaults.volume,
    indicators: (strings(raw.indicators) ?? defaults.indicators).filter((id) => INDICATORS.some((d) => d.id === id)),
    dfp: cleanDfp(raw.dfp),
    panel: raw.panel === null ? null : PANELS.includes(raw.panel as PanelId) ? (raw.panel as PanelId) : defaults.panel,
    collapsed: strings(raw.collapsed) ?? [],
  }
}

export const prefs = createStore<Prefs>(load(), (s) => writeJson(KEY, s))

export const toggleIndicator = (id: string) =>
  prefs.set({ indicators: prefs.get().indicators.includes(id) ? prefs.get().indicators.filter((x) => x !== id) : [...prefs.get().indicators, id] })

export const setDfp = (patch: Partial<DfpOpts>) => prefs.set({ dfp: cleanDfp({ ...prefs.get().dfp, ...patch }) })

export const toggleGroup = (label: string) =>
  prefs.set({ collapsed: prefs.get().collapsed.includes(label) ? prefs.get().collapsed.filter((x) => x !== label) : [...prefs.get().collapsed, label] })

/** The strip icon: open that panel, or collapse it when it is already open. */
export const togglePanel = (id: PanelId) => prefs.set({ panel: prefs.get().panel === id ? null : id })
