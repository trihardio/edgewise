// Volume Profile / Fixed Range: Edgewise's version of TradingView's built-in FRVP indicator (rows anchored at the left
// edge of the range, up and down volume side by side, value area bright, POC line). Method per TradingView's Help Center:
//   https://www.tradingview.com/support/solutions/43000480324 (FRVP)  https://www.tradingview.com/support/solutions/43000502040 (basics).
// Up/down: a bar is Up when close >= open, else Down (TradingView's rule for intrabars; here the bar itself is the unit).
// Volume per row: TradingView reads lower-timeframe intrabars. We only have each bar's OHLCV, so a bar's volume is spread
// evenly over the price rows its high-low range touches, in proportion to the overlap (a flat bar goes into its one row).
import type {
  IChartApi, IPrimitivePaneRenderer, IPrimitivePaneView, ISeriesApi, ISeriesPrimitive, Logical, SeriesAttachedParameter,
  SeriesType, Time,
} from 'lightweight-charts'
import type { Candle } from '../api'

export interface VpColors { up: string; down: string; vaUp: string; vaDown: string; poc: string }
export interface VpOpts {
  on: boolean
  bars: number        // used when no range is set: the last N bars
  rows: number        // "Row Size" with Rows Layout = Number of Rows
  va: number          // Value Area Volume, %
  pocWidth: number    // px
  pocLabel: boolean
  width: number       // % of the range's pixel width taken by the longest row
  colors: VpColors
}
// Numbers: Rassam's TradingView screenshot. Colours, width and the range box: TradingView's own defaults for this tool
// (VbPFixed@tv-volumebyprice metainfo, read from TradingView Desktop 2026-11-27): up #2962ff and down #fbc02d at 75%
// transparency outside the value area and 30% inside, POC #f44336 width 2, rows 30% of the box wide, box #37a6ef at 94%.
export const VP_DEFAULTS: VpOpts = {
  on: false, bars: 150, rows: 24, va: 70, pocWidth: 2, pocLabel: true, width: 30,
  colors: {
    up: 'rgba(41,98,255,0.25)', down: 'rgba(251,192,45,0.25)',
    vaUp: 'rgba(41,98,255,0.7)', vaDown: 'rgba(251,192,45,0.7)', poc: '#f44336',
  },
}
const BOX_BG = 'rgba(55,166,239,0.06)' // TradingView's histBoxBg behind the picked range
export const VP_LIMITS = { bars: [2, 5000], rows: [2, 400], va: [10, 100], pocWidth: [1, 6], width: [5, 100] } as const

export interface Span { from: number; to: number } // bar indices, inclusive

export interface VProfile {
  from: number
  to: number
  lo: number            // bottom of row 0
  step: number          // row height in price
  up: Float64Array      // volume of Up bars per row
  down: Float64Array
  maxTotal: number      // the heaviest row's up + down
  poc: number           // index of that row (the lowest one on a tie)
  vaLo: number          // value area rows, inclusive
  vaHi: number
  totalVolume: number
}

/** TradingView's Value Area walk (basics article, "Calculating value area"): take the POC, then repeatedly compare the next
 * row above the area with the next row below it, ONE row at a time, and add the larger. Tie: the row closer to the POC,
 * then the row above. A row that would push past the target volume ends the walk (as the article describes). */
export function valueArea(total: ArrayLike<number>, poc: number, pct: number): { lo: number; hi: number } {
  let sum = 0
  for (let i = 0; i < total.length; i++) sum += total[i]
  let remaining = sum * pct / 100 - total[poc], lo = poc, hi = poc
  while (remaining > 0) {
    const a = hi + 1 < total.length ? total[hi + 1] : -1, b = lo - 1 >= 0 ? total[lo - 1] : -1
    if (a < 0 && b < 0) break
    const above = b < 0 || (a >= 0 && (a > b || (a === b && hi + 1 - poc <= poc - (lo - 1))))
    const v = above ? a : b
    if (v > remaining) break
    remaining -= v
    if (above) hi++; else lo--
  }
  return { lo, hi }
}

