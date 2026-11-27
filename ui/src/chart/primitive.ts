// One series primitive paints everything the trader draws on the chart: trend lines, the shapes, their text, stats and
// price labels, the measure tool and the plan's position box. Horizontal lines are price lines (PriceChart.tsx); their
// text is painted here. Prices, times and styles come from drawings.ts and lib/store.ts at paint time, so the primitive
// never holds a stale copy. Drawings hidden one by one, or not shown on this timeframe, are neither painted nor hit.
import type {
  IChartApi, IPrimitivePaneRenderer, IPrimitivePaneView, ISeriesApi, ISeriesPrimitive, ISeriesPrimitiveAxisView,
  Logical, SeriesAttachedParameter, SeriesType, Time,
} from 'lightweight-charts'
import type { Candle } from '../api'
import { fmtNum, fmtSigned } from '../lib/format'
import { getState, type PlanDraft } from '../lib/store'
import { draw, drawingsOf, isShown, POSITION, posStyle, styleOf, type Anchor } from './drawings'
import { DASH_PX, extendSeg, fibPrice, inkOn, segDist, withAlpha, type HAlign, type Level, type Style, type VAlign } from './drawstyle'
import { barStep, fmtSpan, logicalOfTime } from './geometry'
import { handlePoints, shapeHit, toShape, type ShapeDrawing } from './shapes'
import { imageLoaded, openArrow, paintShape, type PtFn, type ShapeLike } from './paint'

export interface Palette {
  accent: string; up: string; down: string; text1: string; bg: string; raised: string; lineStrong: string; font: string
}
export const readPalette = (css: (name: string) => string): Palette => ({
  accent: css('--accent'), up: css('--up'), down: css('--down'), text1: css('--text-1'), bg: css('--chart-bg'),
  raised: css('--raised'), lineStrong: css('--line-strong'), font: css('--font-num'),
})

export interface Env {
  candles(): Candle[]
  symbol(): string
  decimals(): number
  plan(): PlanDraft
}

/** The chart's bars, for the settings dialog's bar index (one chart on screen). */
export const chartBars: { candles: () => Candle[] } = { candles: () => [] }

export type Part = 'a' | 'b' | 'line' | 'hline' | 'stop' | 'target' | 'right' | 'body' | `p${number}`
export interface Hit { id: string; part: Part }

interface Px { x: number; y: number }
interface BoxShape {
  x0: number; x1: number; yE: number; yS: number | null; yT: number | null; extra: { y: number; text: string }[]
  tText: string | null; sText: string | null; rr: number | null; selected: boolean; st: Style
}
interface TrendShape { k: 'trend'; id: string; a: Px; b: Px; l: Px; r: Px; st: Style; text: string; selected: boolean; handles: boolean; stats: string[] | null }
interface FibLine { y: number; price: number; level: Level }
interface OwnShape { k: 'shape'; id: string; shape: ShapeDrawing['shape']; like: ShapeLike; pts: Px[]; st: Style; text: string; selected: boolean; fib: FibLine[] }
interface Shapes {
  items: (TrendShape | OwnShape)[] // in paint order: the last is on top and picked first
  project: PtFn | null
  dec: number
  hlines: { id: string; y: number; st: Style; text: string }[]
  measure: { a: Px; b: Px; lines: string[]; up: boolean } | null
  box: BoxShape | null
  range: { x0: number; x1: number } | null // the fixed-range tool's bars, while it is being placed
}
const MEASURE_UP = '#2962ff' // TradingView's measure colour for a rise
const compactNum = (v: number) => new Intl.NumberFormat('en-US', { notation: 'compact', maximumFractionDigits: 2 }).format(v)
const TEXT_PAD = 6 // px between a line and text set in its middle (beside an end, or in a break of the line)
const EMPTY: Shapes = { items: [], project: null, dec: 2, hlines: [], measure: null, box: null, range: null }
const FONT = '-apple-system, BlinkMacSystemFont, "Trebuchet MS", Roboto, sans-serif' // tvdrawings.ts, TradingView's
const fontOf = (st: Pick<Style, 'bold' | 'italic' | 'fontSize'>) => `${st.italic ? 'italic ' : ''}${st.bold ? 'bold ' : ''}${st.fontSize}px ${FONT}`

const num = (v: string) => { const n = Number(v.replace(/,/g, '')); return v.trim() && Number.isFinite(n) && n > 0 ? n : null }

/** Reward to risk from the plan's own numbers; null when the stop or target sits on the wrong side. */
export function rewardRisk(side: 'long' | 'short', entry: number, stop: number | null, target: number | null): number | null {
  if (stop === null || target === null) return null
  const risk = side === 'long' ? entry - stop : stop - entry
  const reward = side === 'long' ? target - entry : entry - target
  return risk > 0 && reward > 0 ? reward / risk : null
}

