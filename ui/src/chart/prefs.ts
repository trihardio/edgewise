// What the trader chose for the chart: chart type, indicators, the open side panel, collapsed watchlist groups.
// Saved in localStorage under terminal.chart.v1 (drawings have their own key, see drawings.ts).
import { DFP_DEFAULTS, DFP_LIMITS, type DfpOpts } from './deltaflow'
import { SMC_DEFAULTS, SMC_LIMITS, type SmcOpts } from './smc'
import { VP_DEFAULTS, VP_LIMITS, type VpOpts } from './volprofile'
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

/** Oscillators in their own pane under the price, TradingView's built-ins (chart/oscillators.ts). */
export type PaneId = 'rsi' | 'macd'
export const PANES: { id: PaneId; label: string }[] = [{ id: 'rsi', label: 'Relative Strength Index (14)' }, { id: 'macd', label: 'MACD (12, 26, 9)' }]

/** A picked candle range: the first and last bar's time (unix seconds), per symbol and timeframe. */
export interface CandleRange { from: number; to: number }
export const rangeKey = (symbol: string, tf: string) => `${symbol}|${tf}`

export type PanelId = 'watchlist' | 'plan' | 'evidence' | 'liq'
const PANELS: PanelId[] = ['watchlist', 'plan', 'evidence', 'liq']

export interface Prefs {
  type: ChartType
  volume: boolean
  indicators: string[]
  dfp: DfpOpts // the Delta Flow Profile (deltaflow.ts)
  vp: VpOpts // Volume Profile / Fixed Range (volprofile.ts)
  smc: SmcOpts // Smart Money Concepts after LuxAlgo (smc.ts)
  panes: PaneId[]
  ranges: Record<string, CandleRange> // rangeKey -> the candles the profiles count
  panel: PanelId | null
  collapsed: string[] // watchlist group labels
}

const KEY = 'terminal.chart.v1'
const defaults: Prefs = { type: 'candles', volume: true, indicators: ['ema50', 'ema200'], dfp: DFP_DEFAULTS, vp: VP_DEFAULTS, smc: SMC_DEFAULTS, panes: [], ranges: {}, panel: 'watchlist', collapsed: [] }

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

export function cleanVp(v: unknown): VpOpts {
  const r = (v && typeof v === 'object' ? v : {}) as Partial<Record<keyof VpOpts, unknown>>
  const n = (k: keyof typeof VP_LIMITS) => (isNum(r[k]) ? Math.min(VP_LIMITS[k][1], Math.max(VP_LIMITS[k][0], Math.round(r[k] as number))) : VP_DEFAULTS[k])
  return { on: r.on === true, pocLabel: r.pocLabel !== false, bars: n('bars'), rows: n('rows'), va: n('va'), pocWidth: n('pocWidth'), width: n('width'), colors: VP_DEFAULTS.colors }
}

/** The choices of each Smart Money Concepts select, LuxAlgo's labels. */
export const SMC_OPTIONS: Partial<Record<keyof SmcOpts, readonly string[]>> = {
  mode: ['Historical', 'Present'], style: ['Colored', 'Monochrome'],
  internalBull: ['All', 'BOS', 'CHoCH'], internalBear: ['All', 'BOS', 'CHoCH'], swingBull: ['All', 'BOS', 'CHoCH'], swingBear: ['All', 'BOS', 'CHoCH'],
  internalLabel: ['tiny', 'small', 'normal'], swingLabel: ['tiny', 'small', 'normal'], eqLabel: ['tiny', 'small', 'normal'],
  obFilter: ['Atr', 'Cumulative Mean Range'], obMitigation: ['Close', 'High/Low'],
}

/** Each saved field kept only when it has the default's type (a listed choice, a number inside SMC_LIMITS). */
export function cleanSmc(v: unknown): SmcOpts {
  const r = (v && typeof v === 'object' ? v : {}) as Record<string, unknown>
  const out: Record<string, unknown> = { ...SMC_DEFAULTS }
  for (const [k, d] of Object.entries(SMC_DEFAULTS)) {
    const x = r[k], lim = (SMC_LIMITS as Record<string, readonly [number, number]>)[k]
    if (typeof d === 'boolean' && typeof x === 'boolean') out[k] = x
    else if (typeof d === 'number' && isNum(x)) out[k] = lim ? Math.min(lim[1], Math.max(lim[0], x)) : x
    else if (typeof d === 'string' && typeof x === 'string' && SMC_OPTIONS[k as keyof SmcOpts]?.includes(x)) out[k] = x
  }
  for (const k of ['swingLength', 'obInternalCount', 'obSwingCount', 'eqBars', 'fvgExtend']) out[k] = Math.round(out[k] as number)
  return out as unknown as SmcOpts
}

function cleanRanges(v: unknown): Record<string, CandleRange> {
  if (!v || typeof v !== 'object') return {}
  return Object.fromEntries(Object.entries(v as Record<string, unknown>).flatMap(([k, r]) => {
    const x = r as Partial<CandleRange> | null
    return x && isNum(x.from) && isNum(x.to) && x.from <= x.to ? [[k, { from: x.from, to: x.to }]] : []
  }))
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
    vp: cleanVp(raw.vp),
    smc: cleanSmc(raw.smc),
    panes: (strings(raw.panes) ?? []).filter((id): id is PaneId => PANES.some((d) => d.id === id)),
    ranges: cleanRanges(raw.ranges),
    panel: raw.panel === null ? null : PANELS.includes(raw.panel as PanelId) ? (raw.panel as PanelId) : defaults.panel,
    collapsed: strings(raw.collapsed) ?? [],
  }
}

export const prefs = createStore<Prefs>(load(), (s) => writeJson(KEY, s))

export const toggleIndicator = (id: string) =>
  prefs.set({ indicators: prefs.get().indicators.includes(id) ? prefs.get().indicators.filter((x) => x !== id) : [...prefs.get().indicators, id] })

export const setDfp = (patch: Partial<DfpOpts>) => prefs.set({ dfp: cleanDfp({ ...prefs.get().dfp, ...patch }) })

export const setVp = (patch: Partial<VpOpts>) => prefs.set({ vp: cleanVp({ ...prefs.get().vp, ...patch }) })

export const setSmc = (patch: Partial<SmcOpts>) => prefs.set({ smc: cleanSmc({ ...prefs.get().smc, ...patch }) })

export const togglePane = (id: PaneId) =>
  prefs.set({ panes: prefs.get().panes.includes(id) ? prefs.get().panes.filter((x) => x !== id) : [...prefs.get().panes, id] })

export function setRange(key: string, r: CandleRange | null) {
  const { [key]: _drop, ...rest } = prefs.get().ranges
  prefs.set({ ranges: r ? { ...rest, [key]: r } : rest })
}

export const toggleGroup = (label: string) =>
  prefs.set({ collapsed: prefs.get().collapsed.includes(label) ? prefs.get().collapsed.filter((x) => x !== label) : [...prefs.get().collapsed, label] })

/** The strip icon: open that panel, or collapse it when it is already open. */
export const togglePanel = (id: PanelId) => prefs.set({ panel: prefs.get().panel === id ? null : id })
