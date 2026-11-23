// One series primitive paints everything the trader draws on the chart: trend lines, the measure tool and the
// plan's position box. Horizontal lines are price lines (PriceChart.tsx). Prices and times come from
// drawings.ts and lib/store.ts at paint time, so the primitive never holds a stale copy.
import type {
  IChartApi, IPrimitivePaneRenderer, IPrimitivePaneView, ISeriesApi, ISeriesPrimitive, ISeriesPrimitiveAxisView,
  Logical, SeriesAttachedParameter, SeriesType, Time,
} from 'lightweight-charts'
import type { Candle } from '../api'
import { fmtNum, fmtSigned } from '../lib/format'
import type { PlanDraft } from '../lib/store'
import { draw, drawingsOf, POSITION, type Anchor } from './drawings'
import { barStep, fmtSpan, logicalOfTime } from './geometry'
import { handlePoints, shapeHit, toShape, type ShapeDrawing } from './shapes'
import { paintShape, type PtFn, type ShapeLike } from './tvdrawings'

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

export type Part = 'a' | 'b' | 'line' | 'hline' | 'stop' | 'target' | 'right' | 'body' | `p${number}`
export interface Hit { id: string; part: Part }

interface Px { x: number; y: number }
interface BoxShape {
  x0: number; x1: number; yE: number; yS: number | null; yT: number | null; extra: { y: number; text: string }[]
  tText: string | null; sText: string | null; rr: number | null; selected: boolean
}
interface OwnShape { id: string; shape: ShapeDrawing['shape']; like: ShapeLike; pts: Px[]; selected: boolean }
interface Shapes {
  own: OwnShape[] // the shapes made with the drawing tools (shapes.ts), painted by tvdrawings.ts
  project: PtFn | null
  dec: number
  trends: { id: string; a: Px; b: Px; selected: boolean; handles: boolean }[]
  hlines: { id: string; y: number }[]
  measure: { a: Px; b: Px; text: string; up: boolean } | null
  box: BoxShape | null
}
const EMPTY: Shapes = { own: [], project: null, dec: 2, trends: [], hlines: [], measure: null, box: null }

const num = (v: string) => { const n = Number(v.replace(/,/g, '')); return v.trim() && Number.isFinite(n) && n > 0 ? n : null }

/** Reward to risk from the plan's own numbers; null when the stop or target sits on the wrong side. */
export function rewardRisk(side: 'long' | 'short', entry: number, stop: number | null, target: number | null): number | null {
  if (stop === null || target === null) return null
  const risk = side === 'long' ? entry - stop : stop - entry
  const reward = side === 'long' ? target - entry : entry - target
  return risk > 0 && reward > 0 ? reward / risk : null
}

const segDist = (p: Px, a: Px, b: Px) => {
  const dx = b.x - a.x, dy = b.y - a.y, len = dx * dx + dy * dy
  const t = len ? Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.y - a.y) * dy) / len)) : 0
  return Math.hypot(p.x - (a.x + t * dx), p.y - (a.y + t * dy))
}

export class DrawingsPrimitive implements ISeriesPrimitive<Time> {
  private chart: IChartApi | null = null
  private series: ISeriesApi<SeriesType> | null = null
  private request: (() => void) | null = null
  private shapes: Shapes = EMPTY
  private axis: ISeriesPrimitiveAxisView[] = []
  private readonly view: IPrimitivePaneView

  constructor(private env: Env, private pal: Palette) {
    const self = this
    this.view = {
      zOrder: () => 'top',
      renderer: () => ({ draw: (target) => self.paint(target) } satisfies IPrimitivePaneRenderer),
    }
  }

  attached(p: SeriesAttachedParameter<Time>) { this.chart = p.chart as IChartApi; this.series = p.series; this.request = p.requestUpdate }
  detached() { this.chart = null; this.series = null; this.request = null }
  update() { this.request?.() }
  updateAllViews() { this.shapes = this.compute() }
  paneViews() { return [this.view] }
  priceAxisViews() { return this.axis }