/** A trend line's stats: Compact is one line (change, %, bars, time), Values one line per measure, as in TradingView. */
function statsOf(st: Style, a: Anchor, b: Anchor, pa: Px, pb: Px, c: Candle[], step: number, dec: number): string[] {
  const dp = b.p - a.p, pct = a.p ? (dp / a.p) * 100 : 0
  const bars = Math.round(logicalOfTime(c, b.t, step) - logicalOfTime(c, a.t, step)), span = fmtSpan(b.t - a.t)
  if (st.stats === 'compact') return [`${fmtSigned(dp, dec)} (${fmtSigned(pct, 2)}%) · ${bars} bars · ${span}`]
  const angle = (Math.atan2(pa.y - pb.y, pb.x - pa.x) * 180) / Math.PI
  return [
    `Range ${fmtSigned(dp, dec)}`, `Change ${fmtSigned(pct, 2)}%`, `${fmtSigned(Math.round(dp * 10 ** dec), 0)} ticks`,
    `${bars} bars`, span, `Distance ${Math.round(Math.hypot(pb.x - pa.x, pb.y - pa.y))} px`, `Angle ${fmtNum(angle, 1)}°`,
  ]
}

export class DrawingsPrimitive implements ISeriesPrimitive<Time> {
  private chart: IChartApi | null = null
  private series: ISeriesApi<SeriesType> | null = null
  private request: (() => void) | null = null
  private shapes: Shapes = EMPTY
  private axis: ISeriesPrimitiveAxisView[] = []
  private timeAxis: ISeriesPrimitiveAxisView[] = []
  private span: { y0: number; y1: number; x0: number; x1: number } | null = null // the selected drawing's reach, shaded on both axes
  private readonly view: IPrimitivePaneView
  private readonly priceBand: IPrimitivePaneView
  private readonly timeBand: IPrimitivePaneView

  constructor(private env: Env, private pal: Palette) {
    const self = this
    chartBars.candles = () => env.candles()
    this.view = {
      zOrder: () => 'top',
      renderer: () => ({ draw: (target) => self.paint(target) } satisfies IPrimitivePaneRenderer),
    }
    // TradingView shades the selected drawing's price range on the price axis and its time range on the time axis
    const band = (axis: 'price' | 'time'): IPrimitivePaneView => ({
      zOrder: () => 'bottom',
      renderer: () => ({ draw: (target) => {
        const sp = self.span
        if (!sp) return
        target.useMediaCoordinateSpace(({ context: ctx, mediaSize: { width, height } }) => {
          ctx.fillStyle = withAlpha(self.pal.accent, 0.22)
          if (axis === 'price') ctx.fillRect(0, sp.y0, width, Math.max(1, sp.y1 - sp.y0))
          else ctx.fillRect(sp.x0, 0, Math.max(1, sp.x1 - sp.x0), height)
        })
      } }) satisfies IPrimitivePaneRenderer,
    })
    this.priceBand = band('price')
    this.timeBand = band('time')
  }

  attached(p: SeriesAttachedParameter<Time>) { this.chart = p.chart as IChartApi; this.series = p.series; this.request = p.requestUpdate; imageLoaded.notify = p.requestUpdate }
  detached() { this.chart = null; this.series = null; this.request = null }
  update() { this.request?.() }
  updateAllViews() { this.shapes = this.compute() }
  paneViews() { return [this.view] }
  priceAxisViews() { return this.axis }
  timeAxisViews() { return this.timeAxis }
  priceAxisPaneViews() { return [this.priceBand] }
  timeAxisPaneViews() { return [this.timeBand] }

