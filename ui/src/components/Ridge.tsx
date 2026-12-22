// The hub's moving picture (D-219): every symbol on the watchlist as one line of a mountain range, drawn from its own
// recent prices and travelling towards you. Rising symbols are bone, falling ones red, like the chart's candles. The
// shapes are real and are never bent for effect; only their distance changes. Pointing holds the range still and
// names a line, a click opens its chart. The watchlist screen has the same data as text, so the canvas is decoration
// to a screen reader.
import { useEffect, useRef } from 'react'
import { api, useQuery, type Meta } from '../api'
import { watchOrder } from '../chart/state'
import { fmtSigned, tickerOf } from '../lib/format'
import { setState, useStore } from '../lib/store'

const LINES = 34, STEPS = 110, LAP_S = 90 // seconds for one line to come from the back to the front
interface Line { symbol: string; y: number[]; pct: number | null }

/** Prices resampled to STEPS points, 0 at the line's own low and 1 at its high. */
function shape(points: number[]): number[] {
  const lo = Math.min(...points), span = Math.max(...points) - lo || 1
  return Array.from({ length: STEPS }, (_, i) => {
    const x = (i / (STEPS - 1)) * (points.length - 1), a = Math.floor(x), b = Math.min(a + 1, points.length - 1)
    return (points[a] + (points[b] - points[a]) * (x - a) - lo) / span
  })
}

