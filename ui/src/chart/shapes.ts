// The drawing tools beyond trend line and horizontal: how many clicks each takes, how it looks (TradingView's defaults, so
// a drawing made here looks like one imported from there), and where the pointer can grab it. A shape is stored as
// anchors (bar time and price); at paint time it becomes the same record the TradingView import uses (see tvdrawings.ts).
import type { Anchor, Drawing, ShapeTool } from './drawings'
import { extendSeg, fibPrice, TV_DASH, type Style } from './drawstyle'
import { stretchRay, type PtFn, type ShapeLike } from './tvdrawings'
import { TV_DEFAULTS } from './tvpresets'

export interface Px { x: number; y: number }
export type ShapeDrawing = Extract<Drawing, { kind: 'shape' }>

/** Clicks needed to finish a shape; 0 means freehand (brush) or open-ended (path: double-click to finish). */
export const SHAPE_POINTS: Record<ShapeTool, number> = {
  rect: 2, circle: 2, fib: 2, channel: 3, ray: 2, hray: 1, brush: 0, path: 0, elliott5: 6, elliottabc: 4, text: 1, prange: 2, emoji: 1,
}
export const isShapeTool = (t: string): t is ShapeTool => t in SHAPE_POINTS

export const SHAPE_LABEL: Record<ShapeTool, string> = {
  rect: 'Rectangle', circle: 'Circle', fib: 'Fib retracement', channel: 'Parallel channel', ray: 'Ray', hray: 'Horizontal ray',
  brush: 'Brush', path: 'Path (double-click to finish)', elliott5: 'Elliott impulse wave (12345)', elliottabc: 'Elliott correction wave (ABC)',
  text: 'Text', prange: 'Price range', emoji: 'Icon',
}

const BLUE = '#2962FF'
const level = (coeff: number, color: string) => ({ coeff, color, visible: true, lineWidth: 1, lineStyle: 0 })
const FIB: [number, string][] = [[0, '#787b86'], [0.236, '#f23645'], [0.382, '#ff9800'], [0.5, '#4caf50'], [0.618, '#089981'], [0.786, '#00bcd4'], [1, '#787b86'], [1.618, '#2962ff']]

const STYLE: Record<ShapeTool, { tool: string; props: Record<string, unknown> }> = {
  rect: { tool: 'LineToolRectangle', props: { color: BLUE, linewidth: 1, fillBackground: true, backgroundColor: 'rgba(41, 98, 255, 0.2)' } },
  circle: { tool: 'LineToolCircle', props: { color: BLUE, linewidth: 1, fillBackground: true, backgroundColor: 'rgba(41, 98, 255, 0.2)' } },
  fib: {
    tool: 'LineToolFibRetracement',
    props: { trendline: { color: '#787b86', visible: true, linewidth: 1, linestyle: 2 }, showText: true, showPrices: true,
      ...Object.fromEntries(FIB.map(([c, col], i) => [`level${i + 1}`, [c, col, true, '']])) },
  },
  channel: { tool: 'LineToolParallelChannel', props: { level1: level(0, BLUE), level2: level(1, BLUE), fillBackground: true, backgroundColor: 'rgba(41, 98, 255, 0.1)' } },
  ray: { tool: 'LineToolRay', props: { linecolor: BLUE, linewidth: 2, extendRight: true } },
  hray: { tool: 'LineToolHorzRay', props: { linecolor: BLUE, linewidth: 2 } },
  brush: { tool: 'LineToolBrush', props: { linecolor: '#ff9800', linewidth: 2 } },
  path: { tool: 'LineToolPath', props: { lineColor: BLUE, lineWidth: 2 } },
  elliott5: { tool: 'LineToolElliottImpulse', props: { color: '#3d85c6', linewidth: 2 } },
  elliottabc: { tool: 'LineToolElliottCorrection', props: { color: '#3d85c6', linewidth: 2 } },
  text: { tool: 'LineToolText', props: { color: '#e6eaf3', fontsize: 14 } },
  prange: { tool: 'LineToolPriceRange', props: { linecolor: BLUE, textcolor: '#e6eaf3', fillBackground: true, backgroundColor: 'rgba(41, 98, 255, 0.15)', linewidth: 1 } },
  emoji: { tool: 'LineToolText', props: { color: '#ffffff', fontsize: 28 } },
}

