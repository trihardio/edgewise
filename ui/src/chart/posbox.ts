// The long/short position's zones, entry line and path, after TradingView's. Shared by the plan's box (primitive.ts) and
// the paper trades' boxes (paperlayer.ts), so both always look the same.
import { DASH_PX, withAlpha, type Style } from './drawstyle.ts'
import { fitX } from './labelfit.ts'

export interface PosBox {
  x0: number; x1: number; yE: number; yS: number | null; yT: number | null; up: boolean
  path: { xa: number; xb: number; yb: number } | null // entry point to exit (or last) point
  st: Pick<Style, 'targetColor' | 'stopColor' | 'color' | 'width' | 'dash' | 'textColor' | 'fontSize'>
}

export function paintPosition(ctx: CanvasRenderingContext2D, b: PosBox) {
  const st = b.st
  // both zones faint; no lines on their outer edges (TradingView)
  const zone = (y: number | null, color: string) => {
    if (y === null) return
    ctx.fillStyle = color; ctx.fillRect(b.x0, Math.min(b.yE, y), b.x1 - b.x0, Math.abs(y - b.yE))
  }
  zone(b.yT, st.targetColor)
  zone(b.yS, st.stopColor)
  // the stretch price travelled, from the entry bar to the exit (or the last bar in the box), filled once more
  if (b.path) {
    const { xa, xb, yb } = b.path
    ctx.fillStyle = b.up ? st.targetColor : st.stopColor
    ctx.fillRect(Math.max(b.x0, xa), Math.min(b.yE, yb), Math.max(0, Math.min(b.x1, xb) - Math.max(b.x0, xa)), Math.abs(yb - b.yE))
  }
  ctx.strokeStyle = st.color; ctx.lineWidth = st.width; ctx.setLineDash(DASH_PX[st.dash])
  ctx.beginPath(); ctx.moveTo(b.x0, b.yE); ctx.lineTo(b.x1, b.yE); ctx.stroke()
  ctx.setLineDash([])
  if (b.path) { // dashed grey line from the entry to the exit point
    ctx.setLineDash([5, 5]); ctx.strokeStyle = withAlpha(st.color, 0.75); ctx.lineWidth = 1
    ctx.beginPath(); ctx.moveTo(b.path.xa, b.yE); ctx.lineTo(b.path.xb, b.path.yb); ctx.stroke()
    ctx.setLineDash([])
  }
}

export interface PosStats { long: boolean; tText: string | null; sText: string | null; pnl: string[] }

/** The top of each label on a position under the pointer, after TradingView: the target's and the stop's just outside
 * their edges (by `gap`), and the profit just off the entry line on the target's side. */
export function statTops(b: Pick<PosBox, 'yE' | 'yS' | 'yT'>, s: PosStats, H: number, gap: number, lh = 16) {
  const tall = (lines: number) => lines * lh + 10, hP = tall(s.pnl.length), hT = tall(1)
  const inside = (top: number, h: number) => Math.max(2, Math.min(H - h - 2, top)) // an edge off the pane still shows its label, at the pane's edge
  const up = b.yT !== null ? b.yT < b.yE : s.long, d = up ? -1 : 1
  const at = (edge: number, h: number, above: boolean) => (above ? edge - h : edge)
  // a box too flat to hold the profit label gets it outside, and the target's label after it, so neither covers the other
  const flat = b.yT !== null && Math.abs(b.yT - b.yE) < 26 + hP + gap
  const pnl = inside(at(flat ? b.yT! + d * gap : b.yE + d * 26, hP, up), hP)
  return {
    pnl,
    target: b.yT === null ? null : inside(flat ? (up ? pnl - 4 - hT : pnl + hP + 4) : at(b.yT + d * gap, hT, up), hT),
    stop: b.yS === null ? null : inside(at(b.yS + (b.yS < b.yE ? -gap : gap), hT, b.yS < b.yE), hT),
  }
}

/** Draw those labels on the box, in the style's text colour and the font already set (its size is the style's too). */
export function paintStats(ctx: CanvasRenderingContext2D, b: PosBox, s: PosStats, W: number, H: number, gap = 8) {
  const solid = (c: string) => withAlpha(c, 1), st = b.st, lh = st.fontSize + 4, mid = b.x0 + (b.x1 - b.x0) / 2
  ctx.textBaseline = 'middle'; ctx.textAlign = 'center'
  // a filled pill with its text; `ring` adds TradingView's white border (the PnL pill)
  const tag = (lines: string[], top: number, fill: string, ring = false) => {
    const h = lines.length * lh + 10, wd = Math.max(...lines.map((t) => ctx.measureText(t).width)) + 18
    // on the box's visible part while it fits there, and never past the pane's edges
    const cx = fitX(fitX(mid, 'center', wd, b.x0, b.x1, W), 'center', wd, 0, W, W)
    ctx.fillStyle = fill; ctx.beginPath(); ctx.roundRect(cx - wd / 2, top, wd, h, 6); ctx.fill()
    if (ring) { ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 1.5; ctx.stroke() }
    ctx.fillStyle = st.textColor; lines.forEach((t, i) => ctx.fillText(t, cx, top + 5 + lh * (i + 0.5)))
  }
  const top = statTops(b, s, H, gap, lh)
  if (s.tText && top.target !== null) tag([s.tText], top.target, solid(st.targetColor))
  if (s.sText && top.stop !== null) tag([s.sText], top.stop, solid(st.stopColor))
  tag(s.pnl, top.pnl, solid(b.up ? st.targetColor : st.stopColor), true)
}