export function volumeProfile(candles: Candle[], span: Span, rows: number, vaPct: number): VProfile | null {
  const from = Math.max(0, span.from), to = Math.min(candles.length - 1, span.to)
  if (to < from || rows < 1) return null
  let lo = Infinity, hi = -Infinity
  for (let i = from; i <= to; i++) { lo = Math.min(lo, candles[i].l); hi = Math.max(hi, candles[i].h) }
  if (!(hi > lo)) return null
  const step = (hi - lo) / rows
  const up = new Float64Array(rows), down = new Float64Array(rows)
  let totalVolume = 0
  for (let i = from; i <= to; i++) {
    const b = candles[i]
    if (!(b.v > 0)) continue
    totalVolume += b.v
    const side = b.c >= b.o ? up : down
    const first = Math.min(rows - 1, Math.max(0, Math.floor((b.l - lo) / step)))
    const last = Math.min(rows - 1, Math.max(first, Math.floor((b.h - lo) / step)))
    for (let r = first; r <= last; r++) {
      const part = b.h > b.l ? (Math.min(b.h, lo + (r + 1) * step) - Math.max(b.l, lo + r * step)) / (b.h - b.l) : 1
      if (part > 0) side[r] += b.v * part
    }
  }
  if (!(totalVolume > 0)) return null
  const total = new Float64Array(rows)
  let poc = 0, maxTotal = 0
  for (let r = 0; r < rows; r++) { total[r] = up[r] + down[r]; if (total[r] > maxTotal) { maxTotal = total[r]; poc = r } }
  const va = valueArea(total, poc, vaPct)
  return { from, to, lo, step, up, down, maxTotal, poc, vaLo: va.lo, vaHi: va.hi, totalVolume }
}

/** Bar indices for a time range in unix seconds: the first bar with t >= from through the last bar with t <= to. */
export function resolveSpan(candles: Candle[], from: number, to: number): Span | null {
  let a = 0, b = candles.length // first index with t >= from
  while (a < b) { const m = (a + b) >> 1; if (candles[m].t < from) a = m + 1; else b = m }
  const first = a
  a = 0; b = candles.length // first index with t > to, minus one
  while (a < b) { const m = (a + b) >> 1; if (candles[m].t <= to) a = m + 1; else b = m }
  const last = a - 1
  return first <= last ? { from: first, to: last } : null
}

/** Paints the profile from the range's left edge, under the candles. Reads the candles at paint time. */
export class VolumeProfilePrimitive implements ISeriesPrimitive<Time> {
  private chart: IChartApi | null = null
  private series: ISeriesApi<SeriesType> | null = null
  private request: (() => void) | null = null
  private opts: VpOpts = VP_DEFAULTS
  private range: { from: number; to: number } | null = null
  private memo: { candles: Candle[]; key: string; profile: VProfile | null } | null = null
  private readonly candles: () => Candle[]
  private readonly view: IPrimitivePaneView

  constructor(candles: () => Candle[]) {
    this.candles = candles
    this.view = { zOrder: () => 'bottom', renderer: () => ({ draw: (t) => this.paint(t) } satisfies IPrimitivePaneRenderer) }
  }

  attached(p: SeriesAttachedParameter<Time>) { this.chart = p.chart as IChartApi; this.series = p.series; this.request = p.requestUpdate }
  detached() { this.chart = null; this.series = null; this.request = null }
  updateAllViews() {}
  paneViews() { return [this.view] }

  /** `range`: unix seconds of the first and last bar (Candle.t); null = the last `opts.bars` bars. */
  set(opts: VpOpts, range: { from: number; to: number } | null) { this.opts = opts; this.range = range; this.request?.() }

