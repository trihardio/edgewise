// Delta Flow Profile: a money-flow profile by price row over the last N bars, with the buying / selling split per row
// and the row where most money changed hands. Edgewise's own version of the idea behind the LuxAlgo indicator in
// Rassam's TradingView favourites (vault: Delta Flow Profile); none of its code is used.
// Buying and selling are ESTIMATED from each candle (free OHLCV has no trade side): see `buyShare`.
import type {
  IChartApi, IPrimitivePaneRenderer, IPrimitivePaneView, ISeriesApi, ISeriesPrimitive, Logical, SeriesAttachedParameter,
  SeriesType, Time,
} from 'lightweight-charts'
import type { Candle } from '../api'
import { fmtBig } from '../lib/details.ts'
import { alphaOf, withAlpha, type Vis } from './drawstyle.ts'
import { valueArea } from './volprofile.ts'
import { xOfLogical } from './geometry.ts' // with their extensions so `node --test` (tests/deltaflow.test.ts) can load it

export type Polarity = 'bar' | 'pressure'
export type Level = 'developing' | 'level' | 'row'
export type RowText = 'auto' | 'tiny' | 'small' | 'none'
export type LabelSize = 'tiny' | 'small' | 'normal'
export interface DfpOpts {
  on: boolean
  money: boolean      // the money-flow bars
  flowColor: string
  delta: boolean      // the net buying / selling bar inside each row
  polarity: Polarity
  upColor: string
  downColor: string
  levelOn: boolean
  level: Level        // the heaviest row: its line as it moved bar by bar, its line where it ended, or the row itself
  levelColor: string
  lookback: number    // bars, counted back from the last loaded bar
  rows: number
  width: number       // % of the lookback, in bars
  offset: number      // bars
  text: RowText       // each row's money flow, written in the row
  currency: boolean   // with its currency
  priceLevels: boolean // price labels at the profile's high, low and heaviest row
  priceSize: LabelSize
  // TradingView's Style tab: switches off a kind of drawing whatever the inputs say
  boxes: boolean      // the rows and their text
  labels: boolean     // the price labels
  lines: boolean      // the "level" line
  polylines: boolean  // the "developing" line
  statusInputs: boolean // the numbers after the name in the chart legend
  // the picked candle ranges, one profile each, drawn inside its range (Rassam's picture of 2026-12-01)
  rangeSide: 'right' | 'left' // the edge its bars start at
  rangeWidth: number  // % of the range taken by the heaviest row
  rangeVaOn: boolean  // value area bright, the rest dim, and a line at its high and low
  rangeVa: number     // % of the money flow in the value area
  rangeVaColor: string
  rangePocColor: string // the line at the heaviest row
  vis?: Vis           // the timeframes it shows on; absent: all
}
// The defaults are Rassam's TradingView settings (screenshots of 2026-11-29; exact colours read from TradingView Desktop).
export const DFP_DEFAULTS: DfpOpts = {
  on: false, money: true, flowColor: 'rgba(184, 184, 184, 0.678)', delta: false, polarity: 'bar', upColor: '#DBDBDB', downColor: '#4A4A4A',
  levelOn: true, level: 'developing', levelColor: 'rgba(156, 156, 156, 0.749)', lookback: 300, rows: 125, width: 17, offset: 13,
  text: 'none', currency: false, priceLevels: false, priceSize: 'tiny',
  boxes: true, labels: false, lines: false, polylines: false, statusInputs: false,
  rangeSide: 'right', rangeWidth: 60, rangeVaOn: true, rangeVa: 70, rangeVaColor: '#e6eaf3', rangePocColor: '#ff5c6c',
}
export const DFP_LIMITS = { lookback: [10, 2000], rows: [10, 400], width: [5, 60], offset: [-500, 500], rangeWidth: [5, 100], rangeVa: [10, 100] } as const

