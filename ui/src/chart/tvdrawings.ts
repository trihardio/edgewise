// Read-only layer for the drawings copied once from Rassam's TradingView (config/tradingview/drawings-*.json, served by
// /api/tv-drawings). They are painted at paint time from raw points (unix time, price), so they stay put across
// timeframes the way the trader's own drawings do. Nothing here can be dragged or edited, and the toolbar's
// "hide drawings" switch hides them too. Not drawn: fib trend extension and price range.
import type {
  IChartApi, IPrimitivePaneRenderer, IPrimitivePaneView, ISeriesApi, ISeriesPrimitive, Logical, SeriesAttachedParameter,
  SeriesType, Time,
} from 'lightweight-charts'
import type { Candle, TvShape } from '../api'
import { draw } from './drawings'
import { barStep, decimalsOf, logicalOfTime } from './geometry'

type Props = Record<string, unknown>
interface P { x: number; y: number }
type Ctx = CanvasRenderingContext2D

const DASH: Record<number, number[]> = { 0: [], 1: [2, 3], 2: [6, 4], 3: [10, 6], 4: [2, 8] } // TradingView's line styles
const FONT = '12px -apple-system, BlinkMacSystemFont, "Trebuchet MS", Roboto, sans-serif'
const FALLBACK = '#9598a1'

const color = (p: Props, ...keys: string[]) => { for (const k of keys) if (typeof p[k] === 'string' && p[k]) return p[k] as string; return FALLBACK }
const number = (p: Props, keys: string[], d: number) => { for (const k of keys) if (typeof p[k] === 'number') return p[k] as number; return d }

function stroke(ctx: Ctx, p: Props, c = ['linecolor', 'lineColor', 'color'], w = ['linewidth', 'lineWidth'], s = ['linestyle', 'lineStyle']) {
  ctx.strokeStyle = color(p, ...c)
  ctx.lineWidth = Math.max(1, number(p, w, 1))
  ctx.setLineDash(DASH[number(p, s, 0)] ?? [])
}

function label(ctx: Ctx, text: string, col: string, x: number, y: number, size = 12, align: CanvasTextAlign = 'left') {
  ctx.setLineDash([])
  ctx.font = FONT.replace('12px', `${size}px`)
  ctx.fillStyle = col
  ctx.textAlign = align
  ctx.textBaseline = 'middle'
  ctx.fillText(text, x, y)
}

/** The segment a→b, stretched past the pane edge on the sides asked for. */
function stretch(a: P, b: P, left: boolean, right: boolean, W: number): [P, P] {
  const dx = b.x - a.x
  if (Math.abs(dx) < 1e-6 || (!left && !right)) return [a, b]
  const at = (x: number): P => ({ x, y: a.y + ((b.y - a.y) / dx) * (x - a.x) })
  const [l, r] = dx > 0 ? [a, b] : [b, a]
  return [left ? at(-50) : l, right ? at(W + 50) : r]
}


export interface ShapeLike { tool: string; points: { t: number; price: number }[]; props: Props }
export type PtFn = (q: { t: number; price: number } | undefined) => P | null

/** The line a→b run on to the right edge of the pane (a ray). */
export const stretchRay = (a: P, b: P, W: number): [P, P] => stretch(a, b, false, true, W)


export class TvPrimitive implements ISeriesPrimitive<Time> {
  private chart: IChartApi | null = null
  private series: ISeriesApi<SeriesType> | null = null
  private request: (() => void) | null = null
  private shapes: TvShape[] = []
  private tick: number | null = null
  private readonly view: IPrimitivePaneView

  constructor(private candles: () => Candle[]) {
    const self = this
    this.view = { zOrder: () => 'normal', renderer: () => ({ draw: (t) => self.paint(t) } satisfies IPrimitivePaneRenderer) }
  }

  attached(p: SeriesAttachedParameter<Time>) { this.chart = p.chart as IChartApi; this.series = p.series; this.request = p.requestUpdate }
  detached() { this.chart = null; this.series = null; this.request = null }
  updateAllViews() {}
  paneViews() { return [this.view] }

