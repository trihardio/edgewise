// Delta Flow Profile: a money-flow profile by price row over the last N bars, with the buying / selling split per row
// and the row where most money changed hands. Edgewise's own version of the idea behind the LuxAlgo indicator in
// Rassam's TradingView favourites (vault: Delta Flow Profile); none of its code is used.
// Buying and selling are ESTIMATED from each candle (free OHLCV has no trade side): see `buyShare`.
import type {
  IChartApi, IPrimitivePaneRenderer, IPrimitivePaneView, ISeriesApi, ISeriesPrimitive, Logical, SeriesAttachedParameter,
  SeriesType, Time,
} from 'lightweight-charts'
import type { Candle } from '../api'

export type Polarity = 'bar' | 'pressure'
export type Level = 'off' | 'developing' | 'final'
export interface DfpOpts {
  on: boolean
  money: boolean      // the grey money-flow bars
  delta: boolean      // the green / red net bar inside each row
  polarity: Polarity
  level: Level        // the line at the heaviest row: as it moved bar by bar, or where it ended
  lookback: number    // bars, counted back from the last loaded bar
  rows: number
  width: number       // % of the chart pane
}
// The defaults are the settings in Rassam's screenshot of 2026-11-26.
export const DFP_DEFAULTS: DfpOpts = { on: false, money: true, delta: false, polarity: 'bar', level: 'developing', lookback: 300, rows: 125, width: 17 }
export const DFP_LIMITS = { lookback: [10, 2000], rows: [10, 400], width: [5, 60] } as const

/** Share of a bar's money flow counted as buying, 0 to 1. `bar`: all of it when the bar closed at or above its open,
 * none otherwise. `pressure`: where the close sits in the bar's range (close at the high = all buying). */
export function buyShare(b: Candle, p: Polarity): number {
  if (p === 'bar') return b.c >= b.o ? 1 : 0
  return b.h > b.l ? (b.c - b.l) / (b.h - b.l) : 0.5
}

export interface Profile {
  from: number          // index of the first bar in the window
  lo: number            // bottom of row 0
  step: number          // row height in price
  buy: Float64Array     // money flow (volume x typical price) counted as buying, per row
  sell: Float64Array
  maxTotal: number      // the heaviest row's buy + sell
  poc: number           // index of that row
  dev: number[]         // per bar of the window: mid price of the heaviest row so far (NaN before any volume)
}

/** Bar indices (inclusive) of a picked range given as the first and last bar's time; null when no loaded bar is inside. */
export function spanOf(candles: Candle[], range: { from: number; to: number }): { from: number; to: number } | null {
  let a = 0, b = candles.length
  while (a < b) { const m = (a + b) >> 1; if (candles[m].t < range.from) a = m + 1; else b = m } // first bar at or after `from`
  let lo = a, hi = candles.length
  while (lo < hi) { const m = (lo + hi) >> 1; if (candles[m].t <= range.to) lo = m + 1; else hi = m } // first bar after `to`
  return a < lo ? { from: a, to: lo - 1 } : null
}

/** A bar's money flow is spread over the rows its high-low range touches, in proportion to the overlap.
 * Over the last `lookback` bars, or over `span` (bar indices, inclusive) when the trader picked a candle range. */
export function deltaFlow(candles: Candle[], lookback: number, rows: number, polarity: Polarity, span?: { from: number; to: number }): Profile | null {
  const from = span ? span.from : Math.max(0, candles.length - lookback)
  const end = span ? Math.min(candles.length, span.to + 1) : candles.length
  let lo = Infinity, hi = -Infinity
  for (let i = from; i < end; i++) { lo = Math.min(lo, candles[i].l); hi = Math.max(hi, candles[i].h) }
  if (!(hi > lo) || rows < 1) return null
  const step = (hi - lo) / rows
  const buy = new Float64Array(rows), sell = new Float64Array(rows)
  const dev: number[] = []
  let poc = 0, maxTotal = 0
  for (let i = from; i < end; i++) {
    const b = candles[i]
    const flow = b.v * (b.h + b.l + b.c) / 3
    if (flow > 0) {
      const s = buyShare(b, polarity)
      const first = Math.min(rows - 1, Math.max(0, Math.floor((b.l - lo) / step)))
      const last = Math.min(rows - 1, Math.max(first, Math.floor((b.h - lo) / step)))
      for (let r = first; r <= last; r++) {
        const part = b.h > b.l ? (Math.min(b.h, lo + (r + 1) * step) - Math.max(b.l, lo + r * step)) / (b.h - b.l) : 1
        if (part <= 0) continue
        buy[r] += flow * s * part
        sell[r] += flow * (1 - s) * part
        const total = buy[r] + sell[r]
        if (total > maxTotal) { maxTotal = total; poc = r } // totals only grow, so the heaviest row can only move to a row just fed
      }
    }
    dev.push(maxTotal > 0 ? lo + (poc + 0.5) * step : NaN)
  }
  return maxTotal > 0 ? { from, lo, step, buy, sell, maxTotal, poc, dev } : null
}

export interface DfpColors { text: string; up: string; down: string; accent: string }