/**
 * A shape as the record tvdrawings.ts paints, in its style (drawstyle.ts; default: the tool's TradingView preset).
 * A half-drawn shape is drawn as what it will be once it has enough points; a channel with two points is just its first line.
 * Text on rectangles, rays and channels, the Text tool's text and fib levels are painted by primitive.ts, not here.
 */
export function toShape(d: { shape: ShapeTool; pts: Anchor[]; text?: string }, partial = false, st: Style = TV_DEFAULTS[d.shape]): ShapeLike {
  const base = STYLE[d.shape]
  const tool = partial && d.shape === 'channel' && d.pts.length < 3 ? 'LineToolTrendLine' : base.tool
  const points = d.pts.map((a) => ({ t: a.t, price: a.p }))
  const line = { color: st.color, linecolor: st.color, lineColor: st.color, linewidth: st.width, lineWidth: st.width, linestyle: TV_DASH[st.dash] }
  if (tool === 'LineToolTrendLine') return { tool, points, props: line }
  const props: Record<string, unknown> = { ...base.props, ...line, fillBackground: st.fill, backgroundColor: st.fillColor, textcolor: st.textColor }
  if (d.shape === 'rect' || d.shape === 'channel' || d.shape === 'fib') { props.extendLeft = st.extend === 'left' || st.extend === 'both'; props.extendRight = st.extend === 'right' || st.extend === 'both' }
  if (d.shape === 'channel') {
    st.levels.forEach((l, i) => { props[`level${i + 1}`] = { coeff: l.v, visible: l.on, color: st.color, lineWidth: st.width, lineStyle: TV_DASH[l.dash ?? st.dash] } })
  }
  if (d.shape === 'fib' && points.length >= 2) { // only for hit testing: each level as the plain coefficient its price sits at
    const [p1, p2] = [points[0].price, points[1].price]
    st.levels.forEach((l, i) => {
      const price = fibPrice(p1, p2, l.v, st.log, st.reverse)
      props[`level${i + 1}`] = [p1 === p2 ? l.v : (price - p2) / (p1 - p2), l.color, l.on]
    })
  }
  if (d.shape === 'text' || d.shape === 'emoji') { props.color = st.textColor; props.fontsize = st.fontSize }
  if (d.shape === 'emoji') props.color = '#FFFFFF'
  if (d.text !== undefined && (d.shape === 'text' || d.shape === 'emoji')) props.text = d.text
  return { tool, points, props }
}

// ── hit testing, in pane pixels ──────────────────────────────────────────────

const near = (a: number, b: number, tol: number) => Math.abs(a - b) <= tol
function segDist(p: Px, a: Px, b: Px) {
  const dx = b.x - a.x, dy = b.y - a.y, len = dx * dx + dy * dy
  const t = len ? Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.y - a.y) * dy) / len)) : 0
  return Math.hypot(p.x - (a.x + t * dx), p.y - (a.y + t * dy))
}
const onPolyline = (p: Px, pts: Px[], tol = 6) => pts.some((q, i) => i > 0 && segDist(p, pts[i - 1], q) <= tol)