export function Ridge({ meta }: { meta: Meta }) {
  const extras = useStore((s) => s.extraSymbols)
  const symbols = watchOrder(meta, extras).slice(0, LINES)
  const key = symbols.join(',')
  const sparks = useQuery(symbols.length ? `sparks:${key}` : null, () => api.sparklines(symbols), 300_000).data?.sparks
  const canvas = useRef<HTMLCanvasElement>(null)
  const lines = useRef<Line[]>([])
  lines.current = (sparks ?? []).filter((s) => s.points.length > 2).map((s) => {
    const last = s.points[s.points.length - 1], base = s.prev_close ?? s.points[0]
    return { symbol: s.symbol, y: shape(s.points), pct: base ? (last / base - 1) * 100 : null }
  })
  const redraw = useRef<() => void>(() => {})
  useEffect(() => redraw.current(), [sparks])

  useEffect(() => {
    const el = canvas.current!, g = el.getContext('2d')!
    const css = getComputedStyle(document.documentElement), v = (n: string) => css.getPropertyValue(n).trim()
    const ink = { ground: v('--chrome'), up: v('--text-1'), down: v('--brand'), label: v('--text-2') }
    const mono = v('--font-mono')
    const still = matchMedia('(prefers-reduced-motion: reduce)')
    let w = 0, h = 0, raf = 0, last = 0, travel = 0, rise = 0, seen = true
    let mouse: { x: number; y: number } | null = null, hit: string | null = null

    const draw = () => {
      g.clearRect(0, 0, w, h)
      const n = lines.current.length
      if (!n) return
      const rows = lines.current.map((l, i) => ({ l, z: (i / n + travel) % 1 })).sort((a, b) => a.z - b.z)
        .map(({ l, z }) => ({ l, z, base: h * (0.24 + 0.94 * z ** 1.5), tall: h * (0.12 + 0.42 * z) * rise, half: w * (0.36 + 0.3 * z) }))
      hit = null
      if (mouse) {
        const m = mouse // the front line wins where two overlap
        for (const r of rows) {
          const i = Math.round(((m.x - (w / 2 - r.half)) / (2 * r.half)) * (STEPS - 1))
          if (i >= 0 && i < STEPS && m.y > r.base - r.l.y[i] * r.tall - 5 && m.y < r.base + 5) hit = r.l.symbol
        }
      }
      const sweep = ((travel * LAP_S) / 7) % 1 * 1.6 - 0.3 // a light crosses the range every 7 seconds
      for (const { l, z, base, tall, half } of rows) {
        const x0 = w / 2 - half, dx = (2 * half) / (STEPS - 1), on = hit === l.symbol
        g.globalAlpha = Math.min(1, z * 5) * Math.min(1, (1 - z) * 6) // in from the haze, out under the edge
        g.beginPath()
        l.y.forEach((y, i) => g.lineTo(x0 + i * dx, base - y * tall))
        const top = new Path2D()
        l.y.forEach((y, i) => top.lineTo(x0 + i * dx, base - y * tall))
        g.lineTo(x0 + 2 * half, base + 40); g.lineTo(x0, base + 40); g.closePath()
        g.fillStyle = ink.ground; g.fill() // each line hides what stands behind it
        const color = (l.pct ?? 0) >= 0 ? ink.up : ink.down
        g.strokeStyle = color; g.lineWidth = on ? 2.4 : 0.9 + 0.9 * z
        g.globalAlpha *= on ? 1 : hit ? 0.35 : 0.5 + 0.4 * z
        g.stroke(top)
        if (!on && !hit) {
          const a = Math.max(0, sweep - 0.14), b = Math.min(1, sweep + 0.14)
          if (b > a) {
            g.save(); g.beginPath(); g.rect(a * w, 0, (b - a) * w, h); g.clip()
            g.globalAlpha = Math.min(1, z * 5) * Math.min(1, (1 - z) * 6) * 0.55; g.stroke(top); g.restore()
          }
        }
      }
      // names go on last, over every line, down the right edge; one that would touch the one above waits its turn
      let above = -99
      for (const { l, z, base, tall, half } of rows) {
        const x0 = w / 2 - half, dx = (2 * half) / (STEPS - 1), on = hit === l.symbol
        if (on || (!hit && z > 0.12 && z < 0.8)) {
          const at = Math.min(STEPS - 1, Math.floor((w - 100 - x0) / dx))
          const y = on ? Math.max(16, base - l.y[at] * tall - 6) : base + 2
          if (!on && y - above < 17) continue
          above = y
          const color = (l.pct ?? 0) >= 0 ? ink.up : ink.down
          g.globalAlpha = on ? 1 : Math.min(1, (z - 0.12) * 10, (0.8 - z) * 12)
          g.font = `${on ? 600 : 500} 11px ${mono}`; g.textAlign = 'right'; g.textBaseline = 'bottom'
          const text = `${tickerOf(l.symbol)}${l.pct === null ? '' : ` ${fmtSigned(l.pct, 2)}%`}`
          const x = w - 10
          const tw = g.measureText(text).width
          g.fillStyle = ink.ground; g.fillRect(x - tw - 4, y - 14, tw + 8, 15)
          g.fillStyle = on || (l.pct ?? 0) < 0 ? color : ink.label; g.fillText(text, x, y)
        }
      }
      g.globalAlpha = 1
      el.style.cursor = hit ? 'pointer' : ''
    }
    const frame = (t: number) => {
      raf = 0
      if (!seen || document.hidden) return
      if (t - last >= 32) { // 30 frames a second is plenty for something this slow
        const dt = Math.min(0.1, (t - last) / 1000)
        last = t
        if (!hit) travel = (travel + dt / LAP_S) % 1
        if (lines.current.length) rise += (1 - rise) * Math.min(1, dt * 2.6) // flat until the prices arrive, then it stands up
        draw()
      }
      raf = requestAnimationFrame(frame)
    }
    const wake = () => {
      if (still.matches) { rise = 1; draw() } else if (!raf) raf = requestAnimationFrame(frame)
    }
    const size = () => {
      const dpr = Math.min(devicePixelRatio || 1, 2)
      w = el.clientWidth; h = el.clientHeight
      el.width = Math.round(w * dpr); el.height = Math.round(h * dpr); g.setTransform(dpr, 0, 0, dpr, 0, 0)
      draw()
    }
    const move = (e: PointerEvent) => { mouse = { x: e.offsetX, y: e.offsetY }; if (still.matches) draw() }
    const leave = () => { mouse = null; if (still.matches) draw() }
    const click = () => { if (hit) setState({ symbol: hit, view: 'chart' }) }
    const ro = new ResizeObserver(size); ro.observe(el)
    const io = new IntersectionObserver(([e]) => { seen = e.isIntersecting; if (seen) wake() }); io.observe(el)
    redraw.current = wake
    document.addEventListener('visibilitychange', wake)
    still.addEventListener('change', wake)
    el.addEventListener('pointermove', move); el.addEventListener('pointerleave', leave); el.addEventListener('click', click)
    wake()
    return () => {
      cancelAnimationFrame(raf); ro.disconnect(); io.disconnect(); redraw.current = () => {}
      document.removeEventListener('visibilitychange', wake); still.removeEventListener('change', wake)
      el.removeEventListener('pointermove', move); el.removeEventListener('pointerleave', leave); el.removeEventListener('click', click)
    }
  }, [])
  return <canvas ref={canvas} className="ridge" aria-hidden="true" />
}