/** Paints the profile against the right edge of the pane, under the candles. Reads the candles at paint time. */
export class DeltaFlowPrimitive implements ISeriesPrimitive<Time> {
  private chart: IChartApi | null = null
  private series: ISeriesApi<SeriesType> | null = null
  private request: (() => void) | null = null
  private opts: DfpOpts = DFP_DEFAULTS
  private memo: { candles: Candle[]; key: string; profile: Profile | null } | null = null
  private readonly candles: () => Candle[]
  private readonly colors: DfpColors
  private readonly view: IPrimitivePaneView

  constructor(candles: () => Candle[], colors: DfpColors) {
    this.candles = candles
    this.colors = colors
    this.view = { zOrder: () => 'bottom', renderer: () => ({ draw: (t) => this.paint(t) } satisfies IPrimitivePaneRenderer) }
  }

  attached(p: SeriesAttachedParameter<Time>) { this.chart = p.chart as IChartApi; this.series = p.series; this.request = p.requestUpdate }
  detached() { this.chart = null; this.series = null; this.request = null }
  updateAllViews() {}
  paneViews() { return [this.view] }

  private range: { from: number; to: number } | null = null // the picked candle range (bar times), or the lookback

  set(opts: DfpOpts, range: { from: number; to: number } | null = null) { this.opts = opts; this.range = range; this.request?.() }

  private profile(): Profile | null {
    const c = this.candles(), o = this.opts, r = this.range
    const key = `${o.lookback}|${o.rows}|${o.polarity}|${r ? `${r.from}-${r.to}` : ''}`
    if (this.memo?.candles !== c || this.memo.key !== key) {
      const span = r ? spanOf(c, r) : undefined
      this.memo = { candles: c, key, profile: span === null ? null : deltaFlow(c, o.lookback, o.rows, o.polarity, span) }
    }
    return this.memo.profile
  }

  private paint(target: Parameters<IPrimitivePaneRenderer['draw']>[0]) {
    const chart = this.chart, series = this.series, o = this.opts
    if (!chart || !series || !o.on || (!o.money && !o.delta && o.level === 'off')) return
    const p = this.profile()
    if (!p) return
    const ts = chart.timeScale(), col = this.colors
    target.useMediaCoordinateSpace(({ context: ctx, mediaSize: { width: W, height: H } }) => {
      const x0 = W - 2, full = W * o.width / 100
      ctx.save()
      if (this.range) { // shade the picked candles, so it is clear what the profile counts
        const xa = ts.logicalToCoordinate((p.from - 0.5) as Logical), xb = ts.logicalToCoordinate((p.from + p.dev.length - 0.5) as Logical)
        if (xa !== null && xb !== null) { ctx.globalAlpha = 0.07; ctx.fillStyle = col.accent; ctx.fillRect(xa, 0, xb - xa, H) }
      }
      for (let r = 0; r < p.buy.length; r++) {
        const total = p.buy[r] + p.sell[r]
        if (total <= 0) continue
        const y1 = series.priceToCoordinate(p.lo + (r + 1) * p.step), y2 = series.priceToCoordinate(p.lo + r * p.step)
        if (y1 === null || y2 === null) continue
        const span = Math.abs(y2 - y1), h = Math.max(1, span > 3 ? span - 1 : span), top = Math.min(y1, y2)
        const share = total / p.maxTotal
        if (o.money) { // heavier rows are longer and brighter
          ctx.globalAlpha = 0.14 + 0.5 * share
          ctx.fillStyle = col.text
          ctx.fillRect(x0 - full * share, top, full * share, h)
        }
        if (o.delta) { // net buying or selling, on the same scale as the money flow, so it never outgrows its row
          const net = p.buy[r] - p.sell[r], w = full * Math.abs(net) / p.maxTotal
          ctx.globalAlpha = 0.8
          ctx.fillStyle = net >= 0 ? col.up : col.down
          ctx.fillRect(x0 - w, top, w, h)
        }
      }
      if (o.level !== 'off') {
        ctx.globalAlpha = 0.9
        ctx.strokeStyle = col.accent
        ctx.lineWidth = 1
        ctx.beginPath()
        const yOf = (price: number) => (Number.isFinite(price) ? series.priceToCoordinate(price) : null)
        if (o.level === 'final') {
          const y = yOf(p.lo + (p.poc + 0.5) * p.step), x = ts.logicalToCoordinate(p.from as Logical)
          if (y !== null && x !== null) { ctx.moveTo(x, Math.round(y) + 0.5); ctx.lineTo(x0, Math.round(y) + 0.5) }
        } else {
          let prev: number | null = null
          for (let k = 0; k < p.dev.length; k++) {
            const y = yOf(p.dev[k]), x = ts.logicalToCoordinate((p.from + k) as Logical)
            if (y === null || x === null) continue
            const yy = Math.round(y) + 0.5
            if (prev === null) ctx.moveTo(x, yy)
            else { ctx.lineTo(x, prev); ctx.lineTo(x, yy) } // a step: the level holds until the bar that moved it
            prev = yy
          }
          if (prev !== null) ctx.lineTo(x0, prev)
        }
        ctx.stroke()
      }
      ctx.restore()
    })
  }
}
