// Painting one drawing from its raw points (unix time, price): Rassam's imported TradingView drawings (tvdrawings.ts)
// and the drawings made here (primitive.ts) share it. Pure canvas code with no store, so tests/patterns.test.ts loads it.
import type { Candle } from '../api'
import { alphaOf, isColor, waveLabel, WAVE_NAMES, withAlpha } from './drawstyle'
import { fmtSpan } from './geometry'
import { fitX } from './labelfit'
import { paintVp, resolveSpan, volumeProfile } from './volprofile'

export type Props = Record<string, unknown>
export interface P { x: number; y: number }
type Ctx = CanvasRenderingContext2D

const DASH: Record<number, number[]> = { 0: [], 1: [2, 3], 2: [6, 4], 3: [10, 6], 4: [2, 8] } // TradingView's line styles
const FONT = '12px -apple-system, BlinkMacSystemFont, "Trebuchet MS", Roboto, sans-serif'
const FALLBACK = '#9598a1'
const compact = (v: number) => new Intl.NumberFormat('en-US', { notation: 'compact', maximumFractionDigits: 2 }).format(v)

export const color = (p: Props, ...keys: string[]) => { for (const k of keys) if (typeof p[k] === 'string' && p[k]) return p[k] as string; return FALLBACK }
const number = (p: Props, keys: string[], d: number) => { for (const k of keys) if (typeof p[k] === 'number') return p[k] as number; return d }

function stroke(ctx: Ctx, p: Props, c = ['linecolor', 'lineColor', 'color'], w = ['linewidth', 'lineWidth'], s = ['linestyle', 'lineStyle']) {
  ctx.strokeStyle = color(p, ...c)
  ctx.lineWidth = Math.max(1, number(p, w, 1))
  ctx.setLineDash(DASH[number(p, s, 0)] ?? [])
}

export { fitX }

const fontFor = (size: number, pr?: Props) => `${pr?.italic === true ? 'italic ' : ''}${pr?.bold === true ? 'bold ' : ''}${FONT.replace('12px', `${size}px`)}`

/** `label`, kept on the visible part of [L, R] (see fitX). */
function labelIn(ctx: Ctx, text: string, col: string, x: number, y: number, size: number, align: CanvasTextAlign, L: number, R: number, W: number, pr?: Props, clear = false) {
  ctx.font = fontFor(size, pr)
  label(ctx, text, col, fitX(x, align, ctx.measureText(text).width, L, R, W), y, size, align, pr, clear)
}

/** Boxes of the zone and level names placed so far in this paint pass (see `label`'s `clear`). */
const placed: { x0: number; x1: number; y0: number; y1: number }[] = []
/** Call at the start of each pass that paints shapes: names are only kept apart from the ones painted before them in the same pass. */
export const resetLabels = () => { placed.length = 0 }

/** `clear`: when the name would land on one painted before it (a zone's "R x9 flip" and a fib level at the same price), step it up or down
 * by a line until it is free; the number in the name still says which level it is. Only for names Lemma adds, never a drawing's own text. */
function label(ctx: Ctx, text: string, col: string, x: number, y: number, size = 12, align: CanvasTextAlign = 'left', pr?: Props, clear = false) {
  ctx.setLineDash([])
  ctx.font = fontFor(size, pr)
  if (clear) {
    const w = ctx.measureText(text).width, h = size + 2, x0 = align === 'right' || align === 'end' ? x - w : align === 'center' ? x - w / 2 : x
    const free = (yy: number) => !placed.some((r) => x0 < r.x1 && x0 + w > r.x0 && yy - h / 2 < r.y1 && yy + h / 2 > r.y0)
    y = [0, h, -h, 2 * h, -2 * h].map((d) => y + d).find(free) ?? y
    placed.push({ x0, x1: x0 + w, y0: y - h / 2, y1: y + h / 2 })
  }
  ctx.fillStyle = col
  ctx.textAlign = align
  ctx.textBaseline = 'middle'
  ctx.fillText(text, x, y)
}

const PAD = 6 // px between a line and its text when the text sits in the line's middle

/** A freehand stroke as one smooth curve: quadratic segments through the midpoints between recorded points. */
export function smoothPath(ctx: Ctx, ps: (P | null)[]) {
  const q = ps.filter((x): x is P => !!x)
  if (!q.length) return
  ctx.moveTo(q[0].x, q[0].y)
  if (q.length < 3) { for (const p of q.slice(1)) ctx.lineTo(p.x, p.y); return }
  for (let i = 1; i < q.length - 1; i++) ctx.quadraticCurveTo(q[i].x, q[i].y, (q[i].x + q[i + 1].x) / 2, (q[i].y + q[i + 1].y) / 2)
  ctx.lineTo(q[q.length - 1].x, q[q.length - 1].y)
}

/** TradingView's arrow end: two open strokes at the tip, not a filled triangle. */
export function openArrow(ctx: Ctx, from: P, tip: P, width: number) {
  const size = 8 + width * 2, ang = Math.atan2(tip.y - from.y, tip.x - from.x)
  ctx.setLineDash([]); ctx.lineWidth = Math.max(1, width); ctx.lineCap = 'round'; ctx.lineJoin = 'round'
  ctx.beginPath()
  ctx.moveTo(tip.x - size * Math.cos(ang - 0.5), tip.y - size * Math.sin(ang - 0.5))
  ctx.lineTo(tip.x, tip.y)
  ctx.lineTo(tip.x - size * Math.cos(ang + 0.5), tip.y - size * Math.sin(ang + 0.5))
  ctx.stroke()
}

/** Text on a line a→b by TradingView's alignment (horzLabelsAlign / vertLabelsAlign), turned with the line. Middle text
 * never sits on the line: Right goes just past the right end, Left just before the left end, Center in a break of the
 * line (`lineGap` gives the break). Top puts it above the line, Bottom below. Nothing is pulled back onto the screen,
 * so a drawing before the loaded bars stays off it, as in TradingView. */
function lineText(ctx: Ctx, text: string, a: P, b: P, pr: Props, col: string, size: number) {
  const [p, q] = a.x <= b.x ? [a, b] : [b, a]
  const h = pr.horzLabelsAlign === 'left' || pr.horzLabelsAlign === 'center' ? pr.horzLabelsAlign : 'right'
  const v = pr.vertLabelsAlign === 'top' || pr.vertLabelsAlign === 'bottom' ? pr.vertLabelsAlign : 'middle'
  const len = Math.hypot(q.x - p.x, q.y - p.y)
  ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(Math.atan2(q.y - p.y, q.x - p.x))
  const mid = v === 'middle'
  const x = h === 'left' ? (mid ? -PAD : 4) : h === 'right' ? (mid ? len + PAD : len - 4) : len / 2
  const align: CanvasTextAlign = h === 'center' ? 'center' : mid ? (h === 'left' ? 'right' : 'left') : h
  label(ctx, text, col, x, v === 'top' ? -(size * 0.7 + 3) : v === 'bottom' ? size * 0.7 + 3 : 0, size, align)
  ctx.restore()
}

