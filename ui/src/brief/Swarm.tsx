// The picture to watch while an analysis is built: a few thousand sparks that gather into the stock's name, a turning
// globe, a rolling 3D sea, a candle chart, and scatter from the pointer. It is a distraction and shows no figures
// (Rassam, 2026-12-23), except the last shape: the symbol's real price line, once that has arrived.
import { useEffect, useRef } from 'react'

const N = 6800
const HOLD_S = 4.2 // one shape
const TAU = Math.PI * 2
type Spot = [x: number, y: number, light: number, ink: number] // x and y in -1..1 around the middle, light 0..1
type Shape = (i: number, t: number) => Spot

/** Points spread evenly over whatever `draw` paints. */
function painted(wide: number, draw: (g: CanvasRenderingContext2D, w: number, h: number) => void): Spot[] {
  const c = document.createElement('canvas'), w = (c.width = 900), h = (c.height = Math.round(900 / wide))
  const g = c.getContext('2d', { willReadFrequently: true })!
  g.fillStyle = '#f00' // red = the first ink, blue = the second
  draw(g, w, h)
  const px = g.getImageData(0, 0, w, h).data, on: Spot[] = []
  for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
    const k = (y * w + x) * 4
    if (px[k + 3] > 128) on.push([x / w * 2 - 1, (y / h * 2 - 1), 0.55 + 0.45 * Math.random(), px[k] > px[k + 2] ? 0 : 1])
  }
  return Array.from({ length: N }, () => on[Math.floor(Math.random() * on.length)] ?? [0, 0, 0, 0])
}

const GOLD = Math.PI * (3 - Math.sqrt(5))
const globe: Shape = (i, t) => {
  const y = 1 - 2 * (i + 0.5) / N, r = Math.sqrt(1 - y * y), a = i * GOLD + t * 0.55, z = Math.sin(a) * r, tilt = 0.38
  const land = Math.sin(3 * i * GOLD + 2 * y) + Math.sin(5 * y + 2 * i * GOLD) > 0.35
  return [Math.cos(a) * r * 0.42, (y * Math.cos(tilt) - z * Math.sin(tilt)) * 0.86, 0.1 + 0.95 * ((z + 1) / 2) ** 1.4 * (land ? 1 : 0.5), land ? 0 : 1]
}
const COLS = 136, ROWS = N / COLS
const sea: Shape = (i, t) => {
  const u = (i % COLS) / (COLS - 1) * 2 - 1, v = Math.floor(i / COLS) / (ROWS - 1) // v: 0 far, 1 near
  const high = Math.sin(u * 5 + t * 1.3) * 0.5 + Math.sin(v * 7 - t * 1.7 + u * 2) * 0.35 + Math.sin((u + v) * 9 + t) * 0.15
  const near = 0.42 + v * 0.75
  return [u * near * 0.98, -0.42 + v * v * 1.05 - high * 0.3 * near, 0.42 + 0.35 * v + 0.45 * high, high > 0.12 ? 0 : 1]
}
const spiral: Shape = (i, t) => {
  const d = Math.sqrt((i + 0.5) / N), a = (i % 3) * TAU / 3 + d * 6.5 + t * (0.9 - d * 0.55) + Math.sin(i * 12.9) * 0.42 * (1.1 - d)
  return [Math.cos(a) * d * 0.62, Math.sin(a) * d * 0.62, 1.1 - d * 0.6, i % 5 ? 0 : 1]
}