/** What part of a shape is under (x, y): "p<i>" for a point's handle, "body" for the shape itself, or null. */
export function shapeHit(shape: ShapeTool, like: ShapeLike, pts: Px[], project: PtFn, x: number, y: number, W: number): string | null {
  const p = { x, y }
  const handles = shape === 'brush' ? [] : pts
  for (let i = 0; i < handles.length; i++) if (Math.hypot(x - handles[i].x, y - handles[i].y) <= 8) return `p${i}`
  const [a, b] = pts
  switch (shape) {
    case 'ray': {
      if (!a || !b) return null
      const [l, r] = stretchRay(a, b, W)
      return segDist(p, l, r) <= 6 ? 'body' : null
    }
    case 'hray': return a && near(y, a.y, 6) && x >= a.x - 6 ? 'body' : null
    case 'rect': {
      if (!a || !b) return null
      const x0 = like.props.extendLeft === true ? -50 : Math.min(a.x, b.x), x1 = like.props.extendRight === true ? W + 50 : Math.max(a.x, b.x)
      const y0 = Math.min(a.y, b.y), y1 = Math.max(a.y, b.y)
      const inside = x >= x0 - 6 && x <= x1 + 6 && y >= y0 - 6 && y <= y1 + 6
      const inner = x > x0 + 6 && x < x1 - 6 && y > y0 + 6 && y < y1 - 6
      return inside && !inner ? 'body' : null // the border; the fill is left to the chart so dragging inside still pans
    }
    case 'circle': {
      if (!a || !b) return null
      const rx = Math.max(1, Math.abs(b.x - a.x)), ry = Math.max(1, Math.abs(b.y - a.y))
      return Math.abs(Math.hypot((x - a.x) / rx, (y - a.y) / ry) - 1) <= 6 / Math.min(rx, ry) ? 'body' : null
    }
    case 'fib': {
      if (!a || !b) return null
      if (segDist(p, a, b) <= 6) return 'body'
      const x0 = like.props.extendLeft === true ? -50 : Math.min(a.x, b.x) - 4, x1 = like.props.extendRight === true ? W + 50 : Math.max(a.x, b.x) + 4
      if (x < x0 || x > x1) return null
      const [p1, p2] = like.points
      for (const [k, v] of Object.entries(like.props)) {
        if (!/^level\d+$/.test(k) || !Array.isArray(v)) continue
        const ly = project({ t: p1.t, price: p2.price + (p1.price - p2.price) * (v[0] as number) })?.y
        if (ly !== undefined && near(y, ly, 5)) return 'body'
      }
      return null
    }
    case 'channel': {
      const c = pts[2]
      if (!a || !b || !c || b.x === a.x) return null
      const shift = c.y - (a.y + ((b.y - a.y) / (b.x - a.x)) * (c.x - a.x))
      const L = like.props.extendLeft === true, R = like.props.extendRight === true
      const [l, r] = extendSeg(a, b, L && R ? 'both' : L ? 'left' : R ? 'right' : 'none', W)
      return segDist(p, l, r) <= 6 || segDist(p, { x: l.x, y: l.y + shift }, { x: r.x, y: r.y + shift }) <= 6 ? 'body' : null
    }
    case 'prange': {
      if (!a || !b) return null
      const x0 = Math.min(a.x, b.x), x1 = Math.max(a.x, b.x), mid = (x0 + x1) / 2
      if (x >= x0 - 4 && x <= x1 + 4 && (near(y, a.y, 5) || near(y, b.y, 5))) return 'body'
      return near(x, mid, 5) && y >= Math.min(a.y, b.y) - 4 && y <= Math.max(a.y, b.y) + 4 ? 'body' : null
    }
    case 'text':
    case 'emoji': {
      if (!a) return null
      const size = Number(like.props.fontsize) || 14, lines = String(like.props.text ?? '').split('\n')
      const w = shape === 'emoji' ? size * 1.3 : Math.max(size, Math.max(...lines.map((l) => l.length)) * size * 0.62)
      const h = (lines.length - 1) * size * 1.25 // further lines run down from the first
      return x >= a.x - 4 && x <= a.x + w + 4 && y >= a.y - size / 2 - 4 && y <= a.y + h + size / 2 + 4 ? 'body' : null
    }
    default: return onPolyline(p, pts) ? 'body' : null // brush, path, Elliott waves
  }
}

/** Points that get a handle when the shape is selected. */
export const handlePoints = (shape: ShapeTool, pts: Px[]) => (shape === 'brush' ? [] : pts)
