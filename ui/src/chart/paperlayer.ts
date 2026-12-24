// The canvas half of the chart's paper trades, after TradingView's. Every trade on the symbol, open or closed: its
// long/short box, and an arrow at the bar of each fill. The open position also has a line across the pane at the average
// price, the stop and the target, and a tag on the price axis for each. PaperLines.tsx puts the buttons on top; `onPaint`
// tells it where the lines are, because the chart has no event for a moved price scale.
import type {
  IChartApi, IPrimitivePaneRenderer, IPrimitivePaneView, ISeriesApi, ISeriesPrimitive, SeriesAttachedParameter, SeriesType, Time,
} from 'lightweight-charts'
import type { Candle, PaperPosition, PaperTrade } from '../api'
import { fmtNum, fmtQty, fmtR, fmtSigned } from '../lib/format.ts'
import { barAt, logicalOfTime, roundTo, xOfLogical } from './geometry.ts'
import { paintPosition, paintStats, type PosBox, type PosStats } from './posbox.ts'

export const PAPER_RED = '#f23645', PAPER_GREEN = '#089981', PAPER_BLUE = '#2962ff'
export type Level = 'entry' | 'stop' | 'target'
export type Levels = { entry: number; stop: number; target: number | null } // target null: its strategy has none
export interface Rect { top: number; bottom: number }

/** Profit at `price` the way the ledger counts an open position's (broker.py `snapshot`): after the entry fee. */
export const pnlAt = (p: Pick<PaperPosition, 'side' | 'qty' | 'entry' | 'entry_fee' | 'booked'>, price: number) =>
  (p.side === 'long' ? 1 : -1) * p.qty * (price - p.entry) - p.entry_fee + (p.booked?.pnl ?? 0)

export const idxTick = (price: number) => (price < 200 ? 1 : price < 500 ? 2 : price < 2000 ? 5 : price < 5000 ? 10 : 25)

/** A dragged price as the broker takes it: on the IDX tick (the bands of screener/hunt.py `idx_tick`), else as the axis shows it. */
export function snapPrice(price: number, idx: boolean, dec: number): number {
  if (!idx) return roundTo(price, dec)
  const tick = idxTick(price)
  return Math.round(price / tick) * tick
}

type AnyTrade = PaperPosition | PaperTrade

/** Every fill of a trade: its entry, each partial take-profit and, once closed, its exit. */
export function fillsOf(p: AnyTrade): { t: number; buy: boolean }[] {
  const buy = p.side === 'long'
  const exits = [...(p.parts ?? []).map((x) => x.t), ...('closed' in p ? [p.closed] : [])]
  return [{ t: p.opened, buy }, ...exits.map((t) => ({ t, buy: !buy }))]
}

/** A trade's long/short box in bar indexes, from its fill bar to its exit bar (`end`). An open one reaches the last bar
 * and is at least 12 bars wide, as a new plan's box. Stop and target are the ones it started with: a stop moved past the
 * entry would put the red zone on the profit side. Null when it ended before the first bar. */
export function tradeBox(p: AnyTrade, c: Candle[]) {
  const closed = 'closed' in p, end = closed ? barAt(c, p.closed) : c.length - 1
  if (end < 0) return null
  const i = barAt(c, p.opened), l0 = i < 0 ? logicalOfTime(c, p.opened) : i
  const d = p.side === 'long' ? 1 : -1, exit = closed ? p.exit : c[end].c
  return {
    l0, l1: Math.max(end, l0 + (closed ? 1 : 12)), end, exit, up: d * (exit - p.entry) >= 0,
    stop: p.init ? p.init.stop : p.entry - (d * p.risk) / (p.qty0 ?? p.qty), // broker.py `first_stop`
    target: p.init ? p.init.target : p.target,
  }
}

/** What a trade's box says under the pointer, as the hand-drawn long/short box does: each level's distance and money, the
 * profit, the size and the reward for the risk. Money is after the entry fee, and for a closed trade what it made. */
export function tradeStats(p: AnyTrade, b: NonNullable<ReturnType<typeof tradeBox>>, dec: number): PosStats {
  const idx = p.market === 'idx', closed = 'closed' in p
  const cash = (v: number) => `${fmtSigned(v, idx ? 0 : 2)}${p.currency ? ` ${p.currency}` : ''}`
  const whole = { side: p.side, qty: p.qty0 ?? p.qty, entry: p.entry, entry_fee: p.entry_fee }
  const level = (name: string, v: number) => {
    const dist = Math.abs(v - p.entry)
    return `${name}: ${fmtNum(dist, dec)} (${fmtNum((dist / p.entry) * 100, 3)}%) ${fmtNum(Math.round(dist * 10 ** dec), 0)}, Amount: ${cash(pnlAt(whole, v))}`
  }
  const pnl = closed ? p.pnl : pnlAt(p, b.exit), risk = Math.abs(p.entry - b.stop)
  return {
    long: p.side === 'long',
    tText: b.target === null ? null : level('Target', b.target), sText: level('Stop', b.stop),
    pnl: [`${closed ? 'Closed' : 'Open'} PnL: ${cash(pnl)} (${fmtR(p.risk ? pnl / p.risk : null, 2)}), Qty: ${fmtQty(whole.qty)}`,
      `Risk/reward ratio: ${b.target === null || !risk ? '—' : fmtNum(Math.abs(b.target - p.entry) / risk, 2)}`],
  }
}

