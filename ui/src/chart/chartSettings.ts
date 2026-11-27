// The chart settings dialog's values (TradingView's Symbol, Status line, Scales and Canvas tabs), saved under
// terminal.chartsettings.v1. A colour left '' follows the app's theme tokens. PriceChart calls applyChartSettings;
// Legend and the last-price tag read the switches.
import type { IChartApi, ISeriesApi, SeriesType } from 'lightweight-charts'
import { createStore, readJson, writeJson } from './mini'

export interface ChartSettings {
  // Symbol
  body: boolean; borders: boolean; wick: boolean
  bodyUp: string; bodyDown: string; borderUp: string; borderDown: string; wickUp: string; wickDown: string
  // Status line (the legend)
  showTitle: boolean; showOhlc: boolean; showChange: boolean; showVolume: boolean; showIndValues: boolean
  // Scales
  lastPrice: boolean; countdown: boolean
  // Canvas
  background: string; vertGrid: boolean; horzGrid: boolean; gridColor: string
}

export const SETTINGS_DEFAULTS: ChartSettings = {
  body: true, borders: true, wick: true, bodyUp: '', bodyDown: '', borderUp: '', borderDown: '', wickUp: '', wickDown: '',
  showTitle: true, showOhlc: true, showChange: true, showVolume: true, showIndValues: true,
  lastPrice: true, countdown: true,
  background: '', vertGrid: true, horzGrid: true, gridColor: '',
}

const HEX = /^#[0-9a-f]{6}$/i
export function cleanSettings(raw: unknown): ChartSettings {
  const r = (raw && typeof raw === 'object' ? raw : {}) as Record<string, unknown>
  const out = { ...SETTINGS_DEFAULTS } as Record<string, string | boolean>
  for (const [k, d] of Object.entries(SETTINGS_DEFAULTS)) {
    const v = r[k]
    if (typeof d === 'boolean' && typeof v === 'boolean') out[k] = v
    if (typeof d === 'string' && typeof v === 'string' && (v === '' || HEX.test(v))) out[k] = v
  }
  return out as unknown as ChartSettings
}

const KEY = 'terminal.chartsettings.v1'
export const chartSettings = createStore<ChartSettings>(cleanSettings(readJson(KEY)), (s) => writeJson(KEY, s))
export const setChartSettings = (patch: Partial<ChartSettings>) => chartSettings.set(cleanSettings({ ...chartSettings.get(), ...patch }))

const css = (name: string) => getComputedStyle(document.documentElement).getPropertyValue(name).trim()
const CLEAR = 'rgba(0, 0, 0, 0)'

/** The colour a setting stands for now: its own, or the theme token it defaults to. */
export function resolved(s: ChartSettings) {
  const up = css('--chart-up'), dn = css('--chart-down')
  return {
    bodyUp: s.bodyUp || up, bodyDown: s.bodyDown || dn, borderUp: s.borderUp || up, borderDown: s.borderDown || dn,
    wickUp: s.wickUp || up, wickDown: s.wickDown || dn, background: s.background || css('--chart-bg'), grid: s.gridColor || css('--chart-grid'),
  }
}

/** Applies the canvas and candle colours. Call after the main series is (re)built and whenever the settings change. */
export function applyChartSettings(chart: IChartApi, main: ISeriesApi<SeriesType> | null, s: ChartSettings = chartSettings.get()) {
  const c = resolved(s)
  chart.applyOptions({
    layout: { background: { color: c.background } },
    grid: { vertLines: { visible: s.vertGrid, color: c.grid }, horzLines: { visible: s.horzGrid, color: c.grid } },
  })
  if (!main) return
  const type = main.seriesType()
  if (type === 'Candlestick') {
    (main as ISeriesApi<'Candlestick'>).applyOptions({
      upColor: s.body ? c.bodyUp : CLEAR, downColor: s.body ? c.bodyDown : CLEAR,
      borderVisible: s.borders, borderUpColor: c.borderUp, borderDownColor: c.borderDown,
      wickVisible: s.wick, wickUpColor: c.wickUp, wickDownColor: c.wickDown,
    })
  } else if (type === 'Bar') {
    (main as ISeriesApi<'Bar'>).applyOptions({ upColor: c.bodyUp, downColor: c.bodyDown })
  }
}