export function Swarm({ name, prices }: { name: string; prices?: number[] }) {
  const ref = useRef<HTMLCanvasElement>(null)
  const real = useRef(prices)
  real.current = prices
  useEffect(() => {
    const canvas = ref.current!, g = canvas.getContext('2d')!
    const css = getComputedStyle(canvas), inks = [css.getPropertyValue('--data').trim(), css.getPropertyValue('--data-2').trim()]
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches
    let w = 0, h = 0, wide = 3
    const fit = () => {
      const r = canvas.getBoundingClientRect(), dpr = Math.min(2, devicePixelRatio)
      w = r.width; h = r.height; wide = Math.max(1, w / Math.max(1, h))
      canvas.width = w * dpr; canvas.height = h * dpr
      g.setTransform(dpr, 0, 0, dpr, 0, 0)
    }
    fit()
    const watch = new ResizeObserver(fit)
    watch.observe(canvas)

    const from = (spots: Spot[], sway: number): Shape => (i, t) => { const [x, y, l, k] = spots[i]; return [x, y + Math.sin(t * 1.4 + x * 4) * sway, l, k] }
    const word = painted(wide, (c, cw, ch) => {
      c.textAlign = 'center'; c.textBaseline = 'middle'
      c.font = `700 ${Math.min(ch * 0.62, cw / name.length * 1.25)}px ui-sans-serif, system-ui, sans-serif`
      c.fillText(name, cw / 2, ch / 2)
    })
    const candles = painted(wide, (c, cw, ch) => {
      let p = 0.68
      for (let k = 0; k < 26; k++) {
        const next = Math.max(0.16, Math.min(0.84, p - 0.02 + Math.sin(k * 1.7) * 0.075 + Math.sin(k * 0.6) * 0.04)), x = cw * (0.06 + k * 0.034), top = Math.min(p, next) * ch, tall = Math.max(5, Math.abs(p - next) * ch)
        c.fillStyle = next < p ? '#f00' : '#00f'
        c.fillRect(x, top, cw * 0.02, tall); c.fillRect(x + cw * 0.009, top - ch * 0.05, 3, tall + ch * 0.1)
        p = next
      }
    })
    const line = (ps: number[]) => painted(wide, (c, cw, ch) => {
      const lo = Math.min(...ps), span = Math.max(...ps) - lo || 1
      const at = (k: number) => [cw * (0.04 + 0.92 * k / (ps.length - 1)), ch * (0.82 - 0.62 * (ps[k] - lo) / span)] as const
      c.lineWidth = 9; c.lineJoin = 'round'; c.strokeStyle = '#f00'
      c.beginPath(); ps.forEach((_, k) => c.lineTo(...at(k))); c.stroke()
      c.fillStyle = '#00f'
      for (let k = 0; k < ps.length - 1; k++) for (let s = 0; s < 1; s += 0.12) { const [x, y] = at(k), [x2, y2] = at(k + 1), top = y + (y2 - y) * s; for (let d = top + 22; d < ch * 0.92; d += 26) c.fillRect(x + (x2 - x) * s, d, 3, 3) }
    })
    const shapes: Shape[] = [from(word, 0.03), globe, sea, from(candles, 0.02), spiral]
    let drawn: number[] | undefined

    const P = Float32Array.from({ length: N * 4 }, (_, k) => (k % 4 < 2 ? Math.random() * 2.4 - 1.2 : 0)) // x, y, speed x, speed y
    const pull = Float32Array.from({ length: N }, () => 0.012 + Math.random() * 0.03) // some arrive early, some late
    const mouse = { x: 9, y: 9 }
    const move = (e: PointerEvent) => { const r = canvas.getBoundingClientRect(); mouse.x = (e.clientX - r.left) / r.width * 2 - 1; mouse.y = (e.clientY - r.top) / r.height * 2 - 1 }
    const leave = () => { mouse.x = 9 }
    canvas.addEventListener('pointermove', move)
    canvas.addEventListener('pointerleave', leave)

    const haze = document.createElement('canvas'), hz = haze.getContext('2d')! // a small copy drawn back large: a soft glow for almost no work
    let frame = 0, at = 0, last = -1
    const begun = performance.now()
    const draw = (now: number) => {
      const t = Math.max(0, now - begun) / 1000, steps = still ? 1 : Math.min(3, Math.max(1, Math.round((now - (at || now - 16)) / 16.7)))
      at = now
      if (real.current && real.current.length > 1 && drawn !== real.current) { drawn = real.current; shapes[5] = from(line(drawn), 0.012) }
      const k = still ? 0 : Math.floor(t / HOLD_S) % shapes.length, shape = shapes[k]
      if (k !== last && last >= 0) for (let i = 0; i < N; i++) { const a = Math.random() * TAU, s = Math.random() * 0.035; P[i * 4 + 2] += Math.cos(a) * s / wide; P[i * 4 + 3] += Math.sin(a) * s } // a small burst between shapes
      last = k
      g.clearRect(0, 0, w, h)
      g.globalCompositeOperation = 'lighter' // sparks that overlap glow
      const round = k === 1 || k === 4 // the globe and the spiral keep their proportions in a wide pane
      for (let i = 0; i < N; i++) {
        const [sx, sy, light, ink] = shape(i, t), j = i * 4, tx = round ? sx * Math.min(1, 2.05 / wide) * (k === 4 ? 1.35 : 1) : sx, ty = k === 4 ? sy * 1.35 : sy
        if (still) { P[j] = tx; P[j + 1] = ty } else for (let s = 0; s < steps; s++) {
          const dx = (P[j] - mouse.x) * wide, dy = P[j + 1] - mouse.y, d = dx * dx + dy * dy
          if (d < 0.12) { const push = (0.12 - d) * 0.16; P[j + 2] += dx * push / wide; P[j + 3] += dy * push }
          P[j + 2] = (P[j + 2] + (tx - P[j]) * pull[i]) * 0.86
          P[j + 3] = (P[j + 3] + (ty - P[j + 1]) * pull[i]) * 0.86
          P[j] += P[j + 2]; P[j + 1] += P[j + 3]
        }
        const fast = Math.min(1, Math.hypot(P[j + 2] * wide, P[j + 3]) * 30), size = 1.3 + Math.max(0, light) * 1.7
        g.globalAlpha = Math.max(0.06, Math.min(1, light)) * (0.75 + 0.25 * Math.sin(t * 3 + i))
        g.fillStyle = fast > 0.75 ? '#fff' : inks[ink] // white-hot while it flies
        g.fillRect((P[j] + 1) / 2 * w, (P[j + 1] + 1) / 2 * h, size, size)
      }
      haze.width = Math.max(1, w >> 3); haze.height = Math.max(1, h >> 3)
      if (canvas.width && canvas.height) hz.drawImage(canvas, 0, 0, haze.width, haze.height) // no size while its screen is closing
      g.globalAlpha = 0.9
      g.drawImage(haze, 0, 0, w, h)
      g.drawImage(haze, -w * 0.006, -h * 0.012, w * 1.012, h * 1.024)
      if (!still) frame = requestAnimationFrame(draw)
    }
    frame = requestAnimationFrame(draw)
    return () => { cancelAnimationFrame(frame); watch.disconnect(); canvas.removeEventListener('pointermove', move); canvas.removeEventListener('pointerleave', leave) }
  }, [name])
  return <canvas ref={ref} className="bw-swarm" aria-hidden="true" />
}