const TAG = 20 // an axis tag's height, as the last-price tag's price line
/** Top of an axis tag centred on `y`, moved up or down past the tags already there. */
export function tagTop(y: number, up: boolean, taken: Rect[]): number {
  let top = y - TAG / 2
  for (const r of [...taken].sort((a, b) => (up ? b.top - a.top : a.top - b.top))) {
    if (top < r.bottom && top + TAG > r.top) top = up ? r.top - TAG : r.bottom
  }
  return top
}

export class PaperLayer implements ISeriesPrimitive<Time> {
  /** Where each line is (null: no line) and the pane's left edge, width and height. */
  onPaint: ((y: Record<Level, number | null>, left: number, w: number, h: number) => void) | null = null
  onNear: ((near: boolean) => void) | null = null
  private chart: IChartApi | null = null
  private series: ISeriesApi<SeriesType> | null = null
  private request: (() => void) | null = null
  private pos: PaperPosition | null = null
  private levels: Levels | null = null
  private trades: AnyTrade[] = []
  private wasNear = false
  private boxes: { id: string; box: PosBox; stats: PosStats; open: boolean; top: number; bottom: number }[] = [] // as last painted
  private hot: string | null = null // the box under the pointer
  private readonly pane: IPrimitivePaneView
  private readonly info: IPrimitivePaneView
  private readonly axis: IPrimitivePaneView

  private readonly candles: () => Candle[]
  private readonly lastTag: () => Rect | null
  private readonly text: (price: number) => string
  private readonly font: string
  private readonly boxStyle: (side: 'long' | 'short') => PosBox['st']
  private readonly dec: () => number

  constructor(candles: () => Candle[], lastTag: () => Rect | null, text: (price: number) => string, font: string,
    boxStyle: (side: 'long' | 'short') => PosBox['st'], dec: () => number) {
    this.dec = dec
    this.candles = candles; this.lastTag = lastTag; this.text = text; this.font = font; this.boxStyle = boxStyle
    this.pane = { zOrder: () => 'normal', renderer: () => ({ draw: (t) => this.paint(t) } satisfies IPrimitivePaneRenderer) }
    this.info = { zOrder: () => 'top', renderer: () => ({ draw: (t) => this.paintInfo(t) } satisfies IPrimitivePaneRenderer) }
    this.axis = { zOrder: () => 'top', renderer: () => ({ draw: (t) => this.paintAxis(t) } satisfies IPrimitivePaneRenderer) }
  }

  attached(p: SeriesAttachedParameter<Time>) { this.chart = p.chart as IChartApi; this.series = p.series; this.request = p.requestUpdate }
  detached() { this.chart = null; this.series = null; this.request = null }
  updateAllViews() {}
  paneViews() { return [this.pane, this.info] }
  priceAxisPaneViews() { return [this.axis] }

  set(pos: PaperPosition | null, levels: Levels | null) { this.pos = pos; this.levels = levels; this.request?.() }
  /** The symbol's trades, open and closed, for the boxes and arrows. */
  setTrades(trades: AnyTrade[]) { this.trades = trades; this.request?.() }
  priceAt(y: number): number | null { return this.series?.coordinateToPrice(y) ?? null }
  private yOf(price: number | null): number | null { return price === null ? null : this.series?.priceToCoordinate(price) ?? null }

  /** The crosshair in the price pane, or null when it is elsewhere: tells the buttons when it is on the line, and shows
   * the numbers of the trade box under it. */
  hover(at: { x: number; y: number } | null) {
    const y = at?.y ?? null
    const hot = (at && [...this.boxes].reverse().find((b) => at.x >= b.box.x0 - 3 && at.x <= b.box.x1 + 3 && at.y >= b.top && at.y <= b.bottom)?.id) ?? null
    if (hot !== this.hot) { this.hot = hot; this.request?.() }
    const line = this.levels && this.yOf(this.levels.entry)
    const near = y !== null && line !== null && Math.abs(y - line) <= 6
    if (near !== this.wasNear) { this.wasNear = near; this.onNear?.(near) }
  }

  private colors(): Record<Level, string> {
    return { entry: this.pos?.side === 'short' ? PAPER_RED : PAPER_BLUE, stop: PAPER_RED, target: PAPER_GREEN }
  }

