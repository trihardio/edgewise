// "Open the chart" from the Screener: the symbol (on its strategy's timeframe when there is one) with every technical
// layer the chart has switched on (Rassam, 2026-11-28: "add all technical analysis"): the structure map (trend lines,
// S/R zones, fib, patterns, divergences), Smart Money Concepts in full (BOS / CHoCH, swing points, strong / weak highs and
// lows, equal highs and lows = liquidity, internal and swing order blocks, fair value gaps, premium / discount zones),
// every moving average, RSI and MACD, volume, the volume profile and the delta flow profile. Each one stays in the legend
// to hide or remove. A scan setup also becomes the plan's long/short box, and the Paper panel opens on it.
import type { Side } from '../api'
import { setPlan, setState } from '../lib/store'
import { clearPlanLevels } from './drawings'
import { INDICATORS, PANES, prefs, setDfp, setSmc, setVp } from './prefs'
import { chartHandle, getUi } from './state'

export interface SetupPlan { side: Side; entry: number; stop: number; targets: number[] }

export function openSetup(symbol: string, opts: { tf?: string; plan?: SetupPlan } = {}) {
  const p = prefs.get()
  prefs.set({
    structure: true, volume: true, hidden: [], indAllOff: false,
    indicators: [...p.indicators, ...INDICATORS.map((d) => d.id).filter((id) => !p.indicators.includes(id))],
    panes: [...p.panes, ...PANES.map((d) => d.id).filter((id) => !p.panes.includes(id))],
    indOff: {}, // "shown on these timeframes" limits would hide a layer on the setup's timeframe
    ...(opts.plan ? { panel: 'paper' as const } : {}),
  })
  setSmc({ on: true, internal: true, swing: true, swingPoints: true, strongWeak: true, obInternal: true, obSwing: true, eq: true, fvg: true, zones: true })
  setVp({ on: true })
  setDfp({ on: true })
  if (opts.plan) {
    clearPlanLevels(symbol) // a box saved at an old place would sit off screen; the new one starts at the last candle
    setPlan(symbol, { side: opts.plan.side, entry: String(opts.plan.entry), stop: String(opts.plan.stop), targets: opts.plan.targets.map(String) })
  }
  setState({ symbol, view: 'chart', ...(opts.tf ? { tf: opts.tf } : {}) })
  if (!getUi().scale.auto) chartHandle.current?.toggle('auto') // a chart already open keeps a hand-set zoom: fit the setup
}