  private compute(): Shapes {
    const chart = this.chart, series = this.series
    const c = this.env.candles()
    if (!chart || !series || !c.length) { this.axis = []; this.timeAxis = []; this.span = null; return EMPTY }
    const step = barStep(c), ts = chart.timeScale(), W = chart.paneSize().width
    const x = (l: number) => ts.logicalToCoordinate(l as Logical)
    const px = (a: Anchor): Px | null => {
      const px = x(logicalOfTime(c, a.t, step)), py = series.priceToCoordinate(a.p)
      return px === null || py === null ? null : { x: px, y: py }
    }
    const s = draw.get(), sym = this.env.symbol(), dec = this.env.decimals(), tf = getState().tf
    const out: Shapes = { items: [], project: (q) => (q ? px({ t: q.t, p: q.price }) : null), dec, hlines: [], measure: null, box: null, range: null }
    const text = (v: number) => fmtNum(v, dec)
    const axis: ISeriesPrimitiveAxisView[] = []
    const label = (price: number, y: number | null, color: string, ink = this.pal.text1): ISeriesPrimitiveAxisView => ({
      coordinate: () => y ?? 0, visible: () => y !== null, text: () => text(price), textColor: () => ink, backColor: () => color,
    })
    const priceTag = (price: number, y: number, color: string) => { const solid = withAlpha(color, 1); axis.push(label(price, y, solid, inkOn(solid, this.pal.bg, this.pal.text1))) }
    let picked: Anchor[] = [] // the selected drawing's points, for the axis bands
    /** A fib retracement's levels on screen; for the one being placed too, so the levels follow the pointer. */
    const fibOf = (pts: Anchor[], st: Style): FibLine[] => {
      const fib: FibLine[] = []
      if (pts.length < 2) return fib
      for (const level of st.levels) {
        if (!level.on) continue
        const price = fibPrice(pts[0].p, pts[1].p, level.v, st.log, st.reverse), y = series.priceToCoordinate(price)
        if (y !== null) fib.push({ y, price, level })
      }
      return fib
    }
    const timeTags: { x: number; color: string }[] = [] // vertical and cross lines: their bar's date on the time axis

    if (!s.hidden) {
      for (const d of drawingsOf(s, sym)) {
        if (!isShown(d, tf)) continue
        const st = styleOf(d), sel = s.selected === d.id
        if (d.kind === 'trend') {
          const a = px(d.a), b = px(d.b)
          if (!a || !b) continue
          const [l, r] = extendSeg(a, b, st.extend, W)
          const stats = st.stats !== 'hidden' && (sel || st.statsAlways) ? statsOf(st, d.a, d.b, a, b, c, step, dec) : null
          out.items.push({ k: 'trend', id: d.id, a, b, l, r, st, text: d.text ?? '', selected: sel, handles: sel, stats })
          if (st.prices) { priceTag(d.a.p, a.y, st.color); priceTag(d.b.p, b.y, st.color) }
          if (sel) picked = [d.a, d.b]
        } else if (d.kind === 'hline') {
          const y = series.priceToCoordinate(d.p)
          if (y !== null) out.hlines.push({ id: d.id, y, st, text: d.text ?? '' })
        } else {
          const pts = d.pts.map(px)
          if (!pts.every((q): q is Px => q !== null)) continue
          const fib = d.shape === 'fib' ? fibOf(d.pts, st) : []
          const like = toShape(d, false, st)
          if (sel) like.props.selected = true // notes and pins show their text while selected
          out.items.push({ k: 'shape', id: d.id, shape: d.shape, like, pts, st, text: d.text ?? '', selected: sel, fib })
          if ((d.shape === 'hray' || d.shape === 'crossline') && st.prices && pts[0]) priceTag(d.pts[0].p, pts[0].y, st.color) // like a horizontal line's tag
          if ((d.shape === 'vline' || d.shape === 'crossline') && st.prices && pts[0]) timeTags.push({ x: pts[0].x, color: st.color }) // its date on the time axis
          if (sel && d.shape !== 'hray') picked = d.pts
        }
      }
    }
    if (s.draft?.kind === 'trend' && s.draft.b) {
      const a = px(s.draft.a), b = px(s.draft.b)
      const st = styleOf({ id: 'draft', kind: 'trend', a: s.draft.a, b: s.draft.b })
      if (a && b) out.items.push({ k: 'trend', id: 'draft', a, b, l: a, r: b, st, text: '', selected: false, handles: true, stats: null })
    }
    if (s.draft?.kind === 'range') { // the candles from the first click to the pointer, each bar whole
      const la = Math.round(logicalOfTime(c, s.draft.a.t, step)), lb = Math.round(logicalOfTime(c, (s.draft.b ?? s.draft.a).t, step))
      const xa = x(Math.min(la, lb)), xb = x(Math.max(la, lb)), half = ts.options().barSpacing / 2 // whole bars (half-bar logicals don't map to x here)
      if (xa !== null && xb !== null) out.range = { x0: xa - half, x1: xb + half }
    }
    const sd = s.shapeDraft
    if (sd) { // the shape being drawn: the clicks so far and the pointer
      const anchors = [...sd.pts, ...(sd.cursor ? [sd.cursor] : [])]
      const pts = anchors.map(px)
      const st = styleOf({ id: 'draft', kind: 'shape', shape: sd.tool, pts: anchors.length ? anchors : [{ t: 0, p: 0 }] })
      if (anchors.length && pts.every((q): q is Px => q !== null)) out.items.push({ k: 'shape', id: 'draft', shape: sd.tool, like: toShape({ shape: sd.tool, pts: anchors }, true, st), pts, st, text: '', selected: true, fib: sd.tool === 'fib' ? fibOf(anchors, st) : [] })
    }
    const m = s.draft?.kind === 'measure' && s.draft.b ? { a: s.draft.a, b: s.draft.b } : s.measure
    if (m) {
      const a = px(m.a), b = px(m.b)
      if (a && b) {
        const dp = m.b.p - m.a.p, bars = logicalOfTime(c, m.b.t, step) - logicalOfTime(c, m.a.t, step)
        const pct = m.a.p ? (dp / m.a.p) * 100 : 0
        // TradingView's label: change (%) and in ticks; bars and time; volume of the bars in between
        const lo = Math.min(m.a.t, m.b.t), hi = Math.max(m.a.t, m.b.t)
        let vol = 0
        for (const k of c) if (k.t >= lo && k.t <= hi) vol += k.v
        const ticks = Math.round(dp * 10 ** dec)
        out.measure = {
          a, b, up: dp >= 0,
          lines: [`${fmtSigned(dp, dec)} (${fmtSigned(pct, 2)}%) ${fmtSigned(ticks, 0)}`, `${Math.round(Math.abs(bars))} bars, ${fmtSpan(hi - lo)}`, ...(vol > 0 ? [`Vol ${compactNum(vol)}`] : [])],
        }
      }
    }

    // the plan's box: drawn whenever the plan draft has an entry (hidden drawings hide it too)
    const plan = this.env.plan()
    const entry = num(plan.entry), stop = num(plan.stop), targets = plan.targets.flatMap((t) => num(t) ?? [])
    if (!s.hidden && entry !== null && (stop !== null || targets.length)) {
      const saved = s.boxes[sym]
      const l0 = logicalOfTime(c, saved?.t ?? c[c.length - 1].t, step)
      const x0 = x(l0), x1 = x(l0 + (saved?.span ?? 12))
      const yE = series.priceToCoordinate(entry)
      const yS = stop === null ? null : series.priceToCoordinate(stop)
      const yT = targets.length ? series.priceToCoordinate(targets[0]) : null
      if (x0 !== null && x1 !== null && yE !== null) {
        const st = posStyle(plan.side)
        const pct = (v: number) => fmtSigned(((v - entry) / entry) * 100, 2) + '%'
        out.box = {
          x0, x1, yE, yS, yT, selected: s.selected === POSITION, st,
          rr: rewardRisk(plan.side, entry, stop, targets[0] ?? null),
          tText: targets.length ? `Target ${text(targets[0])} (${pct(targets[0])})` : null,
          sText: stop !== null ? `Stop ${text(stop)} (${pct(stop)})` : null,
          extra: targets.slice(1).flatMap((t, i) => { const y = series.priceToCoordinate(t); return y === null ? [] : [{ y, text: `Target ${i + 2} ${text(t)}` }] }),
        }
        if (st.prices) {
          axis.push(
            label(entry, yE, this.pal.accent),
            ...(stop !== null ? [label(stop, yS, this.pal.down)] : []),
            ...targets.map((t, i) => label(t, i === 0 ? yT : series.priceToCoordinate(t), this.pal.up)),
          )
        }
      }
    }
    // the selected drawing's reach: tags at its top and bottom price and its first and last time, bands between them
    const tAxis: ISeriesPrimitiveAxisView[] = []
    const tfmt = chart.options().localization?.timeFormatter
    for (const g of timeTags) {
      const tm = ts.coordinateToTime(g.x), back = withAlpha(g.color, 1)
      tAxis.push({ coordinate: () => g.x, visible: () => tm !== null, text: () => (tm !== null && tfmt ? tfmt(tm) : ''), textColor: () => inkOn(back, this.pal.bg, this.pal.text1), backColor: () => back })
    }
    this.span = null
    if (picked.length >= 2) {
      const ps = picked.map((q) => q.p), ts2 = picked.map((q) => q.t)
      const hi = Math.max(...ps), lo = Math.min(...ps)
      const yh = series.priceToCoordinate(hi), yl = series.priceToCoordinate(lo)
      const xa = x(logicalOfTime(c, Math.min(...ts2), step)), xb = x(logicalOfTime(c, Math.max(...ts2), step))
      if (yh !== null && yl !== null && xa !== null && xb !== null) {
        this.span = { y0: Math.min(yh, yl), y1: Math.max(yh, yl), x0: Math.min(xa, xb), x1: Math.max(xa, xb) }
        const ink = inkOn(this.pal.accent, this.pal.bg, this.pal.text1)
        axis.push(label(hi, yh, this.pal.accent, ink), label(lo, yl, this.pal.accent, ink))
        const fmt = chart.options().localization?.timeFormatter
        const tag = (xx: number): ISeriesPrimitiveAxisView => {
          const tm = ts.coordinateToTime(xx)
          return { coordinate: () => xx, visible: () => tm !== null, text: () => (tm !== null && fmt ? fmt(tm) : ''), textColor: () => ink, backColor: () => this.pal.accent }
        }
        tAxis.push(tag(this.span.x0), tag(this.span.x1))
      }
    }
    this.timeAxis = tAxis
    this.axis = axis
    return out
  }