  private paint(target: Parameters<IPrimitivePaneRenderer['draw']>[0]) {
    const { chart, pos, levels } = this
    if (!chart || !this.series) return
    target.useMediaCoordinateSpace(({ context: ctx, mediaSize: { width: W, height: H } }) => {
      this.paintTrades(ctx, chart)
      if (!pos || !levels) return
      const y = { entry: this.yOf(levels.entry), stop: this.yOf(levels.stop), target: this.yOf(levels.target) }
      const col = this.colors()
      ctx.save()
      ctx.lineWidth = 1
      for (const k of ['stop', 'target', 'entry'] as const) {
        if (y[k] === null) continue
        ctx.strokeStyle = col[k]
        ctx.beginPath(); ctx.moveTo(0, Math.round(y[k]) + 0.5); ctx.lineTo(W, Math.round(y[k]) + 0.5); ctx.stroke()
      }
      ctx.restore()
      const left = chart.priceScale('left')
      this.onPaint?.(y, left.options().visible ? left.width() : 0, W, H)
    })
  }

  private paintTrades(ctx: CanvasRenderingContext2D, chart: IChartApi) {
    const c = this.candles(), ts = chart.timeScale()
    ctx.save()
    this.boxes = []
    for (const p of this.trades) {
      const b = tradeBox(p, c)
      if (!b) continue
      const x0 = xOfLogical(ts, b.l0), x1 = xOfLogical(ts, b.l1), xb = xOfLogical(ts, b.end)
      const yE = this.yOf(p.entry), yb = this.yOf(b.exit)
      if (x0 === null || x1 === null || yE === null) continue
      const box: PosBox = {
        x0, x1, yE, yS: this.yOf(b.stop), yT: this.yOf(b.target), up: b.up, st: this.boxStyle(p.side),
        path: xb === null || yb === null ? null : { xa: x0, xb, yb },
      }
      paintPosition(ctx, box)
      const ys = [yE, box.yS ?? yE, box.yT ?? yE]
      this.boxes.push({ id: p.id, box, stats: tradeStats(p, b, this.dec()), open: !('closed' in p), top: Math.min(...ys), bottom: Math.max(...ys) })
    }
    // each arrow points at the bar that holds the fill: blue from below for a buy, red from above for a sell. Fills of
    // one side in the same bar share an arrow.
    const done = new Set<string>()
    ctx.lineWidth = 2
    for (const f of this.trades.flatMap(fillsOf)) {
      const i = barAt(c, f.t), key = `${i}${f.buy}`
      if (i < 0 || done.has(key)) continue
      done.add(key)
      const x = xOfLogical(ts, i), hi = this.yOf(c[i].h), lo = this.yOf(c[i].l)
      if (x === null || hi === null || lo === null) continue
      const d = f.buy ? 1 : -1, tip = f.buy ? Math.max(hi, lo) + 5 : Math.min(hi, lo) - 5
      ctx.strokeStyle = f.buy ? PAPER_BLUE : PAPER_RED
      ctx.beginPath()
      ctx.moveTo(x, tip + d * 13); ctx.lineTo(x, tip)
      ctx.moveTo(x - 5, tip + d * 5); ctx.lineTo(x, tip); ctx.lineTo(x + 5, tip + d * 5)
      ctx.stroke()
    }
    ctx.restore()
  }

  /** Over everything, so an indicator's label never covers the numbers. */
  private paintInfo(target: Parameters<IPrimitivePaneRenderer['draw']>[0]) {
    const b = this.boxes.find((x) => x.id === this.hot)
    if (!b) return
    target.useMediaCoordinateSpace(({ context: ctx, mediaSize: { width: W, height: H } }) => {
      ctx.save()
      ctx.font = `${b.box.st.fontSize}px ${this.font}`
      paintStats(ctx, b.box, b.stats, W, H, b.open ? 18 : 8) // an open trade has its SL and TP labels on the lines themselves
      ctx.restore()
    })
  }

  private paintAxis(target: Parameters<IPrimitivePaneRenderer['draw']>[0]) {
    const { levels } = this
    if (!this.series || !this.pos || !levels) return
    const last = this.lastTag(), taken: Rect[] = last ? [last] : [], col = this.colors()
    target.useMediaCoordinateSpace(({ context: ctx, mediaSize: { width, height } }) => {
      ctx.save()
      ctx.font = `12px ${this.font}`; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'
      for (const k of ['entry', 'stop', 'target'] as const) {
        const price = levels[k], y = this.yOf(price)
        if (price === null || y === null || y < 0 || y > height) continue
        const top = tagTop(y, last !== null && y < last.top + TAG / 2, taken)
        taken.push({ top, bottom: top + TAG })
        ctx.fillStyle = col[k]; ctx.fillRect(0, top, width, TAG)
        ctx.fillStyle = '#ffffff'; ctx.fillText(this.text(price), 6, top + TAG / 2)
      }
      ctx.restore()
    })
  }
}