  set(shapes: TvShape[], tick: number | null) { this.shapes = shapes; this.tick = tick; this.request?.() }

  private paint(target: Parameters<IPrimitivePaneRenderer['draw']>[0]) {
    const chart = this.chart, series = this.series, c = this.candles()
    if (!chart || !series || !c.length || !this.shapes.length || draw.get().hidden) return
    const step = barStep(c), ts = chart.timeScale(), tick = this.tick, dec = decimalsOf(tick)
    target.useMediaCoordinateSpace(({ context: ctx, mediaSize: { width: W } }) => {
      const pt = (q: { t: number; price: number } | undefined): P | null => {
        if (!q) return null
        const x = ts.logicalToCoordinate(logicalOfTime(c, q.t, step) as Logical), y = series.priceToCoordinate(q.price)
        return x === null || y === null ? null : { x, y }
      }
      ctx.save()
      for (const s of this.shapes) {
        const pr = s.props ?? {}
        if (pr.visible === false || !s.points.length) continue
        try { paintShape(ctx, s, pt, W, dec, tick) } catch { /* one odd drawing must not hide the rest */ }
        ctx.setLineDash([])
      }
      ctx.restore()
    })
  }
}

/** Paints one drawing from its raw points. Shared by the TradingView import and the drawings made in Edgewise. */
export function paintShape(ctx: Ctx, s: ShapeLike, pt: PtFn, W: number, dec: number, tick: number | null) {
  const pr = s.props ?? {}
  const pts = s.points
  const a = pt(pts[0]), b = pt(pts[1])
  const line = (p: P, q: P) => { ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.stroke() }
  const text = typeof pr.text === 'string' ? pr.text : ''

  switch (s.tool) {
    case 'LineToolTrendLine':
    case 'LineToolRay': {
      if (!a || !b) return
      stroke(ctx, pr)
      const [l, r] = stretch(a, b, pr.extendLeft === true, pr.extendRight === true || s.tool === 'LineToolRay', W)
      line(l, r)
      if (text) label(ctx, text, color(pr, 'textcolor'), b.x + 4, b.y)
      return
    }
    case 'LineToolHorzLine': {
      if (!a) return
      stroke(ctx, pr); line({ x: 0, y: a.y }, { x: W, y: a.y })
      if (text) label(ctx, text, color(pr, 'textcolor'), W - 6, a.y - 8, 12, 'right')
      return
    }
    case 'LineToolHorzRay': {
      if (!a) return
      stroke(ctx, pr); line(a, { x: W, y: a.y })
      if (text) label(ctx, text, color(pr, 'textcolor'), W - 6, a.y - 8, 12, 'right')
      return
    }
    case 'LineToolRectangle': {
      if (!a || !b) return
      const x0 = pr.extendLeft === true ? -50 : Math.min(a.x, b.x), x1 = pr.extendRight === true ? W + 50 : Math.max(a.x, b.x)
      const y0 = Math.min(a.y, b.y), y1 = Math.max(a.y, b.y)
      if (pr.fillBackground !== false && typeof pr.backgroundColor === 'string') { ctx.fillStyle = pr.backgroundColor; ctx.fillRect(x0, y0, x1 - x0, y1 - y0) }
      stroke(ctx, pr, ['color'], ['linewidth'], ['linestyle'])
      ctx.strokeRect(x0, y0, x1 - x0, y1 - y0)
      const size = number(pr, ['fontSize', 'fontsize'], 12)
      if (text && pr.textRight === true) label(ctx, text, color(pr, 'textColor', 'textcolor'), Math.min(x1, W) - 6, y0 + 9, size, 'right') // Edgewise's zones: named at the pane's right edge, clear of the bars
      else if (text) label(ctx, text, color(pr, 'textColor', 'textcolor'), Math.max(x0, 0) + 6, y0 + 10, size)
      return
    }
    case 'LineToolFibRetracement': {
      if (!a || !b) return
      const [p1, p2] = pr.reverse === true ? [pts[1], pts[0]] : [pts[0], pts[1]] // level 0 sits on the second point, 1 on the first
      const x0 = pr.extendLinesLeft === true ? -50 : Math.min(a.x, b.x), x1 = pr.extendLines === true ? W + 50 : Math.max(a.x, b.x)
      const trend = pr.trendline as Props | undefined
      if (trend?.visible !== false && trend) { ctx.strokeStyle = color(trend, 'color'); ctx.lineWidth = number(trend, ['linewidth'], 1); ctx.setLineDash(DASH[number(trend, ['linestyle'], 2)] ?? []); line(a, b) }
      for (const [k, v] of Object.entries(pr)) {
        if (!/^level\d+$/.test(k) || !Array.isArray(v) || v[2] === false) continue
        const [coeff, col] = v as [number, string]
        const price = p2.price + (p1.price - p2.price) * coeff
        const y = pt({ t: p1.t, price })?.y
        if (y === undefined) continue
        ctx.strokeStyle = col; ctx.lineWidth = 1; ctx.setLineDash([]); line({ x: x0, y }, { x: x1, y })
        if (pr.showText !== false) label(ctx, `${coeff}${pr.showPrices === false ? '' : ` (${price.toFixed(dec)})`}`, col, Math.max(x0, 0) + 4, y - 7, 11)
      }
      return
    }
    case 'LineToolParallelChannel': {
      const c2 = pt(pts[2])
      if (!a || !b || !c2 || b.x === a.x) return
      const shift = c2.y - (a.y + ((b.y - a.y) / (b.x - a.x)) * (c2.x - a.x)) // the second rail, in pixels below or above the first
      const [l, r] = stretch(a, b, pr.extendLeft === true, pr.extendRight === true, W)
      const lower = { l: { x: l.x, y: l.y + shift }, r: { x: r.x, y: r.y + shift } }
      if (pr.fillBackground !== false && typeof pr.backgroundColor === 'string') {
        ctx.fillStyle = pr.backgroundColor; ctx.beginPath(); ctx.moveTo(l.x, l.y); ctx.lineTo(r.x, r.y); ctx.lineTo(lower.r.x, lower.r.y); ctx.lineTo(lower.l.x, lower.l.y); ctx.closePath(); ctx.fill()
      }
      const levels = Object.entries(pr).filter(([k, v]) => /^level\d+$/.test(k) && v && typeof v === 'object' && (v as Props).visible !== false) as [string, Props][]
      for (const [, lv] of levels.length ? levels : [['', { coeff: 0, color: FALLBACK }], ['', { coeff: 1, color: FALLBACK }]] as [string, Props][]) {
        const k = number(lv, ['coeff'], 0)
        ctx.strokeStyle = color(lv, 'color'); ctx.lineWidth = number(lv, ['lineWidth'], 1); ctx.setLineDash(DASH[number(lv, ['lineStyle'], 0)] ?? [])
        line({ x: l.x, y: l.y + shift * k }, { x: r.x, y: r.y + shift * k })
      }
      return
    }
    case 'LineToolRiskRewardLong':
    case 'LineToolRiskRewardShort': {
      const right = pt(pts[1])
      if (!a || !right || !tick) return
      const long = s.tool === 'LineToolRiskRewardLong'
      const stopTicks = number(pr, ['stopLevel'], 0), profitTicks = number(pr, ['profitLevel'], 0)
      const entry = pts[0].price, sgn = long ? 1 : -1
      const yOf = (price: number) => pt({ t: pts[0].t, price })?.y
      const yS = yOf(entry - sgn * stopTicks * tick), yT = yOf(entry + sgn * profitTicks * tick)
      if (yS === undefined || yT === undefined) return
      const x0 = Math.min(a.x, right.x), x1 = Math.max(a.x, right.x), w = x1 - x0
      ctx.fillStyle = color(pr, 'profitBackground'); ctx.fillRect(x0, Math.min(a.y, yT), w, Math.abs(yT - a.y))
      ctx.fillStyle = color(pr, 'stopBackground'); ctx.fillRect(x0, Math.min(a.y, yS), w, Math.abs(yS - a.y))
      stroke(ctx, pr); line({ x: x0, y: a.y }, { x: x1, y: a.y })
      if (pr.showPriceLabels !== false) {
        const col = color(pr, 'textcolor'), size = number(pr, ['fontsize'], 12)
        const pct = (price: number) => `${price >= entry ? '+' : '-'}${(Math.abs(price - entry) / entry * 100).toFixed(2)}%`
        const tP = entry + sgn * profitTicks * tick, sP = entry - sgn * stopTicks * tick
        label(ctx, `Target ${tP.toFixed(dec)} (${pct(tP)})`, col, x0 + w / 2, yT + (yT < a.y ? 10 : -10), size, 'center')
        label(ctx, `Stop ${sP.toFixed(dec)} (${pct(sP)})`, col, x0 + w / 2, yS + (yS < a.y ? 10 : -10), size, 'center')
        if (stopTicks) label(ctx, `R:R ${(profitTicks / stopTicks).toFixed(2)}`, col, x0 + w / 2, a.y + (yS > a.y ? -9 : 9), size, 'center')
      }
      return
    }
    case 'LineToolBrush':
    case 'LineToolPath':
    case 'LineToolElliottImpulse':
    case 'LineToolElliottCorrection': {
      const ps = pts.map((q) => pt(q))
      ctx.beginPath()
      let pen = false
      for (const p of ps) { if (!p) { pen = false; continue } if (pen) ctx.lineTo(p.x, p.y); else ctx.moveTo(p.x, p.y); pen = true }
      stroke(ctx, pr)
      ctx.lineJoin = 'round'; ctx.lineCap = 'round'
      ctx.stroke()
      if (s.tool.startsWith('LineToolElliott')) { // wave labels: 1..5 or A..C, on the outside of each turn
        const names = s.tool === 'LineToolElliottImpulse' ? ['1', '2', '3', '4', '5'] : ['A', 'B', 'C']
        const col = color(pr, 'color', 'linecolor')
        names.forEach((n, k) => {
          const p = ps[k + 1]; if (!p) return
          const before = ps[k], after = ps[k + 2]
          const top = (!before || p.y <= before.y) && (!after || p.y <= after.y)
          label(ctx, n, col, p.x, p.y + (top ? -11 : 11), 13, 'center')
        })
      }
      return
    }
    case 'LineToolPriceRange': {
      if (!a || !b) return
      const x0 = Math.min(a.x, b.x), x1 = Math.max(a.x, b.x), mid = (x0 + x1) / 2
      const y0 = Math.min(a.y, b.y), y1 = Math.max(a.y, b.y)
      if (typeof pr.backgroundColor === 'string' && pr.fillBackground !== false) { ctx.fillStyle = pr.backgroundColor; ctx.fillRect(x0, y0, x1 - x0, y1 - y0) }
      stroke(ctx, pr, ['linecolor', 'color'])
      line({ x: x0, y: a.y }, { x: x1, y: a.y }); line({ x: x0, y: b.y }, { x: x1, y: b.y })
      line({ x: mid, y: a.y }, { x: mid, y: b.y })
      const dir = b.y < a.y ? -1 : 1 // arrowhead at the second price
      ctx.beginPath(); ctx.moveTo(mid - 4, b.y - dir * 7); ctx.lineTo(mid, b.y); ctx.lineTo(mid + 4, b.y - dir * 7); ctx.stroke()
      const dp = pts[1].price - pts[0].price, pct = pts[0].price ? (dp / pts[0].price) * 100 : 0
      label(ctx, `${dp >= 0 ? '+' : ''}${dp.toFixed(dec)} (${dp >= 0 ? '+' : ''}${pct.toFixed(2)}%)`, color(pr, 'textcolor'), mid, (y0 + y1) / 2 + (y1 - y0 > 26 ? 0 : -16), 12, 'center')
      return
    }
    case 'LineToolText': {
      if (!a || !text) return
      label(ctx, text, color(pr, 'color'), a.x, a.y + number(pr, ['dy'], 0), number(pr, ['fontsize'], 12), pr.align === 'center' ? 'center' : 'left') // dy, align: Edgewise's own swing labels
      return
    }
    case 'LineToolCircle': {
      if (!a || !b) return
      ctx.beginPath(); ctx.ellipse(a.x, a.y, Math.max(1, Math.abs(b.x - a.x)), Math.max(1, Math.abs(b.y - a.y)), 0, 0, Math.PI * 2)
      if (pr.fillBackground !== false && typeof pr.backgroundColor === 'string') { ctx.fillStyle = pr.backgroundColor; ctx.fill() }
      stroke(ctx, pr, ['color'], ['linewidth'], ['linestyle']); ctx.stroke()
      return
    }
    case 'LineTool5PointsPattern': {
      // TradingView's XABCD pattern: the legs X-A-B-C-D, the triangles X-A-B and B-C-D filled, and the four ratios on
      // dashed connectors. The brief (src/edgewise/brief/drawings.py) sends `ratios` and `name`; without them the
      // ratios are measured from the points.
      const ps = pts.slice(0, 5).map((q) => pt(q))
      if (ps.length < 5 || ps.some((p) => !p)) return
      const [X, A, B, C, D] = ps as P[]
      if (pr.fillBackground !== false && typeof pr.backgroundColor === 'string') {
        ctx.fillStyle = pr.backgroundColor
        for (const [p, q, r] of [[X, A, B], [B, C, D]]) { ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.lineTo(r.x, r.y); ctx.closePath(); ctx.fill() }
      }
      stroke(ctx, pr, ['color', 'linecolor'])
      ctx.beginPath(); ctx.moveTo(X.x, X.y); for (const p of [A, B, C, D]) ctx.lineTo(p.x, p.y); ctx.stroke()
      const price = pts.map((q) => q.price)
      const leg = (i: number, j: number) => Math.abs(price[j] - price[i])
      const ratio: Record<string, number> = {
        XB: leg(1, 2) / leg(0, 1), AC: leg(2, 3) / leg(1, 2), BD: leg(3, 4) / leg(2, 3), XD: leg(1, 4) / leg(0, 1),
        ...(pr.ratios && typeof pr.ratios === 'object' ? pr.ratios as Record<string, number> : {}),
      }
      const col = color(pr, 'textcolor'), size = number(pr, ['fontsize'], 11)
      const chip = (t: string, x: number, y: number) => { // TradingView's dark label, so it reads over candles
        ctx.setLineDash([]); ctx.font = FONT.replace('12px', `${size}px`)
        const w = ctx.measureText(t).width + 8
        ctx.fillStyle = 'rgba(19, 23, 34, 0.92)'; ctx.fillRect(x - w / 2, y - size / 2 - 3, w, size + 6)
        label(ctx, t, col, x, y, size, 'center')
      }
      for (const [k, p, q] of [['XB', X, B], ['AC', A, C], ['BD', B, D], ['XD', X, D]] as [string, P, P][]) {
        stroke(ctx, pr, ['color', 'linecolor']); ctx.setLineDash(DASH[1]); line(p, q)
        if (Number.isFinite(ratio[k])) chip(ratio[k].toFixed(3), (p.x + q.x) / 2, (p.y + q.y) / 2)
      }
      ;['X', 'A', 'B', 'C', 'D'].forEach((n, i) => {
        const p = (ps as P[])[i], other = (ps as P[])[i === 0 ? 1 : i - 1]
        chip(n, p.x, p.y + (p.y <= other.y ? -13 : 13)) // outside the turn: above a high, below a low
      })
      if (typeof pr.name === 'string' && pr.name) chip(pr.name, D.x + 34, D.y)
      return
    }
  }
}