  /** What is under the pointer (pane coordinates), for selecting and dragging. The topmost drawing wins, then horizontals, then the box. */
  hit(x: number, y: number): Hit | null {
    const sh = (this.shapes = this.compute())
    const p = { x, y }
    const W = this.chart?.paneSize().width ?? 0
    for (const o of [...sh.items].reverse()) {
      if (o.id === 'draft') continue
      if (o.k === 'trend') {
        if (Math.hypot(x - o.a.x, y - o.a.y) <= 8) return { id: o.id, part: 'a' }
        if (Math.hypot(x - o.b.x, y - o.b.y) <= 8) return { id: o.id, part: 'b' }
        if (segDist(p, o.l, o.r) <= 6) return { id: o.id, part: 'line' } // along the extension too
      } else if (sh.project) {
        const part = shapeHit(o.shape, o.like, o.pts, sh.project, x, y, W, this.env.candles())
        if (part) return { id: o.id, part: part as Part }
      }
    }
    for (const h of sh.hlines) if (Math.abs(y - h.y) <= 5) return { id: h.id, part: 'hline' }
    const b = sh.box
    if (b) {
      const inX = x >= b.x0 - 4 && x <= b.x1 + 4
      if (inX && b.yS !== null && Math.abs(y - b.yS) <= 5) return { id: POSITION, part: 'stop' }
      if (inX && b.yT !== null && Math.abs(y - b.yT) <= 5) return { id: POSITION, part: 'target' }
      if (Math.abs(x - b.x1) <= 6 && Math.abs(y - b.yE) <= 9) return { id: POSITION, part: 'right' }
      const ys = [b.yE, b.yS, b.yT].filter((v): v is number => v !== null)
      if (x >= b.x0 && x <= b.x1 && y >= Math.min(...ys) && y <= Math.max(...ys)) return { id: POSITION, part: 'body' }
    }
    return null
  }