  private compute(): Shapes {
    const chart = this.chart, series = this.series
    const c = this.env.candles()
    if (!chart || !series || !c.length) { this.axis = []; return EMPTY }
    const step = barStep(c), ts = chart.timeScale()
    const x = (l: number) => ts.logicalToCoordinate(l as Logical)
    const px = (a: Anchor): Px | null => {
      const px = x(logicalOfTime(c, a.t, step)), py = series.priceToCoordinate(a.p)
      return px === null || py === null ? null : { x: px, y: py }
    }
    const s = draw.get(), sym = this.env.symbol(), dec = this.env.decimals()
    const out: Shapes = { own: [], project: (q) => (q ? px({ t: q.t, p: q.price }) : null), dec, trends: [], hlines: [], measure: null, box: null }
    const text = (v: number) => fmtNum(v, dec)

    if (!s.hidden) {
      for (const d of drawingsOf(s, sym)) {
        if (d.kind === 'trend') {
          const a = px(d.a), b = px(d.b)
          if (a && b) out.trends.push({ id: d.id, a, b, selected: s.selected === d.id, handles: s.selected === d.id })
        } else if (d.kind === 'hline') {
          const y = series.priceToCoordinate(d.p)
          if (y !== null) out.hlines.push({ id: d.id, y })
        } else {
          const pts = d.pts.map(px)
          if (pts.every((q): q is Px => q !== null)) out.own.push({ id: d.id, shape: d.shape, like: toShape(d), pts, selected: s.selected === d.id })
        }
      }
    }
    if (s.draft?.kind === 'trend' && s.draft.b) {
      const a = px(s.draft.a), b = px(s.draft.b)
      if (a && b) out.trends.push({ id: 'draft', a, b, selected: false, handles: true })
    }
    const sd = s.shapeDraft
    if (sd) { // the shape being drawn: the clicks so far and the pointer
      const anchors = [...sd.pts, ...(sd.cursor ? [sd.cursor] : [])]
      const pts = anchors.map(px)
      if (anchors.length && pts.every((q): q is Px => q !== null)) out.own.push({ id: 'draft', shape: sd.tool, like: toShape({ shape: sd.tool, pts: anchors }, true), pts, selected: true })
    }
    const m = s.draft?.kind === 'measure' && s.draft.b ? { a: s.draft.a, b: s.draft.b } : s.measure
    if (m) {
      const a = px(m.a), b = px(m.b)
      if (a && b) {
        const dp = m.b.p - m.a.p, bars = logicalOfTime(c, m.b.t, step) - logicalOfTime(c, m.a.t, step)
        const pct = m.a.p ? (dp / m.a.p) * 100 : 0
        out.measure = {
          a, b, up: dp >= 0,
          text: `${fmtSigned(dp, dec)} (${fmtSigned(pct, 2)}%) · ${Math.round(Math.abs(bars))} bars · ${fmtSpan(m.b.t - m.a.t)}`,
        }
      }
    }

    // the plan's box: drawn whenever the plan draft has an entry (hidden drawings hide it too)
    const plan = this.env.plan()
    const entry = num(plan.entry), stop = num(plan.stop), targets = plan.targets.flatMap((t) => num(t) ?? [])
    this.axis = []
    if (!s.hidden && entry !== null && (stop !== null || targets.length)) {
      const saved = s.boxes[sym]
      const l0 = logicalOfTime(c, saved?.t ?? c[c.length - 1].t, step)
      const x0 = x(l0), x1 = x(l0 + (saved?.span ?? 12))
      const yE = series.priceToCoordinate(entry)
      const yS = stop === null ? null : series.priceToCoordinate(stop)
      const yT = targets.length ? series.priceToCoordinate(targets[0]) : null
      if (x0 !== null && x1 !== null && yE !== null) {
        const pct = (v: number) => fmtSigned(((v - entry) / entry) * 100, 2) + '%'
        out.box = {
          x0, x1, yE, yS, yT, selected: s.selected === POSITION,
          rr: rewardRisk(plan.side, entry, stop, targets[0] ?? null),
          tText: targets.length ? `Target ${text(targets[0])} (${pct(targets[0])})` : null,
          sText: stop !== null ? `Stop ${text(stop)} (${pct(stop)})` : null,
          extra: targets.slice(1).flatMap((t, i) => { const y = series.priceToCoordinate(t); return y === null ? [] : [{ y, text: `Target ${i + 2} ${text(t)}` }] }),
        }
        const label = (price: number, y: number | null, color: string): ISeriesPrimitiveAxisView => ({
          coordinate: () => y ?? 0, visible: () => y !== null, text: () => text(price), textColor: () => this.pal.text1, backColor: () => color,
        })
        this.axis = [
          label(entry, yE, this.pal.accent),
          ...(stop !== null ? [label(stop, yS, this.pal.down)] : []),
          ...targets.map((t, i) => label(t, i === 0 ? yT : series.priceToCoordinate(t), this.pal.up)),
        ]
      }
    }
    return out
  }