/** The break in a line a→b for text centred on it (TradingView's Center + Middle), or null. */
function lineGap(ctx: Ctx, text: string, a: P, b: P, pr: Props, size: number): [P, P] | null {
  if (!text || pr.horzLabelsAlign !== 'center' || (pr.vertLabelsAlign && pr.vertLabelsAlign !== 'middle')) return null
  const len = Math.hypot(b.x - a.x, b.y - a.y)
  ctx.font = FONT.replace('12px', `${size}px`)
  const half = ctx.measureText(text).width / 2 + PAD
  if (len < 1 || half * 2 >= len) return null
  const ux = (b.x - a.x) / len, uy = (b.y - a.y) / len, cx = (a.x + b.x) / 2, cy = (a.y + b.y) / 2
  return [{ x: cx - ux * half, y: cy - uy * half }, { x: cx + ux * half, y: cy + uy * half }]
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


/** Paints one drawing from its raw points. Shared by the TradingView import and the drawings made in Lemma. */
export function paintShape(ctx: Ctx, s: ShapeLike, pt: PtFn, W: number, dec: number, tick: number | null, bars?: Bar[]) {
  const pr = s.props ?? {}
  const pts = s.points
  const a = pt(pts[0]), b = pt(pts[1])
  const line = (p: P, q: P) => { ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.stroke() }
  const text = typeof pr.text === 'string' ? pr.text : ''
  const tsize = number(pr, ['fontsize', 'fontSize'], 12)
  /** l→r, broken where `gap` says (text centred on the line). */
  const lineWithGap = (l: P, r: P, gap: [P, P] | null) => {
    if (!gap) { line(l, r); return }
    const d = (u: P, w: P) => Math.hypot(u.x - w.x, u.y - w.y)
    const [g1, g2] = d(l, gap[0]) <= d(l, gap[1]) ? gap : [gap[1], gap[0]]
    line(l, g1); line(g2, r)
  }

  switch (s.tool) {
    case 'LineToolTrendLine':
    case 'LineToolRay':
    case 'LineToolArrow':
    case 'LineToolExtended':
    case 'LineToolInfoLine': {
      if (!a || !b) return
      stroke(ctx, pr)
      const ext = s.tool === 'LineToolExtended'
      const [l, r] = stretch(a, b, pr.extendLeft === true || ext, pr.extendRight === true || ext || s.tool === 'LineToolRay', W)
      if (s.tool === 'LineToolInfoLine') infoBox(ctx, pts, a, b, pr, dec, bars)
      lineWithGap(l, r, lineGap(ctx, text, a, b, pr, tsize))
      if (pr.rightEnd === 1) openArrow(ctx, a, b, number(pr, ['linewidth'], 1)) // TradingView's ends: 1 is an arrow
      if (pr.leftEnd === 1) openArrow(ctx, b, a, number(pr, ['linewidth'], 1))
      if (text) lineText(ctx, text, a, b, pr, color(pr, 'textcolor'), tsize)
      return
    }
    case 'LineToolHorzLine': {
      if (!a) return
      stroke(ctx, pr)
      const l = { x: -1, y: a.y }, r = { x: W + 1, y: a.y }
      lineWithGap(l, r, lineGap(ctx, text, l, r, pr, tsize))
      if (text) lineText(ctx, text, { x: 6, y: a.y }, { x: W - 6, y: a.y }, { ...pr, vertLabelsAlign: pr.vertLabelsAlign === 'middle' && pr.horzLabelsAlign !== 'center' ? 'top' : pr.vertLabelsAlign }, color(pr, 'textcolor'), tsize) // a full-width line has no end to sit past
      return
    }
    case 'LineToolHorzRay': {
      if (!a) return
      stroke(ctx, pr)
      const r = { x: W + 1, y: a.y }
      lineWithGap(a, r, lineGap(ctx, text, a, r, pr, tsize))
      if (text) lineText(ctx, text, a, { x: W - 6, y: a.y }, { ...pr, vertLabelsAlign: pr.vertLabelsAlign === 'middle' && pr.horzLabelsAlign === 'right' ? 'top' : pr.vertLabelsAlign }, color(pr, 'textcolor'), tsize)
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
      // Lemma's zones: named at the pane's right edge, clear of the bars; inside the top when the box is tall enough,
      // else just above it (in a thin gap box the name used to sit on the box's edge line)
      if (text && pr.textRight === true) labelIn(ctx, text, color(pr, 'textColor', 'textcolor'), Math.min(x1, W) - 6, y1 - y0 >= size + 6 ? y0 + 9 : y0 - size * 0.7 - 2, size, 'right', x0, x1, W, undefined, true)
      else if (text) { // TradingView's alignment: Left / Center / Right inside the box; Top above it, Middle in it, Bottom below it
        const L = Math.min(a.x, b.x), R = Math.max(a.x, b.x), h = pr.horzLabelsAlign // the box's own corners, not the pane edge: the text scrolls off with the box, as in TradingView
        const tx = h === 'left' ? L + 6 : h === 'right' ? R - 6 : (L + R) / 2
        const ty = pr.vertLabelsAlign === 'top' ? y0 - size * 0.7 - 3 : pr.vertLabelsAlign === 'bottom' ? y1 + size * 0.7 + 3 : (y0 + y1) / 2
        labelIn(ctx, text, color(pr, 'textColor', 'textcolor'), tx, ty, size, h === 'left' ? 'left' : h === 'right' ? 'right' : 'center', x0, x1, W)
      }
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
        if (pr.showCoeffs !== false || pr.showPrices !== false) { // beside the level's end, per TradingView's Labels alignment
          const t = `${pr.showCoeffs === false ? '' : coeff}${pr.showPrices === false ? '' : ` (${price.toFixed(dec)})`}`.trim()
          const right = pr.horzLabelsAlign !== 'left'
          const edge = right ? pr.extendLines === true : pr.extendLinesLeft === true // an extended level's label sits inside the pane edge
          const lx = right ? (edge ? W - 4 : x1 + 4) : edge ? 4 : x0 - 4
          const al: CanvasTextAlign = right ? (edge ? 'right' : 'left') : edge ? 'left' : 'right'
          label(ctx, t, col, lx, pr.vertLabelsAlign === 'top' ? y - 7 : pr.vertLabelsAlign === 'bottom' ? y + 7 : y, 11, al, undefined, true)
        }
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
        labelIn(ctx, `Target ${tP.toFixed(dec)} (${pct(tP)})`, col, x0 + w / 2, yT + (yT < a.y ? 10 : -10), size, 'center', x0, x1, W)
        labelIn(ctx, `Stop ${sP.toFixed(dec)} (${pct(sP)})`, col, x0 + w / 2, yS + (yS < a.y ? 10 : -10), size, 'center', x0, x1, W)
        if (stopTicks) labelIn(ctx, `R:R ${(profitTicks / stopTicks).toFixed(2)}`, col, x0 + w / 2, a.y + (yS > a.y ? -9 : 9), size, 'center', x0, x1, W)
      }
      return
    }
    case 'LineToolBrush':
    case 'LineToolPath': {
      const ps = pts.map((q) => pt(q))
      ctx.beginPath()
      if (s.tool === 'LineToolBrush') smoothPath(ctx, ps)
      else {
        let pen = false
        for (const p of ps) { if (!p) { pen = false; continue } if (pen) ctx.lineTo(p.x, p.y); else ctx.moveTo(p.x, p.y); pen = true }
      }
      stroke(ctx, pr)
      ctx.lineJoin = 'round'; ctx.lineCap = 'round'
      ctx.stroke()
      if (s.tool === 'LineToolBrush' || s.tool === 'LineToolPath') { // arrow ends (TradingView: leftEnd / rightEnd 1)
        const q = ps.filter((x): x is P => !!x), n = q.length, back = s.tool === 'LineToolBrush' ? 4 : 1
        if (n > 1 && pr.rightEnd === 1) openArrow(ctx, q[Math.max(0, n - 1 - back)], q[n - 1], number(pr, ['linewidth', 'lineWidth'], 1))
        if (n > 1 && pr.leftEnd === 1) openArrow(ctx, q[Math.min(n - 1, back)], q[0], number(pr, ['linewidth', 'lineWidth'], 1))
      }
      return
    }
    case 'LineToolElliottImpulse':
    case 'LineToolElliottCorrection':
    case 'LineToolElliottTriangle':
    case 'LineToolElliottDoubleCombo':
    case 'LineToolElliottTripleCombo': {
      // the zigzag (TradingView's "Show wave"), then each wave's label outside its turn, written in the degree's notation
      const ps = pts.map((q) => pt(q))
      if (pr.showWave !== false) { stroke(ctx, pr, ['color', 'linecolor']); ctx.lineJoin = 'round'; ctx.lineCap = 'round'; polyline(ctx, ps); ctx.stroke() }
      const col = color(pr, 'color', 'linecolor'), size = number(pr, ['fontsize', 'fontSize'], 12), degree = number(pr, ['degree'], 7)
      ;(WAVE_NAMES[ELLIOTT_KIND[s.tool]] ?? []).forEach((n, k) => {
        const p = ps[k + 1]; if (!p) return
        const { text: t, circle } = waveLabel(n, degree), top = isTop(ps, k + 1)
        const r = size * 0.8, y = p.y + (top ? -1 : 1) * (circle ? r + 5 : size * 0.7 + 4)
        label(ctx, t, col, p.x, y, size, 'center', pr)
        if (circle) { ctx.strokeStyle = col; ctx.lineWidth = 1; ctx.setLineDash([]); ctx.beginPath(); ctx.arc(p.x, y, Math.max(r, ctx.measureText(t).width / 2 + 3), 0, Math.PI * 2); ctx.stroke() }
      })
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
      label(ctx, text, color(pr, 'color'), a.x, a.y + number(pr, ['dy'], 0), number(pr, ['fontsize'], 12), pr.align === 'center' ? 'center' : 'left') // dy, align: Lemma's own swing labels
      return
    }
    case 'LineToolCircle': {
      if (!a || !b) return
      ctx.beginPath(); ctx.ellipse(a.x, a.y, Math.max(1, Math.abs(b.x - a.x)), Math.max(1, Math.abs(b.y - a.y)), 0, 0, Math.PI * 2)
      if (pr.fillBackground !== false && typeof pr.backgroundColor === 'string') { ctx.fillStyle = pr.backgroundColor; ctx.fill() }
      stroke(ctx, pr, ['color'], ['linewidth'], ['linestyle']); ctx.stroke()
      return
    }
    case 'LineTool5PointsPattern':
    case 'LineToolCypherPattern':
    case 'LineToolABCD':
    case 'LineToolThreeDrivers': {
      // TradingView's harmonic patterns: the legs, X-A-B and B-C-D filled (XABCD, Cypher), each ratio on a dashed connector
      // and the point names on chips. The brief (src/lemma/brief/drawings.py) sends `ratios` and `name` for its XABCD;
      // otherwise the ratios are measured from the points. A half-placed pattern shows what its points so far allow.
      const q = known(pts.map((x) => pt(x)))
      if (!q) return
      const fill = fillOf(pr), names = POINT_NAMES[s.tool] ?? []
      if ((s.tool === 'LineTool5PointsPattern' || s.tool === 'LineToolCypherPattern') && fill) {
        ctx.fillStyle = fill
        for (const tri of [q.slice(0, 3), q.slice(2, 5)]) if (tri.length === 3) { ctx.beginPath(); polyline(ctx, tri); ctx.closePath(); ctx.fill() }
      }
      stroke(ctx, pr, ['color', 'linecolor']); ctx.lineJoin = 'round'; ctx.beginPath(); polyline(ctx, q); ctx.stroke()
      const given = s.tool === 'LineTool5PointsPattern' && pr.ratios && typeof pr.ratios === 'object' ? pr.ratios as Record<string, number> : {}
      for (const r of patternRatios(s.tool, pts.map((x) => x.price))) {
        const p = q[r.from], e = q[r.to]
        stroke(ctx, pr, ['color', 'linecolor']); ctx.lineWidth = 1; ctx.setLineDash(DASH[2]); line(p, e)
        const key = `${names[r.from] ?? ''}${names[r.to] ?? ''}` // XB, AC, BD, XD
        const v = Number.isFinite(given[key]) ? given[key] : r.v
        if (Number.isFinite(v)) chip(ctx, v.toFixed(3), (p.x + e.x) / 2, (p.y + e.y) / 2, pr)
      }
      pointLabels(ctx, q, s.tool === 'LineToolThreeDrivers' ? DRIVES : names, pr)
      if (typeof pr.name === 'string' && pr.name && q.length === 5) chip(ctx, pr.name, q[4].x + 34, q[4].y, pr)
      return
    }
    case 'LineToolHeadAndShoulders': {
      // 7 points: start, left shoulder, trough, head, trough, right shoulder, end. The neckline runs through the two troughs
      // and on to where the outer legs cross it; the shoulders and the head are filled down (or up) to it.
      const q = known(pts.map((x) => pt(x)))
      if (!q) return
      const fill = fillOf(pr)
      if (q.length >= 5) {
        const [n1, n2] = [q[2], q[4]], on = (x: number): P => ({ x, y: lineY(n1, n2, x) })
        const L = lineMeet(q[0], q[1], n1, n2, true) ?? on(q[0].x)
        const last = q[q.length - 1], R = q.length >= 7 ? lineMeet(q[5], q[6], n1, n2, true) ?? on(last.x) : on(Math.max(n2.x, last.x))
        if (fill) {
          ctx.fillStyle = fill
          for (const poly of [[L, q[1], q[2]], [q[2], q[3], q[4]], q.length >= 6 ? [q[4], q[5], R] : []]) {
            if (poly.length === 3) { ctx.beginPath(); polyline(ctx, poly); ctx.closePath(); ctx.fill() }
          }
        }
        stroke(ctx, pr, ['color', 'linecolor']); line(L, R)
      }
      stroke(ctx, pr, ['color', 'linecolor']); ctx.lineJoin = 'round'; ctx.beginPath(); polyline(ctx, q); ctx.stroke()
      const names = ['', 'Left Shoulder', '', 'Head', '', 'Right Shoulder', '']
      const neck = q.length >= 5 ? [q[2], q[4]] : null
      names.forEach((n, i) => {
        const p = q[i]; if (!n || !p) return
        const top = neck ? p.y <= lineY(neck[0], neck[1], p.x) : isTop(q, i)
        chip(ctx, n, p.x, p.y + (top ? -1 : 1) * (number(pr, ['fontsize'], 12) / 2 + 10), pr)
      })
      return
    }
    case 'LineToolTrianglePattern': {
      // A B C D: the upper side through A and C, the lower through B and D, both run on to the apex when it lies ahead
      const q = known(pts.map((x) => pt(x)))
      if (!q) return
      if (q.length === 4) {
        const [A, B, C, D] = q
        const apex = lineMeet(A, C, B, D, false), right = Math.max(C.x, D.x), left = Math.min(A.x, B.x)
        const x1 = apex && apex.x > right && apex.x < W + 2000 ? apex.x : right
        const u0 = { x: left, y: lineY(A, C, left) }, u1 = { x: x1, y: lineY(A, C, x1) }, l0 = { x: left, y: lineY(B, D, left) }, l1 = { x: x1, y: lineY(B, D, x1) }
        const fill = fillOf(pr)
        if (fill) { ctx.fillStyle = fill; ctx.beginPath(); polyline(ctx, [u0, u1, l1, l0]); ctx.closePath(); ctx.fill() }
        stroke(ctx, pr, ['color', 'linecolor']); line(u0, u1); line(l0, l1)
      }
      stroke(ctx, pr, ['color', 'linecolor']); ctx.lineJoin = 'round'; ctx.beginPath(); polyline(ctx, q); ctx.stroke()
      pointLabels(ctx, q, ['A', 'B', 'C', 'D'], pr)
      return
    }
    case 'LineToolVertLine': { // the date tag on the time axis is primitive.ts's (drawings made here)
      if (!a) return
      stroke(ctx, pr)
      line({ x: a.x, y: -1e4 }, { x: a.x, y: 1e4 })
      return
    }
    case 'LineToolCrossLine': {
      if (!a) return
      stroke(ctx, pr)
      line({ x: a.x, y: -1e4 }, { x: a.x, y: 1e4 }); line({ x: -1, y: a.y }, { x: W + 1, y: a.y })
      return
    }
    case 'LineToolDisjointAngle': {
      // points 1-2 are one side; the other starts at point 3's price on point 1's bar and slopes the opposite way
      const c3 = pt(pts[2])
      if (!a || !b) return
      stroke(ctx, pr); line(a, b)
      if (!c3) return
      const p = { x: a.x, y: c3.y }, q = { x: b.x, y: c3.y - (b.y - a.y) }, fill = fillOf(pr)
      if (fill) { ctx.fillStyle = fill; ctx.beginPath(); polyline(ctx, [a, b, q, p]); ctx.closePath(); ctx.fill() }
      stroke(ctx, pr); line(p, q)
      return
    }
    case 'LineToolCircleLines': { // cyclic lines: a vertical line every (point 2 - point 1) bars, across the chart
      if (!a || !b) return
      stroke(ctx, pr)
      for (const x of cycleXs(a.x, b.x - a.x, W)) line({ x, y: -1e4 }, { x, y: 1e4 })
      return
    }
    case 'LineToolTimeCycles': { // half ellipses (point 2 - point 1) bars wide, as high as the price difference, end to end
      if (!a || !b) return
      const rx = Math.abs(b.x - a.x) / 2, ry = Math.abs(b.y - a.y) || rx, up = b.y <= a.y, fill = fillOf(pr)
      if (rx < 0.5) return
      stroke(ctx, pr)
      for (const x of cycleXs(Math.min(a.x, b.x), 2 * rx, W)) {
        ctx.beginPath(); ctx.ellipse(x + rx, a.y, rx, ry, 0, up ? Math.PI : 0, up ? 2 * Math.PI : Math.PI)
        if (fill) { ctx.fillStyle = fill; ctx.fill() }
        ctx.stroke()
      }
      return
    }
    case 'LineToolSineLine': { // through both points: a crest on one, a trough on the other, half a period apart
      if (!a || !b) return
      stroke(ctx, pr)
      if (Math.abs(b.x - a.x) < 1) { line(a, b); return }
      ctx.beginPath()
      for (let x = -10; x <= W + 10; x += 2) { const y = sineY(x, a, b); if (x === -10) ctx.moveTo(x, y); else ctx.lineTo(x, y) }
      ctx.stroke()
      return
    }
    // ── read-only: tools Rassam used in TradingView that Lemma draws but does not make ──
    case 'LineToolTriangle': {
      const q = known(pts.map((x) => pt(x)))
      if (!q) return
      const fill = fillOf(pr)
      ctx.beginPath(); polyline(ctx, q); ctx.closePath()
      if (fill && q.length === 3) { ctx.fillStyle = fill; ctx.fill() }
      stroke(ctx, pr, ['color', 'linecolor']); ctx.stroke()
      return
    }
    case 'LineToolArc': { // the chord ends are points 1 and 2; the arc bulges through point 3
      const c3 = pt(pts[2])
      if (!a || !b) return
      stroke(ctx, pr, ['color', 'linecolor'])
      const circ = c3 ? circleThrough(a, c3, b) : null
      if (!circ || !c3) { line(a, b); return }
      const ang = (p: P) => Math.atan2(p.y - circ.y, p.x - circ.x)
      const s0 = ang(a), s1 = ang(b), mid = ang(c3), norm = (v: number) => ((v % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI)
      const ccw = norm(mid - s0) > norm(s1 - s0) // going clockwise from a reaches b before point 3: go the other way
      ctx.beginPath(); ctx.arc(circ.x, circ.y, circ.r, s0, s1, ccw)
      const fill = fillOf(pr)
      if (fill) { ctx.fillStyle = fill; ctx.fill() }
      ctx.stroke()
      return
    }
    case 'LineToolBezierQuadro': { // start, end, then the control point
      const c3 = pt(pts[2])
      if (!a || !b) return
      stroke(ctx, pr)
      ctx.beginPath(); ctx.moveTo(a.x, a.y)
      if (c3) ctx.quadraticCurveTo(c3.x, c3.y, b.x, b.y); else ctx.lineTo(b.x, b.y)
      const fill = fillOf(pr)
      if (fill && c3) { ctx.fillStyle = fill; ctx.fill() }
      ctx.stroke()
      if (pr.rightEnd === 1 && c3) openArrow(ctx, c3, b, number(pr, ['linewidth'], 1))
      if (pr.leftEnd === 1 && c3) openArrow(ctx, c3, a, number(pr, ['linewidth'], 1))
      return
    }
    case 'LineToolTrendAngle': { // the line, a dashed level from its start, the arc between and the angle in degrees
      if (!a || !b) return
      stroke(ctx, pr)
      line(a, b)
      const len = Math.max(30, Math.min(80, Math.abs(b.x - a.x))), dir = b.x >= a.x ? 1 : -1
      ctx.setLineDash(DASH[2]); line(a, { x: a.x + dir * len, y: a.y }); ctx.setLineDash([])
      const deg = angleOf(a, b), r = len * 0.6, t = Math.atan2(b.y - a.y, b.x - a.x), base = dir > 0 ? 0 : Math.PI
      ctx.beginPath(); ctx.arc(a.x, a.y, r, Math.min(base, t), Math.max(base, t)); ctx.stroke()
      label(ctx, `${deg.toFixed(0)}°`, color(pr, 'textcolor', 'linecolor'), a.x + dir * (r + 6), a.y + (b.y < a.y ? -8 : 8), number(pr, ['fontsize'], 12), dir > 0 ? 'left' : 'right', pr)
      return
    }
    case 'LineToolFlatBottom': { // points 1 and 2 are the sloped side; point 3's price is the flat side, over the same bars
      const c3 = pt(pts[2])
      if (!a || !b) return
      stroke(ctx, pr)
      line(a, b)
      if (!c3) return
      const fa = { x: a.x, y: c3.y }, fb = { x: b.x, y: c3.y }, fill = fillOf(pr)
      if (fill) { ctx.fillStyle = fill; ctx.beginPath(); polyline(ctx, [a, b, fb, fa]); ctx.closePath(); ctx.fill() }
      stroke(ctx, pr); line(fa, fb)
      return
    }
    case 'LineToolArrowMarkUp':
    case 'LineToolArrowMarkDown': { // a filled arrow with its tip on the point, and its text beyond the tail
      if (!a) return
      const up = s.tool === 'LineToolArrowMarkUp', dir = up ? 1 : -1, col = color(pr, 'arrowColor', 'color')
      ctx.fillStyle = col; ctx.beginPath()
      polyline(ctx, [a, { x: a.x + 9, y: a.y + dir * 10 }, { x: a.x + 3.5, y: a.y + dir * 10 }, { x: a.x + 3.5, y: a.y + dir * 22 },
        { x: a.x - 3.5, y: a.y + dir * 22 }, { x: a.x - 3.5, y: a.y + dir * 10 }, { x: a.x - 9, y: a.y + dir * 10 }])
      ctx.closePath(); ctx.fill()
      if (pr.showLabel !== false && text) label(ctx, text, color(pr, 'color'), a.x, a.y + dir * (30 + tsize / 2), tsize, 'center', pr)
      return
    }
    case 'LineToolTrendBasedFibExtension': {
      // levels at point 3 plus coeff x (point 2 - point 1), across the three points; the trend line dashed through all three
      const c3 = pt(pts[2])
      if (!a || !b) return
      const trend = pr.trendline as Props | undefined
      if (trend?.visible !== false) {
        ctx.strokeStyle = trend ? color(trend, 'color') : FALLBACK; ctx.lineWidth = trend ? number(trend, ['linewidth'], 1) : 1
        ctx.setLineDash(DASH[trend ? number(trend, ['linestyle'], 2) : 2] ?? []); ctx.beginPath(); polyline(ctx, c3 ? [a, b, c3] : [a, b]); ctx.stroke()
      }
      if (!c3) return
      const xs = [a.x, b.x, c3.x], x0 = pr.extendLinesLeft === true ? -50 : Math.min(...xs), x1 = pr.extendLines === true ? W + 50 : Math.max(...xs)
      const ls = (pr.levelsStyle ?? {}) as Props, lw = number(ls, ['linewidth'], 1), lDash = DASH[number(ls, ['linestyle'], 0)] ?? []
      for (const [k, v] of Object.entries(pr)) {
        if (!/^level\d+$/.test(k) || !Array.isArray(v) || v[2] === false) continue
        const [coeff, col] = v as [number, string]
        const price = pts[2].price + (pts[1].price - pts[0].price) * coeff, y = pt({ t: pts[2].t, price })?.y
        if (y === undefined) continue
        ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.setLineDash(lDash); line({ x: x0, y }, { x: x1, y })
        if (pr.showCoeffs !== false || pr.showPrices !== false) {
          const t = `${pr.showCoeffs === false ? '' : coeff}${pr.showPrices === false ? '' : ` (${price.toFixed(dec)})`}`.trim()
          const right = pr.horzLabelsAlign === 'right'
          label(ctx, t, col, right ? x1 + 4 : x0 - 4, y, number(pr, ['labelFontSize'], 11), right ? 'left' : 'right', undefined, true)
        }
      }
      return
    }
    case 'LineToolRegressionTrend': {
      // linear regression of the closes from the first point's bar to the second's (none after it), with the deviation
      // bands TradingView's inputs ask for and Pearson's R under the start
      if (!a || !b || !bars?.length) return
      const inp = (pr.inputs ?? {}) as Props, sty = (pr.styles ?? {}) as Props
      const reg = regression(bars, pts[0].t, pts[1].t)
      if (!reg) return
      const up = number(inp, ['upper diviation'], 2), lo = number(inp, ['lower diviation'], -2)
      const at = (t: number, price: number) => pt({ t, price })
      const band = (k: number) => [at(reg.t0, reg.start + k * reg.sd), at(reg.t1, reg.end + k * reg.sd)] as const
      const ext = sty.extendLines === true
      const seg = (st: Props | undefined, k: number, fallback: string) => {
        const [p, q] = band(k); if (!p || !q) return null
        ctx.strokeStyle = st ? color(st, 'color') : fallback; ctx.lineWidth = st ? number(st, ['linewidth'], 1) : 1; ctx.setLineDash(DASH[st ? number(st, ['linestyle'], 0) : 0] ?? [])
        const [l, r] = stretch(p, q, false, ext, W); line(l, r)
        return [l, r] as const
      }
      const tr = number(sty, ['transparency'], 70), upSt = sty.upLine as Props | undefined, dnSt = sty.downLine as Props | undefined
      const [bu, bd] = [band(inp['use upper diviation'] === false ? 0 : up), band(inp['use lower diviation'] === false ? 0 : lo)]
      if (bu[0] && bu[1] && bd[0] && bd[1]) {
        ctx.fillStyle = withAlpha(upSt ? color(upSt, 'color') : '#2962FF', Math.max(0.03, ((100 - tr) / 100) * 0.3))
        ctx.beginPath(); polyline(ctx, [bu[0], bu[1], bd[1], bd[0]]); ctx.closePath(); ctx.fill()
      }
      if (inp['use upper diviation'] !== false) seg(upSt, up, '#2962FF')
      if (inp['use lower diviation'] !== false) seg(dnSt, lo, '#2962FF')
      seg(sty.baseLine as Props | undefined, 0, '#F23645')
      const low = bd[0]
      if (sty.showPearsons !== false && low && Number.isFinite(reg.r)) label(ctx, reg.r.toFixed(3), color((sty.baseLine ?? {}) as Props, 'color'), low.x, low.y + 12, 12, 'left')
      return
    }
    case 'LineToolPitchfork':
    case 'LineToolSchiffPitchfork':
    case 'LineToolSchiffPitchfork2':
    case 'LineToolInsidePitchfork': {
      const c3 = pt(pts[2])
      if (!a || !b) return
      if (!c3) { stroke(ctx, pr, ['color', 'linecolor']); line(a, b); return }
      const style = s.tool === 'LineToolSchiffPitchfork' ? 1 : s.tool === 'LineToolSchiffPitchfork2' ? 2 : s.tool === 'LineToolInsidePitchfork' ? 3 : number(pr, ['style'], 0)
      const g = pitchfork(style, a, b, c3)
      const levels = Object.entries(pr).filter(([k, v]) => /^level\d+$/.test(k) && Array.isArray(v) && v[2] !== false).map(([, v]) => v as [number, string, boolean, number?, number?])
      const lv = (levels.length ? levels : [[1, '#2962FF', true, 0, 1]] as [number, string, boolean, number, number][]).sort((p, q) => p[0] - q[0])
      const rayEnd = (p: P): P => {
        const t = Math.abs(g.dir.x) < 1e-6 ? 20 : Math.max(0, ((g.dir.x > 0 ? W + 50 : -50) - p.x) / g.dir.x)
        return { x: p.x + g.dir.x * t, y: p.y + g.dir.y * t }
      }
      const back = (p: P): P => (pr.extendLines === true ? { x: p.x - g.dir.x * 1e3, y: p.y - g.dir.y * 1e3 } : p)
      const fill = pr.fillBackground !== false
      const tr = number(pr, ['transparency'], 80)
      for (const side of [g.left, g.right]) {
        let prev: P = g.mid
        for (const [k, col, , dash, width] of lv) {
          const p = side(k)
          if (fill) { ctx.fillStyle = withAlpha(col, (100 - tr) / 100); ctx.beginPath(); polyline(ctx, [prev, rayEnd(prev), rayEnd(p), p]); ctx.closePath(); ctx.fill() }
          ctx.strokeStyle = col; ctx.lineWidth = width ?? 1; ctx.setLineDash(DASH[dash ?? 0] ?? []); line(back(p), rayEnd(p))
          prev = p
        }
      }
      const med = (pr.median ?? {}) as Props
      if (med.visible !== false) { ctx.strokeStyle = color(med, 'color'); ctx.lineWidth = number(med, ['linewidth'], 1); ctx.setLineDash(DASH[number(med, ['linestyle'], 0)] ?? []); line(back(g.start), rayEnd(g.start)) }
      const outer = lv[lv.length - 1]
      ctx.strokeStyle = outer[1]; ctx.lineWidth = 1; ctx.setLineDash([]); line(b, c3)
      if (style !== 0) { ctx.setLineDash(DASH[2]); line(a, g.start) }
      return
    }
    default: paintMore(ctx, s, pt, W, dec, bars)
  }
}

// ── Fibonacci, Gann, forecasting, volume, measurers, shapes, notes, content ──
// TradingView's other tools. Their geometry follows TradingView's drawings as far as its help pages describe them; where
// they say nothing (fib circles' centre, the Gann square's arcs) the choice is noted at the case. Checked by eye against
// TradingView, not pixel for pixel (2026-11-27).

/** A bar as paintShape may get it: the import passes whole candles, the tests sometimes only closes. */
export type Bar = { t: number; c: number; o?: number; h?: number; l?: number; v?: number }
export interface Lv { v: number; color: string; width: number; dash: number }
/** A tool's visible levels, sorted: TradingView's `levelN` as [coeff, colour, visible, linestyle, linewidth] or as objects. */
export function levelList(pr: Props, prefix = 'level'): Lv[] {
  const re = new RegExp(`^${prefix}\\d+$`), out: Lv[] = []
  for (const [k, v] of Object.entries(pr)) {
    if (!re.test(k)) continue
    const r: Props | null = Array.isArray(v) ? { coeff: v[0], color: v[1], visible: v[2], linestyle: v[3], linewidth: v[4] } : v && typeof v === 'object' ? v as Props : null
    if (!r || r.visible === false || typeof r.coeff !== 'number' || !Number.isFinite(r.coeff)) continue
    out.push({ v: r.coeff, color: typeof r.color === 'string' ? r.color : FALLBACK, width: typeof r.linewidth === 'number' ? r.linewidth : typeof r.lineWidth === 'number' ? r.lineWidth : 0, dash: typeof r.linestyle === 'number' ? r.linestyle : 0 })
  }
  return out.sort((p, q) => p.v - q.v)
}
const alphaFrom = (pr: Props, d = 0.2) => (typeof pr.transparency === 'number' ? Math.max(0, Math.min(1, 1 - pr.transparency / 100)) : d)
const dist = (p: P, q: P) => Math.hypot(q.x - p.x, q.y - p.y)
/** From p through q on to the pane edge (W + 50 to the right or -50 to the left); a ray straight up or down stops 2000 px on. */
export function rayTo(p: P, q: P, W: number): P {
  const dx = q.x - p.x, dy = q.y - p.y
  if (Math.abs(dx) < 1e-6) return { x: p.x, y: p.y + Math.sign(dy || 1) * 2000 }
  const t = ((dx > 0 ? W + 50 : -50) - p.x) / dx
  return t > 0 ? { x: p.x + dx * t, y: p.y + dy * t } : q
}
/** Fib time zones: x of each level, `coeff` units of (b - a) from `from` (the first point; trend-based: the third). */
export const zoneXs = (from: number, a: number, b: number, coeffs: number[]) => coeffs.map((k) => from + k * (b - a))
/** TradingView's speed resistance fan from a: a ray through the box edge x = b.x at each price level and one through
 * the edge y = b.y at each time level (level 0 sits on a, 1 on b). `reverse` swaps which end is 0. */
export function fanPoints(a: P, b: P, k: number, reverse: boolean): { price: P; time: P } {
  const [p, q] = reverse ? [b, a] : [a, b]
  return { price: { x: b.x, y: q.y + (p.y - q.y) * k }, time: { x: a.x + (b.x - a.x) * (reverse ? 1 - k : k), y: b.y } }
}
/** A Gann fan ray's far point: the 1x1 runs through b, a v-times steeper (vx1) or 1/v flatter (1xv) ray beside it. */
export const gannPoint = (a: P, b: P, v: number): P => ({ x: b.x, y: a.y + (b.y - a.y) * v })
export const gannName = (v: number) => (v >= 1 ? `${+v.toFixed(3)}x1` : `1x${+(1 / v).toFixed(3)}`)

/** Anchored VWAP from the bar at or after t0 to the last bar, on hlc3 (TradingView's default source), with the volume
 * weighted standard deviation for the bands. Each value uses only the bars up to and including its own (no lookahead). */
export function anchoredVwap(bars: Bar[], t0: number): { t: number; vwap: number; sd: number }[] {
  const out: { t: number; vwap: number; sd: number }[] = []
  let sv = 0, spv = 0, sp2v = 0
  for (const b of bars) {
    if (b.t < t0) continue
    const v = b.v ?? 0, p = ((b.h ?? b.c) + (b.l ?? b.c) + b.c) / 3
    sv += v; spv += p * v; sp2v += p * p * v
    if (!(sv > 0)) continue // no volume yet: no VWAP
    const vw = spv / sv
    out.push({ t: b.t, vwap: vw, sd: Math.sqrt(Math.max(0, sp2v / sv - vw * vw)) })
  }
  return out
}

/** The ghost feed: candles that walk from each clicked point to the next, one per bar (`step` seconds), with small wicks.
 * Deterministic (no random), so a drawing looks the same every time it is painted. */
export function ghostCandles(points: { t: number; price: number }[], step: number): { t: number; o: number; h: number; l: number; c: number }[] {
  const out: { t: number; o: number; h: number; l: number; c: number }[] = []
  if (!(step > 0)) return out
  for (let i = 1; i < points.length; i++) {
    const p = points[i - 1], q = points[i], n = Math.max(1, Math.min(500, Math.round(Math.abs(q.t - p.t) / step)))
    for (let k = 0; k < n; k++) {
      const o = p.price + ((q.price - p.price) * k) / n, c = p.price + ((q.price - p.price) * (k + 1)) / n
      const wick = Math.abs(c - o) * 0.6 + Math.abs(q.price - p.price) * 0.02 * (1 + Math.sin(k * 1.7 + i))
      out.push({ t: p.t + Math.sign(q.t - p.t || 1) * k * step, o, c, h: Math.max(o, c) + wick, l: Math.min(o, c) - wick })
    }
  }
  return out
}

/** The bars pattern: the bars from t0 to t1 (either order), as moves from the first bar's open, laid down from `at`
 * (time and the price the first open lands on), one bar per `step` seconds. */
export function copyBars(bars: Bar[], t0: number, t1: number, at: { t: number; price: number }, step: number) {
  const lo = Math.min(t0, t1), hi = Math.max(t0, t1), src = bars.filter((b) => b.t >= lo && b.t <= hi)
  const base = src[0]?.o ?? src[0]?.c
  if (!src.length || !base) return []
  const k = at.price / base
  return src.map((b, i) => ({ t: at.t + i * step, o: (b.o ?? b.c) * k, h: (b.h ?? b.c) * k, l: (b.l ?? b.c) * k, c: b.c * k }))
}

const barStepOf = (bars?: Bar[]) => {
  if (!bars || bars.length < 2) return 0
  const d: number[] = []
  for (let i = Math.max(1, bars.length - 50); i < bars.length; i++) d.push(bars[i].t - bars[i - 1].t)
  return d.sort((p, q) => p - q)[d.length >> 1]
}

const imageCache = new Map<string, HTMLImageElement>()
/** primitive.ts sets this, so an image that finishes loading gets the chart repainted. */
export const imageLoaded = { notify: () => {} }
function imageOf(src: string): HTMLImageElement | null {
  if (typeof Image === 'undefined') return null
  let img = imageCache.get(src)
  if (!img) { img = new Image(); img.onload = () => imageLoaded.notify(); img.src = src; imageCache.set(src, img) }
  return img.complete && img.naturalWidth > 0 ? img : null
}

/** A box of text: lines on a filled, bordered, rounded box, placed by `anchor` (the box corner or edge at x, y). */
function textBox(ctx: Ctx, lines: string[], x: number, y: number, pr: Props, anchor: 'tl' | 'bl' | 'bc' | 'lc' | 'c', bg: string | null, border: string | null) {
  const size = number(pr, ['fontsize', 'fontSize'], 12), pad = 6, lh = size * 1.3
  ctx.setLineDash([]); ctx.font = `${pr.italic === true ? 'italic ' : ''}${pr.bold === true ? 'bold ' : ''}${FONT.replace('12px', `${size}px`)}`
  const w = Math.max(16, ...lines.map((t) => ctx.measureText(t).width)) + pad * 2, h = lines.length * lh + pad * 2
  const x0 = anchor === 'bc' || anchor === 'c' ? x - w / 2 : x, y0 = anchor === 'bl' || anchor === 'bc' ? y - h : anchor === 'lc' || anchor === 'c' ? y - h / 2 : y
  ctx.beginPath()
  if (typeof ctx.roundRect === 'function') ctx.roundRect(x0, y0, w, h, 4); else ctx.rect(x0, y0, w, h)
  if (bg) { ctx.fillStyle = bg; ctx.fill() }
  if (border) { ctx.strokeStyle = border; ctx.lineWidth = 1; ctx.stroke() }
  lines.forEach((t, i) => label(ctx, t, color(pr, 'textcolor', 'textColor'), x0 + pad, y0 + pad + lh * (i + 0.5), size, 'left', pr))
  return { x: x0, y: y0, w, h }
}
const linesOf = (text: string, fallback: string) => (text || fallback).split('\n').slice(0, 40)

function candles(ctx: Ctx, list: { t: number; o: number; h: number; l: number; c: number }[], pt: PtFn, width: number, up: string, down: string) {
  ctx.setLineDash([]); ctx.lineWidth = 1
  for (const k of list) {
    const o = pt({ t: k.t, price: k.o }), c = pt({ t: k.t, price: k.c }), h = pt({ t: k.t, price: k.h }), l = pt({ t: k.t, price: k.l })
    if (!o || !c || !h || !l) continue
    const col = k.c >= k.o ? up : down
    ctx.strokeStyle = col; ctx.fillStyle = col
    ctx.beginPath(); ctx.moveTo(o.x, h.y); ctx.lineTo(o.x, l.y); ctx.stroke()
    ctx.fillRect(o.x - width / 2, Math.min(o.y, c.y), width, Math.max(1, Math.abs(c.y - o.y)))
  }
}

function paintMore(ctx: Ctx, s: ShapeLike, pt: PtFn, W: number, dec: number, bars?: Bar[]) {
  const pr = s.props ?? {}, pts = s.points
  const a = pt(pts[0]), b = pt(pts[1]), c3 = pt(pts[2])
  const line = (p: P, q: P) => { ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.stroke() }
  const text = typeof pr.text === 'string' ? pr.text : ''
  const size = number(pr, ['fontsize', 'fontSize'], 12)
  const fill = fillOf(pr), main = color(pr, 'linecolor', 'lineColor', 'color'), lw = Math.max(1, number(pr, ['linewidth', 'lineWidth'], 1))
  const lvPen = (l: Lv) => { ctx.strokeStyle = l.color; ctx.lineWidth = l.width || lw; ctx.setLineDash(DASH[l.dash] ?? []) }
  const trend = (ps: P[]) => {
    const t = pr.trendline as Props | undefined
    if (t?.visible === false) return
    ctx.strokeStyle = t ? color(t, 'color') : FALLBACK; ctx.lineWidth = t ? number(t, ['linewidth'], 1) : 1; ctx.setLineDash(DASH[t ? number(t, ['linestyle'], 2) : 2] ?? [])
    ctx.beginPath(); polyline(ctx, ps); ctx.stroke()
  }
  const coeffText = (v: number) => (pr.coeffsAsPercents === true ? `${+(v * 100).toFixed(1)}%` : String(v))
  const bandAlpha = alphaFrom(pr)
  const poly = (ps: (P | null)[], close: boolean, fillWith: string | null) => {
    ctx.beginPath(); polyline(ctx, ps); if (close) ctx.closePath()
    if (fillWith) { ctx.fillStyle = fillWith; ctx.fill() }
  }
  switch (s.tool) {
    // ── Fibonacci ──
    case 'LineToolFibChannel': { // the base line a-b; each level a parallel line, k times the distance to point 3
      if (!a || !b) return
      if (!c3) { trend([a, b]); return }
      const shift = c3.y - lineY(a, b, c3.x), [l, r] = stretch(a, b, pr.extendLinesLeft === true, pr.extendLines === true, W)
      const lv = levelList(pr)
      if (pr.fillBackground !== false) lv.forEach((k, i) => { const n = lv[i + 1]; if (n) poly([{ x: l.x, y: l.y + shift * k.v }, { x: r.x, y: r.y + shift * k.v }, { x: r.x, y: r.y + shift * n.v }, { x: l.x, y: l.y + shift * n.v }], true, withAlpha(n.color, bandAlpha)) })
      for (const k of lv) {
        lvPen(k); line({ x: l.x, y: l.y + shift * k.v }, { x: r.x, y: r.y + shift * k.v })
        if (pr.showCoeffs !== false) label(ctx, coeffText(k.v), k.color, l.x - 4, l.y + shift * k.v, number(pr, ['labelFontSize'], 11), 'right')
      }
      return
    }
    case 'LineToolFibTimeZone':
    case 'LineToolTrendBasedFibTime': { // vertical lines at the levels: from point 1 (time zone) or point 3 (trend-based), in units of 2 - 1
      if (!a || !b) return
      const based = s.tool === 'LineToolTrendBasedFibTime'
      trend(based && c3 ? [a, b, c3] : [a, b])
      const from = based ? c3 : a
      if (!from) return
      const lv = levelList(pr), xs = zoneXs(from.x, a.x, b.x, lv.map((k) => k.v))
      lv.forEach((k, i) => {
        const x = xs[i]; if (x < -50 || x > W + 50) return
        lvPen(k); line({ x, y: -1e4 }, { x, y: 1e4 })
        if (pr.showCoeffs !== false) label(ctx, coeffText(k.v), k.color, x + 4, Math.min(a.y, b.y) - 10, number(pr, ['labelFontSize'], 11), 'left')
      })
      return
    }
    case 'LineToolFibSpeedResistanceFan': {
      if (!a || !b) return
      const lv = levelList(pr, 'hlevel'), rev = pr.reverse === true
      const grid = (pr.grid ?? {}) as Props
      if (grid.visible !== false) { // the box and its level lines
        ctx.strokeStyle = color(grid, 'color'); ctx.lineWidth = number(grid, ['linewidth'], 1); ctx.setLineDash([])
        for (const k of lv) { const f = fanPoints(a, b, k.v, rev); line({ x: a.x, y: f.price.y }, f.price); line({ x: f.time.x, y: a.y }, f.time) }
      }
      const rays = lv.map((k) => ({ k, ...fanPoints(a, b, k.v, rev) }))
      if (pr.fillBackground !== false) rays.forEach((r, i) => { const n = rays[i + 1]; if (n) poly([a, rayTo(a, r.price, W), rayTo(a, n.price, W)], true, withAlpha(n.k.color, bandAlpha)) })
      for (const r of rays) {
        lvPen({ ...r.k, width: lw }); line(a, rayTo(a, r.price, W)); line(a, rayTo(a, r.time, W))
        label(ctx, String(r.k.v), r.k.color, b.x + 4, r.price.y, 11, 'left')
        label(ctx, String(r.k.v), r.k.color, r.time.x, b.y + (b.y >= a.y ? 10 : -10), 11, 'center')
      }
      return
    }
    case 'LineToolPitchfan': { // the pitchfork's tines as rays from point 1
      if (!a || !b) return
      if (!c3) { stroke(ctx, pr); line(a, b); return }
      const g = pitchfork(0, a, b, c3), lv = levelList(pr)
      const ends = [...lv.map((k) => ({ k, p: g.left(k.v) })).reverse(), ...lv.map((k) => ({ k, p: g.right(k.v) }))]
      if (pr.fillBackground !== false) ends.forEach((e, i) => { const n = ends[i + 1]; if (n) poly([a, rayTo(a, e.p, W), rayTo(a, n.p, W)], true, withAlpha(e.k.color, bandAlpha)) })
      for (const e of ends) { lvPen(e.k); line(a, rayTo(a, e.p, W)) }
      const med = (pr.median ?? {}) as Props
      if (med.visible !== false) { ctx.strokeStyle = color(med, 'color'); ctx.lineWidth = number(med, ['linewidth'], 1); ctx.setLineDash(DASH[number(med, ['linestyle'], 0)] ?? []); line(a, rayTo(a, g.mid, W)) }
      ctx.setLineDash([]); ctx.strokeStyle = lv.at(-1)?.color ?? main; ctx.lineWidth = 1; line(b, c3)
      return
    }
    case 'LineToolFibCircles':
    case 'LineToolFibSpeedResistanceArcs': { // circles round point 1 (arcs: the half towards point 2), radius k x |1-2| on screen
      if (!a || !b) return
      trend([a, b])
      const R = dist(a, b), lv = levelList(pr), up = b.y <= a.y, arcs = s.tool === 'LineToolFibSpeedResistanceArcs'
      if (R < 1) return
      lv.forEach((k, i) => {
        const r = Math.abs(k.v) * R
        if (fill && i > 0) { // the ring between this level and the one inside it
          const r0 = Math.abs(lv[i - 1].v) * R
          ctx.beginPath(); ctx.arc(a.x, a.y, r, arcs ? (up ? Math.PI : 0) : 0, arcs ? (up ? 2 * Math.PI : Math.PI) : 2 * Math.PI)
          ctx.arc(a.x, a.y, r0, arcs ? (up ? 2 * Math.PI : Math.PI) : 2 * Math.PI, arcs ? (up ? Math.PI : 0) : 0, true); ctx.closePath()
          ctx.fillStyle = withAlpha(k.color, bandAlpha); ctx.fill()
        }
        lvPen(k); ctx.beginPath(); ctx.arc(a.x, a.y, r, arcs ? (up ? Math.PI : 0) : 0, arcs ? (up ? 2 * Math.PI : Math.PI) : 2 * Math.PI); ctx.stroke()
        if (pr.showCoeffs !== false) label(ctx, coeffText(k.v), k.color, a.x + r + 3, a.y + (up ? -6 : 6), number(pr, ['labelFontSize'], 11), 'left')
      })
      return
    }
    case 'LineToolFibWedge': { // arms from point 1 to points 2 and 3; an arc between them at k x |1-2|
      if (!a || !b) return
      trend(c3 ? [b, a, c3] : [a, b])
      if (!c3) return
      const R = dist(a, b), s0 = Math.atan2(b.y - a.y, b.x - a.x), s1 = Math.atan2(c3.y - a.y, c3.x - a.x)
      const sweep = ((s1 - s0 + 3 * Math.PI) % (2 * Math.PI)) - Math.PI, ccw = sweep < 0
      const lv = levelList(pr)
      lv.forEach((k, i) => {
        const r = Math.abs(k.v) * R
        if (fill && i > 0) {
          ctx.beginPath(); ctx.arc(a.x, a.y, r, s0, s0 + sweep, ccw); ctx.arc(a.x, a.y, Math.abs(lv[i - 1].v) * R, s0 + sweep, s0, !ccw); ctx.closePath()
          ctx.fillStyle = withAlpha(k.color, bandAlpha); ctx.fill()
        }
        lvPen(k); ctx.beginPath(); ctx.arc(a.x, a.y, r, s0, s0 + sweep, ccw); ctx.stroke()
        if (pr.showCoeffs !== false) label(ctx, coeffText(k.v), k.color, a.x + r * Math.cos(s0) + 4, a.y + r * Math.sin(s0), number(pr, ['labelFontSize'], 11), 'left')
      })
      return
    }
    case 'LineToolFibSpiral': { // the golden spiral through point 2 round point 1: the radius grows by phi every quarter turn
      if (!a || !b) return
      const r0 = dist(a, b), th0 = Math.atan2(b.y - a.y, b.x - a.x), k = Math.log((1 + Math.sqrt(5)) / 2) / (Math.PI / 2)
      if (r0 < 1) return
      stroke(ctx, pr); ctx.beginPath()
      let first = true
      for (let th = -6 * Math.PI; th <= 6 * Math.PI; th += Math.PI / 36) {
        const r = r0 * Math.exp(k * th)
        if (r > 4 * (W + 200)) break
        const x = a.x + r * Math.cos(th0 + th), y = a.y + r * Math.sin(th0 + th)
        if (first) { ctx.moveTo(x, y); first = false } else ctx.lineTo(x, y)
      }
      ctx.stroke(); ctx.setLineDash(DASH[2]); line(a, b)
      return
    }
    // ── Gann ──
    case 'LineToolGannComplex':
    case 'LineToolGannSquare':
    case 'LineToolGannFixed': {
      // Gann box: the box with a price and a time grid at the levels. Gann square: the box, its grid, the fans from point 1
      // through the grid on the far edges and quarter arcs. Gann square fixed: the same on a box kept square on screen.
      if (!a || !b) return
      const q = s.tool === 'LineToolGannFixed' ? { x: b.x, y: a.y + Math.sign(b.y - a.y || 1) * Math.abs(b.x - a.x) } : b
      const lv = levelList(pr), X = (k: number) => a.x + (q.x - a.x) * k, Y = (k: number) => a.y + (q.y - a.y) * k
      if (pr.fillBackground !== false) lv.forEach((k, i) => { const n = lv[i + 1]; if (n) { ctx.fillStyle = withAlpha(n.color, bandAlpha); ctx.fillRect(Math.min(a.x, q.x), Math.min(Y(k.v), Y(n.v)), Math.abs(q.x - a.x), Math.abs(Y(n.v) - Y(k.v))) } })
      let lx = -Infinity, ly = -Infinity // the last labels written: a label too close to the one before is left out
      for (const k of lv) {
        lvPen(k); line({ x: a.x, y: Y(k.v) }, { x: q.x, y: Y(k.v) }); line({ x: X(k.v), y: a.y }, { x: X(k.v), y: q.y })
        if (pr.showLabels === false) continue
        if (Math.abs(Y(k.v) - ly) >= 12) { label(ctx, String(k.v), k.color, Math.min(a.x, q.x) - 4, Y(k.v), 10, 'right'); ly = Y(k.v) }
        if (Math.abs(X(k.v) - lx) >= 30) { label(ctx, String(k.v), k.color, X(k.v), Math.min(a.y, q.y) - 8, 10, 'center'); lx = X(k.v) }
      }
      const grid = color(pr, 'gridColor', 'color')
      if (s.tool !== 'LineToolGannComplex') {
        ctx.strokeStyle = grid; ctx.lineWidth = 1; ctx.setLineDash([])
        for (const k of lv) { line(a, { x: q.x, y: Y(k.v) }); line(a, { x: X(k.v), y: q.y }) }
        ctx.save(); ctx.beginPath(); ctx.rect(Math.min(a.x, q.x), Math.min(a.y, q.y), Math.abs(q.x - a.x), Math.abs(q.y - a.y)); ctx.clip() // the arcs stay in the box
        for (const k of lv) { if (k.v > 0) { ctx.beginPath(); ctx.ellipse(a.x, a.y, Math.abs(q.x - a.x) * k.v, Math.abs(q.y - a.y) * k.v, 0, 0, Math.PI * 2); ctx.stroke() } }
        ctx.restore()
      } else { ctx.strokeStyle = grid; ctx.lineWidth = 1; ctx.setLineDash(DASH[2]); line(a, q); line({ x: a.x, y: q.y }, { x: q.x, y: a.y }) }
      return
    }
    case 'LineToolGannFan': {
      if (!a || !b) return
      const lv = levelList(pr), ends = lv.map((k) => ({ k, p: gannPoint(a, b, k.v) }))
      if (pr.fillBackground !== false) ends.forEach((e, i) => { const n = ends[i + 1]; if (n) poly([a, rayTo(a, e.p, W), rayTo(a, n.p, W)], true, withAlpha(n.k.color, bandAlpha)) })
      for (const e of ends) { lvPen(e.k); line(a, rayTo(a, e.p, W)); if (pr.showLabels !== false) label(ctx, gannName(e.k.v), e.k.color, e.p.x + 4, e.p.y, 11, 'left') }
      return
    }
    // ── forecasting ──
    case 'LineToolPrediction': { // the move from point 1 to point 2: the line, both ends ringed, the change in a box at the target
      if (!a || !b) return
      stroke(ctx, pr); line(a, b); openArrow(ctx, a, b, lw)
      for (const p of [a, b]) { ctx.setLineDash([]); ctx.beginPath(); ctx.arc(p.x, p.y, 4, 0, Math.PI * 2); ctx.fillStyle = main; ctx.fill() }
      const dp = pts[1].price - pts[0].price, pct = pts[0].price ? (dp / pts[0].price) * 100 : 0, st = barStepOf(bars)
      const nb = st ? Math.round((pts[1].t - pts[0].t) / st) : null
      textBox(ctx, [`${dp >= 0 ? '+' : ''}${dp.toFixed(dec)} (${dp >= 0 ? '+' : ''}${pct.toFixed(2)}%)`, `${nb === null ? '' : `${nb} bars, `}${fmtSpan(Math.abs(pts[1].t - pts[0].t))}`],
        b.x + 8, b.y, pr, 'lc', fill ?? withAlpha(main, 0.85), null)
      return
    }
    case 'LineToolBarsPattern': { // the bars between points 1 and 2, copied to point 3 (or just after point 2)
      if (!a || !b) return
      const st = barStepOf(bars)
      if (!bars?.length || !st) { stroke(ctx, pr); line(a, b); return }
      const lo = Math.min(pts[0].t, pts[1].t), hi = Math.max(pts[0].t, pts[1].t)
      const src = bars.find((x) => x.t >= lo)
      const at = pts[2] ?? { t: hi + st, price: src?.o ?? src?.c ?? pts[0].price }
      const list = copyBars(bars, lo, hi, at, st)
      const x0 = pt({ t: lo, price: pts[0].price }), x1 = pt({ t: lo + st, price: pts[0].price })
      const bw = x0 && x1 ? Math.max(1, Math.abs(x1.x - x0.x) * 0.6) : 3
      ctx.globalAlpha = alphaFrom(pr, 0.5); candles(ctx, list, pt, bw, main, main); ctx.globalAlpha = 1
      ctx.strokeStyle = main; ctx.lineWidth = 1; ctx.setLineDash(DASH[2]); line({ x: a.x, y: a.y }, { x: b.x, y: a.y })
      return
    }
    case 'LineToolGhostFeed': {
      const st = barStepOf(bars) || Math.max(60, Math.abs((pts[1]?.t ?? 0) - pts[0].t) / 10)
      const list = ghostCandles(pts, st), first = pt({ t: pts[0].t, price: pts[0].price }), next = pt({ t: pts[0].t + st, price: pts[0].price })
      const bw = first && next ? Math.max(1, Math.abs(next.x - first.x) * 0.6) : 3
      ctx.globalAlpha = alphaFrom(pr, 0.5); candles(ctx, list, pt, bw, main, withAlpha(main, 0.6)); ctx.globalAlpha = 1
      if (list.length === 0 && a) { ctx.fillStyle = main; ctx.beginPath(); ctx.arc(a.x, a.y, 3, 0, Math.PI * 2); ctx.fill() }
      return
    }
    case 'LineToolProjection': { // a sector round point 1, from point 2 round to point 3 (the shorter way), radius |1-2|
      if (!a || !b) return
      stroke(ctx, pr); line(a, b)
      if (!c3) return
      const r = dist(a, b), s0 = Math.atan2(b.y - a.y, b.x - a.x), s1 = Math.atan2(c3.y - a.y, c3.x - a.x)
      const sweep = ((s1 - s0 + 3 * Math.PI) % (2 * Math.PI)) - Math.PI
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.arc(a.x, a.y, r, s0, s0 + sweep, sweep < 0); ctx.closePath()
      if (fill) { ctx.fillStyle = fill; ctx.fill() }
      stroke(ctx, pr); ctx.stroke()
      return
    }
    // ── volume ──
    case 'LineToolAnchoredVWAP': {
      if (!a || !bars?.length) return
      const vw = anchoredVwap(bars, pts[0].t), bands = levelList(pr)
      if (!vw.length) return
      const at = (k: number) => vw.map((v) => pt({ t: v.t, price: v.vwap + k * v.sd }))
      if (pr.fillBackground !== false && bands[0]) {
        const up = at(bands[0].v), dn = at(-bands[0].v)
        if (up.every(Boolean) && dn.every(Boolean)) { ctx.beginPath(); polyline(ctx, [...up, ...dn.reverse()]); ctx.closePath(); ctx.fillStyle = withAlpha(bands[0].color, bandAlpha); ctx.fill() }
      }
      for (const k of bands) for (const sgn of [1, -1]) { lvPen({ ...k, width: 1 }); ctx.beginPath(); polyline(ctx, at(sgn * k.v)); ctx.stroke() }
      stroke(ctx, pr); ctx.beginPath(); polyline(ctx, at(0)); ctx.stroke()
      return
    }
    case 'LineToolFixedRangeVolumeProfile':
    case 'LineToolAnchoredVolumeProfile': {
      if (!a || !bars?.length) return
      const t0 = pts[0].t, t1 = s.tool === 'LineToolAnchoredVolumeProfile' ? bars[bars.length - 1].t : pts[1]?.t
      if (t1 === undefined) return
      const span = resolveSpan(bars as Candle[], Math.min(t0, t1), Math.max(t0, t1))
      const p = span && bars.every((x) => x.h !== undefined) ? volumeProfile(bars as Candle[], span, Math.round(number(pr, ['rows'], 24)), number(pr, ['valueAreaVolume'], 70)) : null
      const xa = pt({ t: bars[span?.from ?? 0].t, price: pts[0].price }), xb = pt({ t: bars[span?.to ?? 0].t, price: pts[0].price })
      if (!p || !xa || !xb) { stroke(ctx, pr); if (b) line(a, b); return }
      const up = color(pr, 'upColor'), down = color(pr, 'downColor')
      paintVp(ctx, p, Math.min(xa.x, xb.x), Math.max(xa.x, xb.x), (price) => pt({ t: pts[0].t, price })?.y ?? null, {
        width: number(pr, ['rowWidth'], 30), pocWidth: lw, pocLabel: pr.showPoc !== false, box: pr.fillBackground !== false,
        colors: { vaUp: up, vaDown: down, up: withAlpha(up, alphaOf(up) * 0.36), down: withAlpha(down, alphaOf(down) * 0.36), poc: main },
      }, (v) => v.toFixed(dec))
      return
    }
    // ── measurers ──
    case 'LineToolDateRange':
    case 'LineToolDateAndPriceRange': {
      if (!a || !b) return
      const both = s.tool === 'LineToolDateAndPriceRange'
      const x0 = Math.min(a.x, b.x), x1 = Math.max(a.x, b.x), y0 = Math.min(a.y, b.y), y1 = Math.max(a.y, b.y), my = (y0 + y1) / 2, mx = (x0 + x1) / 2
      if (fill) { ctx.fillStyle = fill; ctx.fillRect(x0, y0, x1 - x0, y1 - y0) }
      stroke(ctx, pr)
      if (!both) { line({ x: a.x, y: y0 }, { x: a.x, y: y1 }); line({ x: b.x, y: y0 }, { x: b.x, y: y1 }) }
      line({ x: a.x, y: my }, { x: b.x, y: my }); openArrow(ctx, { x: a.x, y: my }, { x: b.x, y: my }, lw)
      if (both) { stroke(ctx, pr); line({ x: mx, y: a.y }, { x: mx, y: b.y }); openArrow(ctx, { x: mx, y: a.y }, { x: mx, y: b.y }, lw) }
      const st = barStepOf(bars), lo = Math.min(pts[0].t, pts[1].t), hi = Math.max(pts[0].t, pts[1].t)
      const nb = st ? Math.round((hi - lo) / st) : null
      let vol = 0
      for (const k of bars ?? []) if (k.t >= lo && k.t <= hi) vol += k.v ?? 0
      const dp = pts[1].price - pts[0].price, pct = pts[0].price ? (dp / pts[0].price) * 100 : 0
      const lines = [...(both ? [`${dp >= 0 ? '+' : ''}${dp.toFixed(dec)} (${dp >= 0 ? '+' : ''}${pct.toFixed(2)}%)`] : []), `${nb === null ? '' : `${nb} bars, `}${fmtSpan(hi - lo)}`, ...(vol > 0 ? [`Vol ${compact(vol)}`] : [])]
      textBox(ctx, lines, mx, y1 + 8 + (lines.length * size * 1.3 + 12), pr, 'bc', withAlpha(main, 0.9), null)
      return
    }
    // ── brushes, arrows ──
    case 'LineToolHighlighter': { // a wide, see-through marker stroke (5x its width)
      ctx.beginPath(); smoothPath(ctx, pts.map((q) => pt(q)))
      ctx.strokeStyle = main; ctx.lineWidth = lw * 5; ctx.setLineDash([]); ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.stroke()
      return
    }
    case 'LineToolArrowMarker': { // a solid block arrow from point 1 to its tip on point 2, the text at its tail
      if (!a || !b) return
      const len = dist(a, b)
      if (len >= 1) {
        const ux = (b.x - a.x) / len, uy = (b.y - a.y) / len, nx = -uy, ny = ux, head = Math.min(len * 0.6, 22), sw = Math.min(6, head / 3), hw = head * 0.7
        const back = { x: b.x - ux * head, y: b.y - uy * head }
        poly([{ x: a.x + nx * sw, y: a.y + ny * sw }, { x: back.x + nx * sw, y: back.y + ny * sw }, { x: back.x + nx * hw, y: back.y + ny * hw }, b,
          { x: back.x - nx * hw, y: back.y - ny * hw }, { x: back.x - nx * sw, y: back.y - ny * sw }, { x: a.x - nx * sw, y: a.y - ny * sw }], true, main)
      }
      if (text) label(ctx, text, color(pr, 'textcolor', 'textColor'), a.x - (b.x >= a.x ? 6 : -6), a.y, size, b.x >= a.x ? 'right' : 'left', pr)
      return
    }
    // ── shapes ──
    case 'LineToolRotatedRectangle': { // side a-b, the opposite side through point 3's distance from it
      if (!a || !b) return
      const len = dist(a, b)
      if (!c3 || len < 1) { stroke(ctx, pr); line(a, b); return }
      const nx = -(b.y - a.y) / len, ny = (b.x - a.x) / len, d = (c3.x - a.x) * nx + (c3.y - a.y) * ny
      poly([a, b, { x: b.x + nx * d, y: b.y + ny * d }, { x: a.x + nx * d, y: a.y + ny * d }], true, fill)
      stroke(ctx, pr, ['color', 'linecolor']); ctx.stroke()
      return
    }
    case 'LineToolEllipse': { // a-b is the long axis, point 3's distance from it the half short axis
      if (!a || !b) return
      const len = dist(a, b)
      if (!c3 || len < 1) { stroke(ctx, pr); line(a, b); return }
      const nx = -(b.y - a.y) / len, ny = (b.x - a.x) / len, r2 = Math.max(1, Math.abs((c3.x - a.x) * nx + (c3.y - a.y) * ny))
      ctx.beginPath(); ctx.ellipse((a.x + b.x) / 2, (a.y + b.y) / 2, len / 2, r2, Math.atan2(b.y - a.y, b.x - a.x), 0, Math.PI * 2)
      if (fill) { ctx.fillStyle = fill; ctx.fill() }
      stroke(ctx, pr, ['color', 'linecolor']); ctx.stroke()
      return
    }
    case 'LineToolPolyline': {
      const q = pts.map((x) => pt(x))
      poly(q, q.length > 2, q.length > 2 ? fill : null)
      stroke(ctx, pr); ctx.lineJoin = 'round'; ctx.stroke()
      return
    }
    case 'LineToolBezierCubic': { // start, end, then the two control points
      if (!a || !b) return
      const c4 = pt(pts[3])
      stroke(ctx, pr); ctx.beginPath(); ctx.moveTo(a.x, a.y)
      if (c3 && c4) ctx.bezierCurveTo(c3.x, c3.y, c4.x, c4.y, b.x, b.y); else if (c3) ctx.quadraticCurveTo(c3.x, c3.y, b.x, b.y); else ctx.lineTo(b.x, b.y)
      if (fill && c3) { ctx.fillStyle = fill; ctx.fill() }
      ctx.stroke()
      if (pr.rightEnd === 1) openArrow(ctx, c4 ?? c3 ?? a, b, lw)
      if (pr.leftEnd === 1) openArrow(ctx, c3 ?? b, a, lw)
      return
    }
    // ── text and notes ──
    case 'LineToolNote':
    case 'LineToolPin': { // a marker on the point; its text in a box over it while selected (TradingView: on hover)
      if (!a) return
      ctx.setLineDash([]); ctx.fillStyle = color(pr, 'markerColor', 'linecolor', 'color')
      if (s.tool === 'LineToolPin') { // a map pin: a round head, its point on the bar
        ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(a.x - 6, a.y - 12); ctx.arc(a.x, a.y - 16, 7, Math.PI * 0.8, Math.PI * 0.2); ctx.closePath(); ctx.fill()
        ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.arc(a.x, a.y - 16, 2.5, 0, Math.PI * 2); ctx.fill()
      } else { // a note: a square with a folded corner
        ctx.beginPath(); polyline(ctx, [{ x: a.x - 8, y: a.y - 20 }, { x: a.x + 4, y: a.y - 20 }, { x: a.x + 8, y: a.y - 16 }, { x: a.x + 8, y: a.y - 4 }, { x: a.x - 8, y: a.y - 4 }]); ctx.closePath(); ctx.fill()
        ctx.beginPath(); ctx.moveTo(a.x, a.y - 4); ctx.lineTo(a.x, a.y); ctx.strokeStyle = color(pr, 'markerColor', 'linecolor', 'color'); ctx.stroke()
      }
      if (pr.selected === true || pr.alwaysShow === true) textBox(ctx, linesOf(text, s.tool === 'LineToolPin' ? 'Pin' : 'Note'), a.x - 10, a.y - 30, pr, 'bl', fill, color(pr, 'linecolor', 'color'))
      return
    }
    case 'LineToolComment': { // a speech bubble whose tail is on the point
      if (!a) return
      const r = textBox(ctx, linesOf(text, 'Comment'), a.x, a.y - 10, pr, 'bl', fill ?? main, null)
      poly([{ x: a.x, y: a.y }, { x: r.x + 4, y: r.y + r.h - 1 }, { x: r.x + 14, y: r.y + r.h - 1 }], true, fill ?? main)
      return
    }
    case 'LineToolCallout': { // the box at point 2, its pointer on point 1
      if (!a) return
      const at = b ?? { x: a.x + 30, y: a.y - 40 }
      const r = textBox(ctx, linesOf(text, 'Callout'), at.x, at.y, pr, 'lc', fill ?? main, color(pr, 'linecolor', 'color'))
      const cx = Math.max(r.x + 8, Math.min(r.x + r.w - 8, a.x)), cy = a.y < r.y ? r.y : a.y > r.y + r.h ? r.y + r.h : r.y + r.h / 2
      const side = a.y < r.y || a.y > r.y + r.h ? [{ x: cx - 6, y: cy }, { x: cx + 6, y: cy }] : [{ x: a.x < r.x ? r.x : r.x + r.w, y: cy - 6 }, { x: a.x < r.x ? r.x : r.x + r.w, y: cy + 6 }]
      poly([a, ...side], true, fill ?? main)
      return
    }
    case 'LineToolTable': { // rows on lines, cells split by "|" or a tab
      if (!a) return
      const rows = linesOf(text, 'Cell | Cell\nCell | Cell').map((r) => r.split(/\t|\|/).map((c) => c.trim()))
      const sz = size, pad = 6, lh = sz * 1.3 + pad
      ctx.font = FONT.replace('12px', `${sz}px`)
      const ncol = Math.max(...rows.map((r) => r.length)), cw = Array.from({ length: ncol }, (_, j) => Math.max(24, ...rows.map((r) => ctx.measureText(r[j] ?? '').width)) + pad * 2)
      const w = cw.reduce((p, q) => p + q, 0), h = rows.length * lh
      ctx.fillStyle = fill ?? 'rgba(19, 23, 34, 0.9)'; ctx.fillRect(a.x, a.y, w, h)
      stroke(ctx, pr); ctx.strokeRect(a.x, a.y, w, h)
      let x = a.x
      cw.forEach((cwj, j) => { if (j) line({ x, y: a.y }, { x, y: a.y + h }); rows.forEach((r, i) => label(ctx, r[j] ?? '', color(pr, 'textcolor', 'textColor'), x + pad, a.y + lh * (i + 0.5), sz, 'left', pr)); x += cwj })
      rows.forEach((_, i) => { if (i) line({ x: a.x, y: a.y + i * lh }, { x: a.x + w, y: a.y + i * lh }) })
      return
    }
    case 'LineToolPriceNote':
    case 'LineToolPriceLabel': { // the point's price in a label: on a line to point 2 (price note), or just above the point
      if (!a) return
      const price = pts[0].price.toFixed(dec)
      ctx.setLineDash([]); ctx.fillStyle = main; ctx.beginPath(); ctx.arc(a.x, a.y, 3, 0, Math.PI * 2); ctx.fill()
      if (s.tool === 'LineToolPriceNote') {
        const to = b ?? { x: a.x + 40, y: a.y - 30 }
        stroke(ctx, pr); line(a, to)
        textBox(ctx, [text || price], to.x + (to.x >= a.x ? 4 : -4), to.y, pr, 'lc', fill, null)
        return
      }
      const r = textBox(ctx, [text || price], a.x - 4, a.y - 8, pr, 'bl', fill ?? main, null)
      poly([a, { x: r.x + 4, y: r.y + r.h - 1 }, { x: r.x + 12, y: r.y + r.h - 1 }], true, fill ?? main)
      return
    }
    case 'LineToolSignpost': { // a post up from the point with a plate on top
      if (!a) return
      stroke(ctx, pr); line(a, { x: a.x, y: a.y - 46 })
      textBox(ctx, linesOf(text, 'Signpost'), a.x, a.y - 46, pr, 'bc', fill ?? main, null)
      return
    }
    case 'LineToolFlagMark': {
      if (!a) return
      ctx.strokeStyle = main; ctx.lineWidth = 1.5; ctx.setLineDash([]); line(a, { x: a.x, y: a.y - 22 })
      poly([{ x: a.x, y: a.y - 22 }, { x: a.x + 14, y: a.y - 18 }, { x: a.x, y: a.y - 13 }], true, fill ?? main)
      if (text) label(ctx, text, color(pr, 'textcolor', 'textColor'), a.x + 16, a.y - 17, size, 'left', pr)
      return
    }
    // ── content ──
    case 'LineToolImage': {
      if (!a || !b) return
      const x0 = Math.min(a.x, b.x), y0 = Math.min(a.y, b.y), w = Math.abs(b.x - a.x), h = Math.abs(b.y - a.y)
      const img = typeof pr.src === 'string' ? imageOf(pr.src) : null
      if (img) ctx.drawImage(img, x0, y0, w, h)
      else { ctx.fillStyle = 'rgba(120, 123, 134, 0.15)'; ctx.fillRect(x0, y0, w, h); label(ctx, typeof pr.src === 'string' ? 'Loading image' : 'No image: open its settings', FALLBACK, x0 + w / 2, y0 + h / 2, 12, 'center') }
      if (pr.fillBackground === true || !img) { stroke(ctx, pr); ctx.strokeRect(x0, y0, w, h) }
      return
    }
    case 'LineToolTweet':
    case 'LineToolIdea': { // a card: the X post's link (nothing is fetched), or an idea's title and note
      if (!a) return
      const post = s.tool === 'LineToolTweet'
      const lines = post ? ['X post', ...(text ? text.match(/.{1,40}/g) ?? [text] : ['Paste the post link in its settings']), 'Link only: nothing is fetched']
        : ['Idea', ...linesOf(text, 'Write the idea in its settings')]
      const r = textBox(ctx, lines, a.x, a.y, pr, 'tl', fill ?? 'rgba(19, 23, 34, 0.95)', color(pr, 'linecolor', 'color'))
      ctx.fillStyle = color(pr, 'linecolor', 'color'); ctx.fillRect(r.x, r.y, 3, r.h)
      return
    }
  }
}

// ── pattern geometry and maths (pure; tests/patterns.test.ts) ───────────────

const POINT_NAMES: Record<string, string[]> = {
  LineTool5PointsPattern: ['X', 'A', 'B', 'C', 'D'], LineToolCypherPattern: ['X', 'A', 'B', 'C', 'D'], LineToolABCD: ['A', 'B', 'C', 'D'],
}
const DRIVES = ['', '', '1st Drive', '', '2nd Drive', '', '3rd Drive'] // three drives: the drives end on points 3, 5 and 7
const ELLIOTT_KIND: Record<string, string> = {
  LineToolElliottImpulse: 'elliott5', LineToolElliottCorrection: 'elliottabc', LineToolElliottTriangle: 'elliotttri',
  LineToolElliottDoubleCombo: 'elliottwxy', LineToolElliottTripleCombo: 'elliottwxyxz',
}

/** TradingView's info line box beside the second point: change and %, bars and time, the angle on screen. */
function infoBox(ctx: Ctx, pts: { t: number; price: number }[], a: P, b: P, pr: Props, dec: number, bars?: { t: number }[]) {
  const [p0, p1] = pts, dp = p1.price - p0.price, pct = p0.price ? (dp / p0.price) * 100 : 0
  const idx = (t: number) => { let n = -1; if (bars) for (let i = 0; i < bars.length && bars[i].t <= t; i++) n = i; return n }
  const nBars = bars?.length ? Math.abs(idx(p1.t) - idx(p0.t)) : null
  const sgn = (v: number, d: number) => `${v >= 0 ? '+' : ''}${v.toFixed(d)}`
  const lines = [`${sgn(dp, dec)} (${sgn(pct, 2)}%)`, `${nBars === null ? '' : `${nBars} bars, `}${fmtSpan(Math.abs(p1.t - p0.t))}`, `${angleOf(a, b).toFixed(2)}°`]
  const size = number(pr, ['fontsize'], 12)
  ctx.setLineDash([]); ctx.font = FONT.replace('12px', `${size}px`)
  const w = Math.max(...lines.map((t) => ctx.measureText(t).width)) + 16, h = lines.length * (size + 4) + 8
  const x = b.x + 10, y = b.y - h / 2
  ctx.fillStyle = 'rgba(19, 23, 34, 0.92)'; ctx.fillRect(x, y, w, h)
  lines.forEach((t, i) => label(ctx, t, color(pr, 'textcolor', 'linecolor'), x + 8, y + 4 + (size + 4) * (i + 0.5), size, 'left'))
}

/** All points on screen, or null (fewer than two, or one off the chart). */
const known = (ps: (P | null)[]): P[] | null => (ps.length >= 2 && ps.every((p): p is P => p !== null) ? ps : null)
function polyline(ctx: Ctx, ps: (P | null)[]) {
  let pen = false
  for (const p of ps) { if (!p) { pen = false; continue } if (pen) ctx.lineTo(p.x, p.y); else ctx.moveTo(p.x, p.y); pen = true }
}
/** Is point i a top (its label goes above) or a bottom of the zigzag? */
export function isTop(ps: (P | null)[], i: number): boolean {
  const p = ps[i], before = ps[i - 1], after = ps[i + 1]
  if (!p) return false
  if ((!before || p.y <= before.y) && (!after || p.y <= after.y)) return true
  if ((!before || p.y >= before.y) && (!after || p.y >= after.y)) return false
  return before ? p.y < before.y : false
}
/** A background from TradingView's props: off, or the colour, made see-through by `transparency` when it is opaque. */
function fillOf(pr: Props): string | null {
  const c = pr.backgroundColor
  if (pr.fillBackground === false || !isColor(c)) return null
  return alphaOf(c) >= 1 && typeof pr.transparency === 'number' ? withAlpha(c, 1 - pr.transparency / 100) : c
}
/** TradingView's pattern label: the text on a chip in the line's colour. */
function chip(ctx: Ctx, t: string, x: number, y: number, pr: Props) {
  const size = number(pr, ['fontsize', 'fontSize'], 12)
  ctx.setLineDash([])
  ctx.font = `${pr.italic === true ? 'italic ' : ''}${pr.bold === true ? 'bold ' : ''}${FONT.replace('12px', `${size}px`)}`
  const w = ctx.measureText(t).width + 10, h = size + 6
  ctx.fillStyle = withAlpha(color(pr, 'color', 'linecolor'), 1)
  ctx.beginPath()
  if (typeof ctx.roundRect === 'function') ctx.roundRect(x - w / 2, y - h / 2, w, h, 3); else ctx.rect(x - w / 2, y - h / 2, w, h)
  ctx.fill()
  label(ctx, t, color(pr, 'textcolor', 'textColor'), x, y, size, 'center', pr)
}
function pointLabels(ctx: Ctx, q: P[], names: string[], pr: Props) {
  const off = number(pr, ['fontsize', 'fontSize'], 12) / 2 + 10
  names.forEach((n, i) => { const p = q[i]; if (n && p) chip(ctx, n, p.x, p.y + (isTop(q, i) ? -off : off), pr) })
}

/** The dashed connectors of a pattern and the ratio each carries, from the points' prices (TradingView's labels):
 * XABCD: XB = AB/XA, AC = BC/AB, BD = CD/BC, XD = AD/XA. Cypher: on X-B AB/XA, on A-C XC/XA (C runs past A), on B-D
 * CD/XC (D retraces XC). ABCD: AC = BC/AB, BD = CD/BC. Three drives: each leg over the one before, on point i to i+2. */
export function patternRatios(tool: string, price: number[]): { from: number; to: number; v: number }[] {
  const leg = (i: number, j: number) => Math.abs(price[j] - price[i])
  const c: [number, number, number, number][] =
    tool === 'LineTool5PointsPattern' ? [[0, 2, leg(1, 2), leg(0, 1)], [1, 3, leg(2, 3), leg(1, 2)], [2, 4, leg(3, 4), leg(2, 3)], [0, 4, leg(1, 4), leg(0, 1)]]
    : tool === 'LineToolCypherPattern' ? [[0, 2, leg(1, 2), leg(0, 1)], [1, 3, leg(0, 3), leg(0, 1)], [2, 4, leg(3, 4), leg(0, 3)]]
    : tool === 'LineToolABCD' ? [[0, 2, leg(1, 2), leg(0, 1)], [1, 3, leg(2, 3), leg(1, 2)]]
    : tool === 'LineToolThreeDrivers' ? [0, 1, 2, 3, 4].map((i) => [i, i + 2, leg(i + 1, i + 2), leg(i, i + 1)] as [number, number, number, number])
    : []
  return c.filter(([, to]) => to < price.length).map(([from, to, n, d]) => ({ from, to, v: d ? n / d : NaN }))
}

/** y on the line through p and q at x (p's y when the line is vertical). */
export const lineY = (p: P, q: P, x: number) => (Math.abs(q.x - p.x) < 1e-6 ? p.y : p.y + ((q.y - p.y) / (q.x - p.x)) * (x - p.x))
/** Where the line a-b meets the line p-q; with `seg`, only inside the segment a-b. Null when parallel or missed. */
export function lineMeet(a: P, b: P, p: P, q: P, seg: boolean): P | null {
  const d1x = b.x - a.x, d1y = b.y - a.y, d2x = q.x - p.x, d2y = q.y - p.y, den = d1x * d2y - d1y * d2x
  if (Math.abs(den) < 1e-9) return null
  const t = ((p.x - a.x) * d2y - (p.y - a.y) * d2x) / den
  return seg && (t < 0 || t > 1) ? null : { x: a.x + t * d1x, y: a.y + t * d1y }
}

/** The x of every repeat of a cycle that starts at x0 and repeats every |dx| px (bars are evenly spaced), across a pane
 * W wide plus a margin. Fewer than 1 px apart would fill the pane, so then only x0. Capped at 5000 lines. */
export function cycleXs(x0: number, dx: number, W: number): number[] {
  const step = Math.abs(dx)
  if (!(step >= 1)) return [x0]
  const k0 = Math.ceil((-50 - step - x0) / step), k1 = Math.floor((W + 50 - x0) / step)
  const out: number[] = []
  for (let k = k0; k <= k1 && out.length < 5000; k++) out.push(x0 + k * step)
  return out
}
/** The sine line at x: point a on one extreme, point b on the other, half a period (b.x - a.x) apart. */
export const sineY = (x: number, a: P, b: P) => (a.y + b.y) / 2 + ((a.y - b.y) / 2) * Math.cos((Math.PI * (x - a.x)) / (b.x - a.x))

/** The angle of a->b on screen, in degrees, up positive (TradingView's trend angle). */
export const angleOf = (a: P, b: P) => (Math.atan2(a.y - b.y, Math.abs(b.x - a.x)) * 180) / Math.PI

/** The circle through three points, or null when they are on one line. */
export function circleThrough(p: P, q: P, r: P): { x: number; y: number; r: number } | null {
  const d = 2 * (p.x * (q.y - r.y) + q.x * (r.y - p.y) + r.x * (p.y - q.y))
  if (Math.abs(d) < 1e-9) return null
  const s = (v: P) => v.x * v.x + v.y * v.y
  const x = (s(p) * (q.y - r.y) + s(q) * (r.y - p.y) + s(r) * (p.y - q.y)) / d
  const y = (s(p) * (r.x - q.x) + s(q) * (p.x - r.x) + s(r) * (q.x - p.x)) / d
  return { x, y, r: Math.hypot(p.x - x, p.y - y) }
}

/** Least-squares line through the closes of the bars from t0 to t1 (either order, both included; nothing after the
 * later one): its price on the first and last bar, the deviation of the closes from it and Pearson's R. */
export function regression(bars: { t: number; c: number }[], t0: number, t1: number) {
  const lo = Math.min(t0, t1), hi = Math.max(t0, t1)
  const ys = bars.filter((x) => x.t >= lo && x.t <= hi)
  const n = ys.length
  if (n < 2) return null
  const mx = (n - 1) / 2, my = ys.reduce((s, x) => s + x.c, 0) / n
  let sxy = 0, sxx = 0, syy = 0
  ys.forEach((x, i) => { sxy += (i - mx) * (x.c - my); sxx += (i - mx) ** 2; syy += (x.c - my) ** 2 })
  const slope = sxy / sxx, start = my - slope * mx, end = start + slope * (n - 1)
  const sd = Math.sqrt(ys.reduce((s, x, i) => s + (x.c - (start + slope * i)) ** 2, 0) / n)
  return { t0: ys[0].t, t1: ys[n - 1].t, start, end, slope, sd, r: syy ? sxy / Math.sqrt(sxx * syy) : 0 }
}

/** A pitchfork's median start and direction and where each level's tine starts, in pixels. Styles as TradingView's
 * `style`: 0 Andrews (the median from point 1), 1 Schiff (from halfway between points 1 and 2 in price), 2 modified
 * Schiff (from the midpoint of points 1 and 2), 3 inside (from the midpoint of point 1 and the 2-3 midpoint). */
export function pitchfork(style: number, a: P, b: P, c: P) {
  const mid = { x: (b.x + c.x) / 2, y: (b.y + c.y) / 2 }
  const start = style === 1 ? { x: a.x, y: (a.y + b.y) / 2 } : style === 2 ? { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }
    : style === 3 ? { x: (a.x + mid.x) / 2, y: (a.y + mid.y) / 2 } : a
  const dir = { x: mid.x - start.x, y: mid.y - start.y }
  const along = (to: P) => (k: number): P => ({ x: mid.x + k * (to.x - mid.x), y: mid.y + k * (to.y - mid.y) })
  return { start, mid, dir, left: along(b), right: along(c) }
}
