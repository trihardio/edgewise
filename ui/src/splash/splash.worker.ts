// Draws the splash (fan.ts) on the canvas that Splash.tsx hands over. It runs in a worker, so the film keeps its frame
// rate while the app starts up on the main thread, and it draws at the screen's own pixel size.
import { DURATION, PATHS, STEPS, WORD, head, mark, point, tail, walks, word } from './fan'

export interface Inks { ground: string; text: string; brand: string; data: string; data2: string }
const clock = () => performance.timeOrigin + performance.now() // wall-clock ms, the same on the page and in here
let go = false // the page has had its first chance to paint
let epoch: number | null = null // when the film started: the first frame drawn after `go`

self.onmessage = (e: MessageEvent<{ canvas?: OffscreenCanvas; font?: string; ink?: Inks; go?: boolean }>) => {
  if (e.data.go) go = true
  if (e.data.canvas) play(e.data.canvas, e.data.font || 'sans-serif', e.data.ink!)
}

function play(canvas: OffscreenCanvas, family: string, ink: Inks) {
  const ctx = canvas.getContext('2d', { alpha: false })!
  const W = canvas.width, H = canvas.height
  const size = Math.min(H * 0.1, W * 0.07) // the name's type size
  const unit = (size * 1.02) / 24 // the mark's 24-unit box (components/AppMenu.tsx AppMark)
  ctx.font = `600 ${size}px ${family}`
  ctx.letterSpacing = `${-0.035 * size}px`
  const gap = size * 0.34, wide = ctx.measureText(WORD).width
  const left = (W - (24 * unit + gap + wide)) / 2, cy = H / 2 // mark and name are centred together
  const px = left + 19.2 * unit // the point all paths run to
  const inks = [ink.text, ink.brand, ink.data, ink.data2]
  const shade = inks.map((c) => { // the paths come out of the dark at the window's edge
    const g = ctx.createLinearGradient(0, 0, px, 0)
    g.addColorStop(0, `${c}00`); g.addColorStop(0.22, `${c}88`); g.addColorStop(1, c)
    return g
  })
  const strokes = ['M3 4.5C10 4.5 11 12 18 12', 'M3 12h15', 'M3 19.5C10 19.5 11 12 18 12'].map((d) => new Path2D(d))

  const draw = (ms: number) => {
    ctx.globalCompositeOperation = 'source-over'
    ctx.globalAlpha = 1
    ctx.fillStyle = ink.ground
    ctx.fillRect(0, 0, W, H)
    if (ms < 1800) {
      ctx.globalCompositeOperation = 'lighter'
      ctx.lineWidth = Math.max(1, H / 720)
      ctx.lineJoin = 'round'
      for (let c = 0; c < inks.length; c++) {
        ctx.beginPath()
        for (let i = c; i < PATHS; i += inks.length) {
          const a = tail(ms, i) * STEPS, b = head(ms, i) * STEPS, y = walks[i]
          if (b <= a) continue
          const at = (k: number) => { const n = Math.min(STEPS - 1, Math.floor(k)); return cy + (y[n] + (y[n + 1] - y[n]) * (k - n)) * H }
          ctx.moveTo((a / STEPS) * px, at(a))
          for (let k = Math.floor(a) + 1; k < b; k++) ctx.lineTo((k / STEPS) * px, cy + y[k] * H)
          ctx.lineTo((b / STEPS) * px, at(b))
        }
        ctx.globalAlpha = c ? 0.6 : 0.34
        ctx.strokeStyle = shade[c]
        ctx.stroke()
      }
      ctx.globalCompositeOperation = 'source-over'
    }
    const p = point(ms), m = mark(ms)
    ctx.save()
    ctx.translate(left, cy - 12 * unit)
    ctx.scale(unit, unit)
    ctx.strokeStyle = ctx.fillStyle = ink.brand
    ctx.lineWidth = 1.8
    ctx.lineCap = 'round'
    if (m > 0) { // drawn backwards, out of the point
      ctx.globalAlpha = Math.min(1, m * 2)
      ctx.setLineDash([m * 19, 40])
      ctx.lineDashOffset = -(19 - m * 19)
      for (const s of strokes) ctx.stroke(s)
      ctx.setLineDash([])
    }
    if (p > 0) { ctx.globalAlpha = 1; ctx.beginPath(); ctx.arc(19.2, 12, 2.6 * p, 0, Math.PI * 2); ctx.fill() }
    ctx.restore()
    ctx.fillStyle = ink.text
    ctx.textBaseline = 'alphabetic'
    for (let i = 0; i < WORD.length; i++) {
      const w = word(ms, i)
      if (!w) continue
      ctx.globalAlpha = w
      ctx.fillText(WORD[i], left + 24 * unit + gap + ctx.measureText(WORD.slice(0, i)).width - (1 - w) * size * 0.35, cy + size * 0.35)
    }
  }

  const tick = () => {
    // The clock starts here and not on the page: this worker may load after the page's first paint, and the page may
    // paint late. Starting on the first frame that both allow keeps the opening whole.
    if (go && epoch === null) { epoch = clock(); self.postMessage({ epoch }) }
    const ms = epoch === null ? 0 : clock() - epoch
    if (ms >= DURATION) return
    requestAnimationFrame(tick)
    draw(ms)
  }
  tick()
}
