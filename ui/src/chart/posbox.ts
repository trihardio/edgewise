// The long/short position's zones, entry line and path, after TradingView's. Shared by the plan's box (primitive.ts) and
// the paper trades' boxes (paperlayer.ts), so both always look the same.
import { withAlpha, type Style } from './drawstyle.ts'

export interface PosBox {
  x0: number; x1: number; yE: number; yS: number | null; yT: number | null; up: boolean
  path: { xa: number; xb: number; yb: number } | null // entry point to exit (or last) point
  st: Pick<Style, 'targetColor' | 'stopColor' | 'color' | 'width'>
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
  ctx.strokeStyle = st.color; ctx.lineWidth = st.width
  ctx.beginPath(); ctx.moveTo(b.x0, b.yE); ctx.lineTo(b.x1, b.yE); ctx.stroke()
  if (b.path) { // dashed grey line from the entry to the exit point
    ctx.setLineDash([5, 5]); ctx.strokeStyle = withAlpha(st.color, 0.75); ctx.lineWidth = 1
    ctx.beginPath(); ctx.moveTo(b.path.xa, b.yE); ctx.lineTo(b.path.xb, b.path.yb); ctx.stroke()
    ctx.setLineDash([])
  }
}