/** Where a range's bars start (x0), which way they grow, and how long the heaviest one is, between its edges in pixels. */
export function rangeSeat(xa: number, xb: number, o: Pick<DfpOpts, 'rangeSide' | 'rangeWidth'>): { x0: number; dir: 1 | -1; full: number } {
  const full = (xb - xa) * o.rangeWidth / 100
  return o.rangeSide === 'right' ? { x0: xb, dir: -1, full } : { x0: xa, dir: 1, full }
}

/** Where the profile sits, in bars: its full width, and how far its right edge is past the last candle. Measured on
 * Rassam's TradingView on 2026-11-29 (lookback 300, width 17, offset 13: 51 wide, 80 past the last bar). One reading, so
 * the 16 bars between the offset and the profile are taken as fixed. */
export function dfpSpan(o: Pick<DfpOpts, 'lookback' | 'width' | 'offset'>): { bars: number; right: number } {
  const bars = Math.max(1, Math.floor(o.lookback * o.width / 100))
  return { bars, right: o.offset + 16 + bars }
}

/** A row's opacity from its share of the heaviest row, as measured on TradingView; scaled by the picked colour's opacity. */
export const flowAlpha = (share: number, color: string) =>
  Math.min(1, (0.27 + 0.7 * share) * alphaOf(color) / alphaOf(DFP_DEFAULTS.flowColor))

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

export interface DfpColors { text: string; accent: string; font: string }
const PX = { tiny: 8, small: 10, normal: 12 } as const

/** Paints the profile to the right of the last candle (dfpSpan), or one inside each picked range (rangeSeat), under the
 * candles. Reads the candles at paint time. */
export class DeltaFlowPrimitive implements ISeriesPrimitive<Time> {
  private chart: IChartApi | null = null
  private series: ISeriesApi<SeriesType> | null = null
  private request: (() => void) | null = null
  private opts: DfpOpts = DFP_DEFAULTS
  private memo: { candles: Candle[]; byKey: Map<string, Profile | null> } | null = null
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

  private ranges: { from: number; to: number }[] = [] // the picked candle ranges (bar times); none: the lookback

  private currency = ''

  set(opts: DfpOpts, ranges: { from: number; to: number }[] = [], currency = '') {
    this.opts = opts; this.ranges = ranges; this.currency = currency; this.request?.()
  }

  /** Dragging one range works out only that one again; a range with no loaded bar is skipped. */
  private profiles(): Profile[] {
    const c = this.candles(), o = this.opts
    const spans = this.ranges.length ? this.ranges.flatMap((r) => spanOf(c, r) ?? []) : [undefined]
    const old = this.memo?.candles === c ? this.memo.byKey : null, byKey = new Map<string, Profile | null>()
    for (const span of spans) {
      const key = `${o.lookback}|${o.rows}|${o.polarity}|${span ? `${span.from}-${span.to}` : ''}`
      const known = old?.get(key)
      byKey.set(key, known !== undefined ? known : deltaFlow(c, o.lookback, o.rows, o.polarity, span))
    }
    this.memo = { candles: c, byKey }
    return [...byKey.values()].filter((p) => p !== null)
  }