  private profile(): VProfile | null {
    const c = this.candles(), o = this.opts
    const span = this.range ? resolveSpan(c, this.range.from, this.range.to) : { from: Math.max(0, c.length - o.bars), to: c.length - 1 }
    const key = `${span?.from}|${span?.to}|${o.rows}|${o.va}`
    if (this.memo?.candles !== c || this.memo.key !== key) this.memo = { candles: c, key, profile: span ? volumeProfile(c, span, o.rows, o.va) : null }
    return this.memo.profile
  }

  private paint(target: Parameters<IPrimitivePaneRenderer['draw']>[0]) {
    const chart = this.chart, series = this.series, o = this.opts
    if (!chart || !series || !o.on) return
    const p = this.profile()
    if (!p) return
    const ts = chart.timeScale(), col = o.colors
    const x0 = ts.logicalToCoordinate(p.from as Logical), x1 = ts.logicalToCoordinate(p.to as Logical)
    if (x0 === null || x1 === null || !(x1 > x0)) return
    target.useMediaCoordinateSpace(({ context: ctx }) => {
      paintVp(ctx, p, x0, x1, (price) => series.priceToCoordinate(price), { width: o.width, pocWidth: o.pocWidth, pocLabel: o.pocLabel, colors: col, box: true }, (v) => series.priceFormatter().format(v))
    })
  }
}

/** Paints a profile from x0 (rows grow right, the longest `width` % of x1 - x0), the POC line to x1. Shared by the
 * indicator above and the fixed range / anchored volume profile drawings (paint.ts). */
export function paintVp(ctx: CanvasRenderingContext2D, p: VProfile, x0: number, x1: number, yOf: (price: number) => number | null,
  o: { width: number; pocWidth: number; pocLabel: boolean; colors: VpColors; box: boolean }, fmt: (v: number) => string) {
  const col = o.colors, full = (x1 - x0) * o.width / 100
  ctx.save()
  ctx.setLineDash([])
  const yt = yOf(p.lo + p.up.length * p.step), yl = yOf(p.lo)
  if (o.box && yt !== null && yl !== null) { ctx.fillStyle = BOX_BG; ctx.fillRect(x0, Math.min(yt, yl), x1 - x0, Math.abs(yl - yt)) }
  for (let r = 0; r < p.up.length; r++) {
    const u = p.up[r], d = p.down[r]
    if (u + d <= 0) continue
    const ya = yOf(p.lo + (r + 1) * p.step), yb = yOf(p.lo + r * p.step)
    if (ya === null || yb === null) continue
    const top = Math.min(ya, yb), span = Math.abs(yb - ya)
    if (top > 1e4 || top + span < -1e4) continue // far off-screen row
    const h = Math.max(1, span > 3 ? span - 1 : span), inVa = r >= p.vaLo && r <= p.vaHi
    const wu = full * u / p.maxTotal, wd = full * d / p.maxTotal
    ctx.fillStyle = inVa ? col.vaUp : col.up
    ctx.fillRect(x0, top, wu, h)
    ctx.fillStyle = inVa ? col.vaDown : col.down
    ctx.fillRect(x0 + wu, top, wd, h)
  }
  const price = p.lo + (p.poc + 0.5) * p.step, y = yOf(price)
  if (y !== null) {
    const yy = Math.round(y) + (o.pocWidth % 2 ? 0.5 : 0)
    ctx.strokeStyle = col.poc
    ctx.lineWidth = o.pocWidth
    ctx.beginPath(); ctx.moveTo(x0, yy); ctx.lineTo(x1, yy); ctx.stroke()
    if (o.pocLabel) {
      ctx.fillStyle = col.poc
      ctx.font = '11px system-ui, sans-serif'
      ctx.textAlign = 'right'; ctx.textBaseline = 'bottom'
      ctx.fillText(fmt(price), x1 - 3, yy - o.pocWidth / 2 - 1)
    }
  }
  ctx.restore()
}