  /** What is under the pointer (pane coordinates), for dragging. Trend lines and horizontals win over the box. */
  hit(x: number, y: number): Hit | null {
    const sh = (this.shapes = this.compute())
    const p = { x, y }
    for (const t of sh.trends) {
      if (t.id === 'draft') continue
      if (Math.hypot(x - t.a.x, y - t.a.y) <= 8) return { id: t.id, part: 'a' }
      if (Math.hypot(x - t.b.x, y - t.b.y) <= 8) return { id: t.id, part: 'b' }
      if (segDist(p, t.a, t.b) <= 6) return { id: t.id, part: 'line' }
    }
    for (const h of sh.hlines) if (Math.abs(y - h.y) <= 5) return { id: h.id, part: 'hline' }
    const W = this.chart?.paneSize().width ?? 0
    for (const o of [...sh.own].reverse()) {
      if (o.id === 'draft' || !sh.project) continue
      const part = shapeHit(o.shape, o.like, o.pts, sh.project, x, y, W)
      if (part) return { id: o.id, part: part as Part }
    }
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
      ctx.font = `12px ${pal.font}`
      ctx.textBaseline = 'middle'

      const pill = (text: string, cx: number, cy: number) => {
        const w = ctx.measureText(text).width + 14, h = 20
        ctx.fillStyle = pal.raised; ctx.strokeStyle = pal.lineStrong; ctx.lineWidth = 1
        ctx.beginPath(); ctx.roundRect(cx - w / 2, cy - h / 2, w, h, 4); ctx.fill(); ctx.stroke()
        ctx.fillStyle = pal.text1; ctx.textAlign = 'center'; ctx.fillText(text, cx, cy + 0.5)
      }
      const dot = (p: Px) => {
        ctx.fillStyle = pal.bg; ctx.strokeStyle = pal.accent; ctx.lineWidth = 2
        ctx.beginPath(); ctx.arc(p.x, p.y, 5, 0, Math.PI * 2); ctx.fill(); ctx.stroke()
      }
      const square = (px: number, py: number, color: string) => {
        ctx.fillStyle = pal.bg; ctx.strokeStyle = color; ctx.lineWidth = 2
        ctx.beginPath(); ctx.rect(px - 4, py - 4, 8, 8); ctx.fill(); ctx.stroke()
      }

      for (const o of sh.own) {
        if (sh.project) paintShape(ctx, o.like, sh.project, mediaSize.width, sh.dec, null)
        ctx.setLineDash([])
        if (o.selected) for (const p of handlePoints(o.shape, o.pts)) dot(p)
      }
      ctx.font = `12px ${pal.font}` // paintShape sets its own sizes
      ctx.textBaseline = 'middle'

      const b = sh.box
      if (b) {
        const w = b.x1 - b.x0
        const zone = (y: number | null, color: string) => {
          if (y === null) return
          ctx.globalAlpha = 0.22; ctx.fillStyle = color
          ctx.fillRect(b.x0, Math.min(b.yE, y), w, Math.abs(y - b.yE))
          ctx.globalAlpha = 1
          ctx.strokeStyle = color; ctx.lineWidth = 1
          ctx.beginPath(); ctx.moveTo(b.x0, y); ctx.lineTo(b.x1, y); ctx.stroke()
        }
        zone(b.yT, pal.up)
        zone(b.yS, pal.down)
        ctx.strokeStyle = pal.accent; ctx.lineWidth = 1
        ctx.beginPath(); ctx.moveTo(b.x0, b.yE); ctx.lineTo(b.x1, b.yE); ctx.stroke()
        ctx.setLineDash([4, 3]); ctx.strokeStyle = pal.up
        for (const e of b.extra) { ctx.beginPath(); ctx.moveTo(b.x0, e.y); ctx.lineTo(b.x1, e.y); ctx.stroke() }
        ctx.setLineDash([])
        ctx.fillStyle = pal.text1; ctx.textAlign = 'left'
        if (b.tText && b.yT !== null && Math.abs(b.yT - b.yE) > 28) ctx.fillText(b.tText, b.x0 + 8, b.yT + (b.yT < b.yE ? 11 : -11))
        if (b.sText && b.yS !== null && Math.abs(b.yS - b.yE) > 28) ctx.fillText(b.sText, b.x0 + 8, b.yS + (b.yS < b.yE ? 11 : -11))
        for (const e of b.extra) ctx.fillText(e.text, b.x0 + 8, e.y - 9)
        pill(b.rr === null ? 'R:R —' : `R:R ${fmtNum(b.rr, 2)}`, b.x0 + w / 2, b.yE)
        if (b.selected) {
          square(b.x1, b.yE, pal.accent)
          if (b.yS !== null) square(b.x1, b.yS, pal.down)
          if (b.yT !== null) square(b.x1, b.yT, pal.up)
        }
      }

      const m = sh.measure
      if (m) {
        const color = m.up ? pal.up : pal.down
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
        pill(m.text, (x0 + x1) / 2, m.up ? y0 - 16 : y1 + 16)
      }

      for (const t of sh.trends) {
        ctx.strokeStyle = pal.accent; ctx.lineWidth = 2
        ctx.beginPath(); ctx.moveTo(t.a.x, t.a.y); ctx.lineTo(t.b.x, t.b.y); ctx.stroke()
        if (t.handles) { dot(t.a); dot(t.b) }
      }
      ctx.restore()
    })
  }
}