  private paint(target: Parameters<IPrimitivePaneRenderer['draw']>[0]) {
    const chart = this.chart, series = this.series, o = this.opts
    if (!chart || !series || !o.on) return
    const ts = chart.timeScale(), col = this.colors, ranged = this.ranges.length > 0
    target.useMediaCoordinateSpace(({ context: ctx, mediaSize: { width: W } }) => { for (const p of this.profiles()) {
      const { bars, right } = dfpSpan(o)
      const xa = xOfLogical(ts, p.from - 0.5), xb = ranged ? xOfLogical(ts, p.from + p.dev.length - 0.5) : xOfLogical(ts, this.candles().length - 1 + right)
      if (xa === null || xb === null || (ranged && (xb < 0 || xa > W))) continue
      // `xb` is where the lines end: the range's right edge, or the lookback profile's
      const { x0, dir, full } = ranged ? rangeSeat(xa, xb, o) : { x0: xb, dir: -1, full: bars * ts.options().barSpacing }
      const bar = (len: number, top: number, h: number) => ctx.fillRect(dir < 0 ? x0 - len : x0, top, len, h)
      const va = ranged && o.rangeVaOn ? valueArea(p.buy.map((v, r) => v + p.sell[r]), p.poc, o.rangeVa) : null
      ctx.save()
      ctx.textBaseline = 'middle'
      for (let r = 0; o.boxes && r < p.buy.length; r++) {
        const total = p.buy[r] + p.sell[r]
        if (total <= 0) continue
        const y1 = series.priceToCoordinate(p.lo + (r + 1) * p.step), y2 = series.priceToCoordinate(p.lo + r * p.step)
        if (y1 === null || y2 === null) continue
        const span = Math.abs(y2 - y1), h = Math.max(1, span * 0.8), top = (y1 + y2 - h) / 2 // a box fills 80% of its row
        const share = total / p.maxTotal
        if (o.money) { // heavier rows are longer and brighter; with a value area, its rows are bright and the rest dim
          ctx.fillStyle = withAlpha(o.flowColor, flowAlpha(va ? Number(r >= va.lo && r <= va.hi) : share, o.flowColor))
          bar(full * share, top, h)
        }
        if (o.delta) { // net buying or selling, on the same scale as the money flow, so it never outgrows its row
          const net = p.buy[r] - p.sell[r], w = full * Math.abs(net) / p.maxTotal
          ctx.fillStyle = net >= 0 ? o.upColor : o.downColor
          bar(w, top, h)
        }
        if (o.levelOn && o.level === 'row' && r === p.poc) {
          ctx.fillStyle = o.levelColor
          bar(full, top, h)
        }
        if (o.text !== 'none') {
          ctx.font = `${o.text === 'auto' ? Math.max(4, Math.min(12, h)) : PX[o.text]}px ${col.font}`
          ctx.fillStyle = col.text
          ctx.textAlign = dir < 0 ? 'right' : 'left'
          ctx.fillText(`${fmtBig(total)}${o.currency && this.currency ? ` ${this.currency}` : ''}`, x0 + 2 * dir, top + h / 2)
        }
      }
      const yOf = (price: number) => (Number.isFinite(price) ? series.priceToCoordinate(price) : null)
      const across = (price: number, color: string, width: number) => {
        const y = yOf(price)
        if (y !== null) { ctx.fillStyle = color; ctx.fillRect(xa, Math.round(y) - Math.floor(width / 2), xb - xa, width) }
      }
      if (va) { across(p.lo + (va.hi + 1) * p.step, o.rangeVaColor, 2); across(p.lo + va.lo * p.step, o.rangeVaColor, 2) }
      if (ranged) across(p.lo + (p.poc + 0.5) * p.step, o.rangePocColor, 1)
      if (o.levelOn && ((o.level === 'level' && o.lines) || (o.level === 'developing' && o.polylines))) {
        ctx.strokeStyle = o.levelColor
        ctx.lineWidth = 1
        ctx.beginPath()
        if (o.level === 'level') {
          const y = yOf(p.lo + (p.poc + 0.5) * p.step), x = ts.logicalToCoordinate(p.from as Logical)
          if (y !== null && x !== null) { ctx.moveTo(x, Math.round(y) + 0.5); ctx.lineTo(xb, Math.round(y) + 0.5) }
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
          if (prev !== null) ctx.lineTo(xb, prev)
        }
        ctx.stroke()
      }
      if (o.priceLevels && o.labels) {
        ctx.font = `${PX[o.priceSize]}px ${col.font}`
        ctx.fillStyle = col.text
        ctx.textAlign = 'left'
        for (const price of [p.lo + p.buy.length * p.step, p.lo + (p.poc + 0.5) * p.step, p.lo]) {
          const y = yOf(price)
          if (y !== null) ctx.fillText(series.priceFormatter().format(price), xb + 4, y)
        }
      }
      ctx.restore()
    } })
  }
}
