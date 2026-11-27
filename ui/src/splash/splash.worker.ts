// Draws the splash (prism.ts) as real characters on the canvas that Splash.tsx hands over. It runs in a worker, so the
// film keeps its frame rate while the app starts up on the main thread, and it draws at the screen's own pixel size.
import { BACKGROUND, COLS, DURATION, ROWS, frame } from './prism'

const BX = 2, BY = 3 // glow buffer: pixels per cell
const HEX = Array.from({ length: 256 }, (_, i) => i.toString(16).padStart(2, '0'))
const CHAR = Array.from({ length: 128 }, (_, i) => String.fromCharCode(i))
const clock = () => performance.timeOrigin + performance.now() // wall-clock ms, the same on the page and in here
let go = false // the page has had its first chance to paint
let epoch: number | null = null // when the film started: the first frame drawn after `go`

self.onmessage = (e: MessageEvent<{ canvas?: OffscreenCanvas; font?: string; go?: boolean }>) => {
  if (e.data.go) go = true
  if (e.data.canvas) play(e.data.canvas, e.data.font || 'monospace')
}

function play(canvas: OffscreenCanvas, family: string) {
  const ctx = canvas.getContext('2d', { alpha: false })!
  const W = canvas.width, H = canvas.height, cw = W / COLS, ch = H / ROWS
  const lit = new OffscreenCanvas(COLS * BX, ROWS * BY), lctx = lit.getContext('2d', { alpha: false })!
  const soft = new OffscreenCanvas(COLS * BX, ROWS * BY), sctx = soft.getContext('2d', { alpha: false })!
  ctx.font = `500 ${ch}px ${family}`
  ctx.textAlign = 'center'

  const draw = (ms: number) => {
    const { code, level, rgb } = frame(ms)
    // Glow source: each lit cell as a small block, as bright as the ink its glyph puts down above a threshold.
    lctx.fillStyle = '#000'
    lctx.fillRect(0, 0, lit.width, lit.height)
    for (let n = 0; n < code.length; n++) {
      if (!code[n]) continue
      const ink = (0.05 + 0.27 * (level[n] / 16)) * 1.4 * 1.3
      const e = (v: number) => HEX[Math.min(255, Math.round(Math.max(0, v - 78) * ink))]
      lctx.fillStyle = `#${e(rgb[n * 3])}${e(rgb[n * 3 + 1])}${e(rgb[n * 3 + 2])}`
      lctx.fillRect((n % COLS) * BX, Math.floor(n / COLS) * BY, BX, BY)
    }
    ctx.globalCompositeOperation = 'source-over'
    ctx.globalAlpha = 1
    ctx.fillStyle = BACKGROUND
    ctx.fillRect(0, 0, W, H)
    ctx.globalCompositeOperation = 'lighter'
    // A tight halo and a wide glow: the block buffer blurred small, then stretched over the canvas.
    for (const [blur, alpha] of [[1.4, 1], [3.7, 0.65]]) {
      sctx.filter = `blur(${blur}px)`
      sctx.drawImage(lit, 0, 0)
      ctx.globalAlpha = alpha
      ctx.drawImage(soft, 0, 0, W, H)
    }
    ctx.globalAlpha = 1
    for (let n = 0; n < code.length; n++) {
      if (!code[n]) continue
      ctx.fillStyle = `#${HEX[rgb[n * 3]]}${HEX[rgb[n * 3 + 1]]}${HEX[rgb[n * 3 + 2]]}`
      ctx.fillText(CHAR[code[n]], ((n % COLS) + 0.5) * cw, (Math.floor(n / COLS) + 0.8) * ch)
    }
  }

  const tick = () => {
    // The clock starts here and not on the page: this worker may load after the page's first paint, and the page may
    // paint late. Starting on the first frame that both allow keeps the typed word whole.
    if (go && epoch === null) { epoch = clock(); self.postMessage({ epoch }) }
    const ms = epoch === null ? 0 : clock() - epoch
    if (ms >= DURATION) return
    requestAnimationFrame(tick)
    draw(ms)
  }
  tick()
}