  private paint(target: Parameters<IPrimitivePaneRenderer['draw']>[0]) {
    const sh = this.shapes, pal = this.pal
    if (sh === EMPTY) return
    target.useBitmapCoordinateSpace(({ context: ctx, horizontalPixelRatio: hr, verticalPixelRatio: vr, mediaSize }) => {
      ctx.save()
      ctx.setTransform(hr, 0, 0, vr, 0, 0)
      const W = mediaSize.width
      const base = () => { ctx.font = `12px ${pal.font}`; ctx.textBaseline = 'middle'; ctx.setLineDash([]); ctx.globalAlpha = 1 }
      base()

      const pill = (text: string, cx: number, cy: number) => {
        const w = ctx.measureText(text).width + 14, h = 20
        ctx.fillStyle = pal.raised; ctx.strokeStyle = pal.lineStrong; ctx.lineWidth = 1
        ctx.beginPath(); ctx.roundRect(cx - w / 2, cy - h / 2, w, h, 4); ctx.fill(); ctx.stroke()
        ctx.fillStyle = pal.text1; ctx.textAlign = 'center'; ctx.fillText(text, cx, cy + 0.5)
      }
      const dot = (p: Px) => {
        ctx.setLineDash([]); ctx.fillStyle = pal.bg; ctx.strokeStyle = pal.accent; ctx.lineWidth = 2
        ctx.beginPath(); ctx.arc(p.x, p.y, 5, 0, Math.PI * 2); ctx.fill(); ctx.stroke()
      }
      const square = (px: number, py: number, color: string) => {
        ctx.fillStyle = pal.bg; ctx.strokeStyle = color; ctx.lineWidth = 2
        ctx.beginPath(); ctx.rect(px - 4, py - 4, 8, 8); ctx.fill(); ctx.stroke()
      }
      const pen = (color: string, width: number, dash: Style['dash']) => {
        ctx.strokeStyle = color; ctx.lineWidth = width; ctx.setLineDash(DASH_PX[dash].map((v) => v * Math.max(1, width * 0.75)))
      }
      const seg = (p: Px, q: Px) => { ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.stroke() }
      const head = (from: Px, tip: Px, color: string, width: number) => { ctx.strokeStyle = color; openArrow(ctx, from, tip, width) } // TradingView's open arrow
      /** Lines of text from (x, y): above it, centred on it or below it, aligned left, centre or right. */
      const block = (lines: string[], x: number, y: number, h: HAlign, v: VAlign, st: Pick<Style, 'bold' | 'italic' | 'fontSize'>, color: string) => {
        ctx.setLineDash([]); ctx.font = fontOf(st); ctx.fillStyle = color; ctx.textAlign = h; ctx.textBaseline = 'middle'
        const lh = st.fontSize * 1.25, total = lh * lines.length
        const top = v === 'top' ? y - total : v === 'bottom' ? y : y - total / 2
        lines.forEach((t, i) => ctx.fillText(t, x, top + lh * (i + 0.5)))
      }
      /** Text along a line (trend line, ray, channel rail), turned with it so it reads left to right. Like TradingView, text
       * in the middle never sits on the line: Right puts it just past the right end, Left just before the left end, and
       * Center in a break of the line (see `textGap`). Top and Bottom put it above or below the line. */
      const along = (text: string, a: Px, b: Px, st: Style) => {
        if (!text) return
        const [p, q] = a.x <= b.x ? [a, b] : [b, a]
        const ang = Math.atan2(q.y - p.y, q.x - p.x), len = Math.hypot(q.x - p.x, q.y - p.y)
        ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(ang)
        const mid = st.vAlign === 'middle'
        const x = st.hAlign === 'left' ? (mid ? -TEXT_PAD : 4) : st.hAlign === 'right' ? (mid ? len + TEXT_PAD : len - 4) : len / 2
        const h = mid && st.hAlign === 'left' ? 'right' : mid && st.hAlign === 'right' ? 'left' : st.hAlign
        const gap = st.vAlign === 'top' ? -4 : st.vAlign === 'bottom' ? 4 : 0
        block(text.split('\n'), x, gap, h, st.vAlign, st, st.textColor)
        ctx.restore()
      }
      /** Where a line must break for text centred on it: the two points either side of the text, or null. */
      const textGap = (text: string, a: Px, b: Px, st: Style): [Px, Px] | null => {
        if (!text || st.vAlign !== 'middle' || st.hAlign !== 'center') return null
        const len = Math.hypot(b.x - a.x, b.y - a.y)
        if (len < 1) return null
        ctx.font = fontOf(st)
        const half = Math.max(...text.split('\n').map((t) => ctx.measureText(t).width)) / 2 + TEXT_PAD
        if (half * 2 >= len) return null
        const ux = (b.x - a.x) / len, uy = (b.y - a.y) / len, cx = (a.x + b.x) / 2, cy = (a.y + b.y) / 2
        return [{ x: cx - ux * half, y: cy - uy * half }, { x: cx + ux * half, y: cy + uy * half }]
      }
      /** A line from l to r, broken at `gap` when text sits in its middle. */
      const segGap = (l: Px, r: Px, gap: [Px, Px] | null) => {
        if (!gap) { seg(l, r); return }
        const d = (u: Px, v: Px) => Math.hypot(u.x - v.x, u.y - v.y)
        const [g1, g2] = d(l, gap[0]) <= d(l, gap[1]) ? gap : [gap[1], gap[0]]
        seg(l, g1); seg(g2, r)
      }
      /** Chart background behind a horizontal line's text: its price line cannot be broken like a drawn line. */
      const knock = (lines: string[], x: number, y: number, h: HAlign, st: Style) => {
        ctx.font = fontOf(st)
        const w = Math.max(...lines.map((t) => ctx.measureText(t).width)) + TEXT_PAD * 2, hh = st.fontSize * 1.25 * lines.length + 2
        const x0 = h === 'left' ? x - TEXT_PAD : h === 'right' ? x - w + TEXT_PAD : x - w / 2
        ctx.fillStyle = pal.bg; ctx.fillRect(x0, y - hh / 2, w, hh)
      }
      const across = (text: string, x0: number, x1: number, y: number, st: Style) => { // horizontal line or ray
        if (!text) return
        const x = st.hAlign === 'left' ? x0 + 6 : st.hAlign === 'right' ? x1 - 6 : (x0 + x1) / 2
        if (st.vAlign === 'middle') knock(text.split('\n'), x, y, st.hAlign, st) // never struck through by its line
        block(text.split('\n'), x, y + (st.vAlign === 'top' ? -4 : st.vAlign === 'bottom' ? 4 : 0), st.hAlign, st.vAlign, st, st.textColor)
      }

      for (const h of sh.hlines) across(h.text, 0, W, h.y, h.st)

      for (const o of sh.items) {
        const st = o.st
        if (o.k === 'trend') {
          pen(st.color, st.width, st.dash); segGap(o.l, o.r, textGap(o.text, o.a, o.b, st))
          const [left, right] = o.a.x <= o.b.x ? [o.a, o.b] : [o.b, o.a]
          if (st.leftEnd === 'arrow' && st.extend !== 'left' && st.extend !== 'both') head(right, left, st.color, st.width)
          if (st.rightEnd === 'arrow' && st.extend !== 'right' && st.extend !== 'both') head(left, right, st.color, st.width)
          if (st.middle) { ctx.setLineDash([]); ctx.fillStyle = st.color; ctx.beginPath(); ctx.arc((o.a.x + o.b.x) / 2, (o.a.y + o.b.y) / 2, 3 + st.width / 2, 0, Math.PI * 2); ctx.fill() }
          along(o.text, o.a, o.b, st)
          if (o.stats) {
            ctx.font = `12px ${pal.font}`
            const w = Math.max(...o.stats.map((t) => ctx.measureText(t).width)) + 16, h = o.stats.length * 16 + 8
            const cx = st.statsPos === 'left' ? left.x : st.statsPos === 'right' ? right.x : (left.x + right.x) / 2
            const anchorY = st.statsPos === 'left' ? left.y : st.statsPos === 'right' ? right.y : (left.y + right.y) / 2
            const bx = Math.max(2, Math.min(W - w - 2, cx - w / 2)), by = anchorY + 14
            ctx.setLineDash([]); ctx.fillStyle = pal.raised; ctx.strokeStyle = pal.lineStrong; ctx.lineWidth = 1
            ctx.beginPath(); ctx.roundRect(bx, by, w, h, 4); ctx.fill(); ctx.stroke()
            ctx.fillStyle = pal.text1; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'
            o.stats.forEach((t, i) => ctx.fillText(t, bx + 8, by + 12 + i * 16))
          }
          if (o.handles) { dot(o.a); dot(o.b) }
          continue
        }
        // shapes: the outline comes from tvdrawings.ts; fib, text and wave labels are painted here
        const [a, b] = o.pts
        if (o.shape === 'fib') {
          if (a && b) {
            const x0 = st.extend === 'left' || st.extend === 'both' ? 0 : Math.min(a.x, b.x), x1 = st.extend === 'right' || st.extend === 'both' ? W : Math.max(a.x, b.x)
            const lines = [...o.fib].sort((p, q) => p.level.v - q.level.v)
            if (st.fill) lines.forEach((f, i) => {
              const next = lines[i + 1]; if (!next) return
              ctx.globalAlpha = st.bgAlpha; ctx.fillStyle = next.level.color; ctx.fillRect(x0, Math.min(f.y, next.y), x1 - x0, Math.abs(next.y - f.y)); ctx.globalAlpha = 1
            })
            if (st.trend) { pen(st.trendColor, st.trendWidth, st.trendDash); seg(a, b) }
            for (const f of o.fib) {
              pen(f.level.color, f.level.width ?? st.width, f.level.dash ?? st.dash); seg({ x: x0, y: f.y }, { x: x1, y: f.y })
              if (!st.levelLabels && !st.prices) continue
              const name = st.levelLabels ? (st.levelMode === 'percents' ? `${fmtNum(f.level.v * 100, 1)}%` : String(f.level.v)) : ''
              const t = `${name}${st.prices ? `${name ? ' ' : ''}(${fmtNum(f.price, sh.dec)})` : ''}`
              const lx = st.hAlign === 'left' ? x0 - 4 : st.hAlign === 'right' ? x1 + 4 : (x0 + x1) / 2
              block([t], lx, f.y + (st.vAlign === 'top' ? -2 : st.vAlign === 'bottom' ? 2 : 0), st.hAlign === 'left' ? 'right' : st.hAlign === 'right' ? 'left' : 'center', st.vAlign, { ...st, bold: false, italic: false }, f.level.color)
            }
            if (st.textOn && o.text) {
              const y0 = Math.min(a.y, b.y), y1 = Math.max(a.y, b.y)
              const tx = st.textH === 'left' ? x0 + 4 : st.textH === 'right' ? x1 - 4 : (x0 + x1) / 2
              block(o.text.split('\n'), tx, st.textV === 'top' ? y0 : st.textV === 'bottom' ? y1 : (y0 + y1) / 2, st.textH, st.textV === 'top' ? 'bottom' : st.textV === 'bottom' ? 'top' : 'middle', st, st.textColor)
            }
          }
        } else if (o.shape === 'text') {
          if (a && o.text) block(o.text.split('\n'), a.x, a.y - (st.fontSize * 1.25) / 2, 'left', 'bottom', st, st.textColor)
        } else if (sh.project) {
          paintShape(ctx, o.like, sh.project, W, sh.dec, null, this.env.candles()) // patterns, Elliott waves and cycles with their labels too
          if ((o.shape === 'brush' || o.shape === 'path') && o.pts.length > 1) {
            const n = o.pts.length
            const back = o.shape === 'brush' ? 4 : 1 // a brush's last few points give its direction, not the last jitter
            if (st.rightEnd === 'arrow') head(o.pts[Math.max(0, n - 1 - back)], o.pts[n - 1], st.color, st.width)
            if (st.leftEnd === 'arrow') head(o.pts[Math.min(n - 1, back)], o.pts[0], st.color, st.width)
          }
          if (o.shape === 'rect' && a && b) {
            const x0 = st.extend === 'left' || st.extend === 'both' ? 0 : Math.min(a.x, b.x), x1 = st.extend === 'right' || st.extend === 'both' ? W : Math.max(a.x, b.x)
            const y0 = Math.min(a.y, b.y), y1 = Math.max(a.y, b.y)
            if (st.middle) { pen(st.midColor, st.midWidth, st.midDash); seg({ x: x0, y: (y0 + y1) / 2 }, { x: x1, y: (y0 + y1) / 2 }) }
            if (o.text) { // Top and Bottom sit outside the box, Inside (middle) in it; at the box's own corners even when it is extended
              const L = Math.min(a.x, b.x), R = Math.max(a.x, b.x)
              const tx = st.hAlign === 'left' ? L + 6 : st.hAlign === 'right' ? R - 6 : (L + R) / 2
              block(o.text.split('\n'), tx, st.vAlign === 'top' ? y0 - 4 : st.vAlign === 'bottom' ? y1 + 4 : (y0 + y1) / 2, st.hAlign, st.vAlign, st, st.textColor)
            }
          }
          if ((o.shape === 'ray' || o.shape === 'channel') && a && b) along(o.text, a, b, st)
          if (o.shape === 'hray' && a) across(o.text, a.x, W, a.y, st)
        }
        base()
        if (o.selected) for (const p of handlePoints(o.shape, o.pts)) dot(p)
      }
      base()

      const b = sh.box
      if (b) {
        const w = b.x1 - b.x0, st = b.st
        const zone = (y: number | null, color: string) => {
          if (y === null) return
          ctx.fillStyle = color
          ctx.fillRect(b.x0, Math.min(b.yE, y), w, Math.abs(y - b.yE))
          ctx.strokeStyle = withAlpha(color, 1); ctx.lineWidth = 1
          ctx.beginPath(); ctx.moveTo(b.x0, y); ctx.lineTo(b.x1, y); ctx.stroke()
        }
        zone(b.yT, st.targetColor)
        zone(b.yS, st.stopColor)
        ctx.strokeStyle = st.color; ctx.lineWidth = st.width
        ctx.beginPath(); ctx.moveTo(b.x0, b.yE); ctx.lineTo(b.x1, b.yE); ctx.stroke()
        ctx.setLineDash([4, 3]); ctx.strokeStyle = withAlpha(st.targetColor, 1); ctx.lineWidth = 1
        for (const e of b.extra) { ctx.beginPath(); ctx.moveTo(b.x0, e.y); ctx.lineTo(b.x1, e.y); ctx.stroke() }
        ctx.setLineDash([])
        ctx.font = fontOf({ ...st, bold: false, italic: false }); ctx.fillStyle = st.textColor; ctx.textAlign = 'left'
        if (!st.compact || b.selected || st.statsAlways) {
          if (b.tText && b.yT !== null && Math.abs(b.yT - b.yE) > 28) ctx.fillText(b.tText, b.x0 + 8, b.yT + (b.yT < b.yE ? 11 : -11))
          if (b.sText && b.yS !== null && Math.abs(b.yS - b.yE) > 28) ctx.fillText(b.sText, b.x0 + 8, b.yS + (b.yS < b.yE ? 11 : -11))
          for (const e of b.extra) ctx.fillText(e.text, b.x0 + 8, e.y - 9)
        }
        ctx.font = `12px ${pal.font}`
        pill(b.rr === null ? 'R:R —' : `R:R ${fmtNum(b.rr, 2)}`, b.x0 + w / 2, b.yE)
        if (b.selected) {
          square(b.x1, b.yE, pal.accent)
          if (b.yS !== null) square(b.x1, b.yS, pal.down)
          if (b.yT !== null) square(b.x1, b.yT, pal.up)
        }
      }

      if (sh.range) {
        const { x0, x1 } = sh.range
        ctx.fillStyle = withAlpha(pal.accent, 0.14); ctx.fillRect(x0, 0, x1 - x0, mediaSize.height)
        pen(pal.accent, 1, 'solid'); seg({ x: x0, y: 0 }, { x: x0, y: mediaSize.height }); seg({ x: x1, y: 0 }, { x: x1, y: mediaSize.height })
        base()
      }
      const m = sh.measure
      if (m) {
        const color = m.up ? MEASURE_UP : pal.down // TradingView: blue for a rise, red for a fall
        const x0 = Math.min(m.a.x, m.b.x), x1 = Math.max(m.a.x, m.b.x), y0 = Math.min(m.a.y, m.b.y), y1 = Math.max(m.a.y, m.b.y)
        ctx.globalAlpha = 0.2; ctx.fillStyle = color; ctx.fillRect(x0, y0, x1 - x0, y1 - y0); ctx.globalAlpha = 1
        ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = 1
        const arrow = (from: Px, to: Px) => {
          const ang = Math.atan2(to.y - from.y, to.x - from.x)
          ctx.beginPath(); ctx.moveTo(from.x, from.y); ctx.lineTo(to.x, to.y); ctx.stroke()
          ctx.beginPath(); ctx.moveTo(to.x, to.y)
          ctx.lineTo(to.x - 8 * Math.cos(ang - 0.45), to.y - 8 * Math.sin(ang - 0.45))
          ctx.lineTo(to.x - 8 * Math.cos(ang + 0.45), to.y - 8 * Math.sin(ang + 0.45)); ctx.closePath(); ctx.fill()
        }
        arrow({ x: m.a.x, y: (y0 + y1) / 2 }, { x: m.b.x, y: (y0 + y1) / 2 })
        arrow({ x: (x0 + x1) / 2, y: m.a.y }, { x: (x0 + x1) / 2, y: m.b.y })
        // the label box, TradingView's: filled in the move's colour, white text, under a fall and over a rise
        ctx.font = `12px ${pal.font}`
        const lh = 16, bw = Math.max(...m.lines.map((t) => ctx.measureText(t).width)) + 20, bh = m.lines.length * lh + 10
        const bx = Math.max(2, Math.min(W - bw - 2, (x0 + x1) / 2 - bw / 2)), by = m.up ? y0 - bh - 8 : y1 + 8
        ctx.globalAlpha = 1; ctx.fillStyle = color; ctx.beginPath(); ctx.roundRect(bx, by, bw, bh, 4); ctx.fill()
        ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'
        m.lines.forEach((t, i) => ctx.fillText(t, bx + bw / 2, by + 5 + lh * (i + 0.5)))
      }
      ctx.restore()
    })
  }
}
