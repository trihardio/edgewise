// A 3D point cloud (with optional polylines and labels) on a 2D canvas, drawn back to front, no 3D library.
// Same camera as Surface3D: drag rotates, pinch (or ctrl/⌘ + scroll) zooms, arrow keys rotate, 0 or double-click resets.
// `orbit` turns the camera slowly (never under prefers-reduced-motion). Colour comes from CSS variables along `ramp`.
// `scale="equal"` keeps one unit the same length on every axis (PCA: a long PC1 must look long); "each" fills the cube.
import { useEffect, useRef, useState, type KeyboardEvent, type PointerEvent, type ReactNode } from 'react'
import { Readout, useWidth } from './charts'

export interface CloudPoint { x: number; y: number; z: number; /** 0..1 along the ramp */ t: number; /** radius in px */ r?: number }
export interface CloudLine { pts: [number, number, number][]; /** CSS variable, e.g. '--text-1' */ color: string; width?: number }
export interface CloudLabel { at: [number, number, number]; text: string }

const HOME = { yaw: -0.62, pitch: 0.42, zoom: 1 }
const RAMP = ['--data-2', '--data']

function rgb(hex: string): [number, number, number] {
  const h = hex.trim().replace('#', '')
  return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16)) as [number, number, number]
}

export function Cloud3D({ points, lines = [], labels = [], titles, h, label, idle, tip, ramp = RAMP, scale = 'each', orbit = false, home = HOME }: {
  points: CloudPoint[]; lines?: CloudLine[]; labels?: CloudLabel[]
  /** axis titles: x, y, z (z is up) */
  titles: [string, string, string]
  h: number; label: string; idle: ReactNode; tip: (i: number) => ReactNode
  ramp?: string[]; scale?: 'equal' | 'each'; orbit?: boolean; home?: { yaw: number; pitch: number; zoom: number }
}) {
  const [wrap, w] = useWidth()
  const canvas = useRef<HTMLCanvasElement>(null)
  const [view, setView] = useState(home)
  const [hover, setHover] = useState<number | null>(null)
  const drag = useRef<{ x: number; y: number } | null>(null)
  const screen = useRef<Float32Array>(new Float32Array(0))

  useEffect(() => { // slow turn; stops while dragging and under reduced motion
    if (!orbit || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
    let raf = 0
    const step = () => { if (!drag.current) setView((v) => ({ ...v, yaw: v.yaw + 0.0035 })); raf = requestAnimationFrame(step) }
    raf = requestAnimationFrame(step)
    return () => cancelAnimationFrame(raf)
  }, [orbit])

  useEffect(() => {
    const cv = canvas.current
    if (!cv || !w) return
    const dpr = window.devicePixelRatio || 1
    cv.width = w * dpr; cv.height = h * dpr
    const g = cv.getContext('2d')!
    g.setTransform(dpr, 0, 0, dpr, 0, 0)
    g.clearRect(0, 0, w, h)
    const css = getComputedStyle(cv)
    const hex = (name: string) => { g.fillStyle = css.getPropertyValue(name).trim(); return rgb(g.fillStyle as string) }
    const stops = ramp.map(hex)
    const shade = (t: number, a: number) => {
      const f = Math.max(0, Math.min(1, t)) * (stops.length - 1), i = Math.min(stops.length - 2, Math.floor(f))
      return `rgb(${stops[i].map((v, k) => Math.round(v + (stops[i + 1][k] - v) * (f - i))).join(' ')} / ${a.toFixed(3)})`
    }
    const ink = css.getPropertyValue('--faint').trim(), rule = css.getPropertyValue('--line-strong').trim()
    const mark = css.getPropertyValue('--text-1').trim(), font = css.getPropertyValue('--font')

    // centre and scale every axis into -1..1 (or one shared scale). Points set the box by their 0.5-99.5% range, so a few
    // extreme days (a 28% gap in a basket) do not shrink the cloud to a dot; those points are still drawn, past the box.
    const fixed = [...lines.flatMap((l) => l.pts), ...labels.map((l) => l.at)]
    const xyz = points.map((p) => [p.x, p.y, p.z])
    const span = (k: number): [number, number] => {
      const v = xyz.map((p) => p[k]).sort((a, b) => a - b), f = fixed.map((p) => p[k])
      const cut = v.length >= 200 ? Math.floor(v.length * 0.005) : 0
      const pl = v.length ? [v[cut], v[v.length - 1 - cut]] : []
      return [Math.min(...pl, ...f), Math.max(...pl, ...f)]
    }
    const spans = [0, 1, 2].map(span), lo = spans.map((s) => s[0]), hi = spans.map((s) => s[1])
    const mid = lo.map((v, k) => (v + hi[k]) / 2), half = lo.map((v, k) => Math.max((hi[k] - v) / 2, 1e-12))
    const big = Math.max(...half)
    const norm = (p: number[]) => p.map((v, k) => (v - mid[k]) / (scale === 'equal' ? big : half[k]))
    const sin = Math.sin(view.yaw), cos = Math.cos(view.yaw), sp = Math.sin(view.pitch), cp = Math.cos(view.pitch)
    const S = Math.min(w, h * 1.3) * 0.3 * view.zoom, cx = w / 2, cy = h / 2
    const project = (q: number[]) => {
      const [X, Y, Z] = norm(q)
      const xr = X * cos - Y * sin, yr = X * sin + Y * cos
      return [cx + S * xr, cy + S * (yr * sp - Z * cp), yr] as const
    }

    // the cube's floor and its three axis titles, behind everything
    g.lineWidth = 1; g.strokeStyle = rule; g.fillStyle = ink; g.font = `400 10.5px ${font}`; g.textAlign = 'center'
    const corner = (a: number, b: number, c: number) => project([mid[0] + a * (scale === 'equal' ? big : half[0]), mid[1] + b * (scale === 'equal' ? big : half[1]), mid[2] + c * (scale === 'equal' ? big : half[2])])
    const floor = [corner(-1, -1, -1), corner(1, -1, -1), corner(1, 1, -1), corner(-1, 1, -1)]
    g.beginPath(); floor.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); g.stroke()
    const up = [corner(-1, -1, -1), corner(-1, -1, 1)]
    g.beginPath(); g.moveTo(up[0][0], up[0][1]); g.lineTo(up[1][0], up[1][1]); g.stroke()
    const tx = corner(0, -1.25, -1), ty = corner(-1.25, 0, -1), tz = corner(-1, -1, 1.12)
    g.fillText(titles[0], tx[0], tx[1]); g.fillText(titles[1], ty[0], ty[1]); g.fillText(titles[2], tz[0], tz[1])

    // points back to front; nearer points are larger and more opaque (depth reads without a lighting model)
    const pr = points.map((p, i) => { const s = project([p.x, p.y, p.z]); return { i, x: s[0], y: s[1], d: s[2] } })
    const sx = new Float32Array(points.length * 2)
    pr.forEach((p) => { sx[p.i * 2] = p.x; sx[p.i * 2 + 1] = p.y })
    screen.current = sx
    pr.sort((a, b) => a.d - b.d)
    for (const p of pr) {
      const q = points[p.i], near = (p.d + 1.8) / 3.6
      g.beginPath(); g.arc(p.x, p.y, (q.r ?? 2.6) * (0.75 + 0.5 * near), 0, Math.PI * 2)
      g.fillStyle = shade(q.t, 0.35 + 0.6 * near); g.fill()
    }
    for (const l of lines) {
      g.strokeStyle = css.getPropertyValue(l.color).trim(); g.lineWidth = l.width ?? 1.5
      g.beginPath(); l.pts.forEach((q, i) => { const s = project(q); if (i) g.lineTo(s[0], s[1]); else g.moveTo(s[0], s[1]) }); g.stroke()
    }
    g.fillStyle = mark; g.font = `500 13px ${font}`; g.textAlign = 'left'
    for (const l of labels) { const s = project(l.at); g.fillText(l.text, s[0] + 6, s[1] - 6) }
    if (hover !== null && hover < points.length) {
      g.beginPath(); g.arc(sx[hover * 2], sx[hover * 2 + 1], 5, 0, Math.PI * 2); g.strokeStyle = mark; g.lineWidth = 2; g.stroke()
    }
  }, [points, lines, labels, titles, w, h, view, hover, ramp, scale])

  useEffect(() => { // pinch arrives as ctrl + wheel; a plain two-finger scroll must keep scrolling the page
    const cv = canvas.current
    if (!cv) return
    const wheel = (e: WheelEvent) => {
      if (!e.ctrlKey && !e.metaKey) return
      e.preventDefault()
      setView((v) => ({ ...v, zoom: Math.max(0.5, Math.min(3, v.zoom * Math.exp(-e.deltaY * 0.01))) }))
    }
    cv.addEventListener('wheel', wheel, { passive: false })
    return () => cv.removeEventListener('wheel', wheel)
  }, [])

  const move = (e: PointerEvent<HTMLCanvasElement>) => {
    if (drag.current) {
      const dx = e.clientX - drag.current.x, dy = e.clientY - drag.current.y
      drag.current = { x: e.clientX, y: e.clientY }
      setView((v) => ({ ...v, yaw: v.yaw - dx * 0.01, pitch: Math.max(-1.35, Math.min(1.35, v.pitch + dy * 0.008)) }))
      return
    }
    const b = e.currentTarget.getBoundingClientRect(), mx = e.clientX - b.left, my = e.clientY - b.top
    const s = screen.current
    let best: number | null = null, bd = 12 * 12
    for (let i = 0; i < s.length / 2; i++) { const d = (s[i * 2] - mx) ** 2 + (s[i * 2 + 1] - my) ** 2; if (d < bd) { bd = d; best = i } }
    setHover(best)
  }
  const key = (e: KeyboardEvent) => {
    const k = e.key
    const next = k === 'ArrowLeft' ? { yaw: view.yaw + 0.12 } : k === 'ArrowRight' ? { yaw: view.yaw - 0.12 }
      : k === 'ArrowUp' ? { pitch: Math.max(-1.35, view.pitch - 0.07) } : k === 'ArrowDown' ? { pitch: Math.min(1.35, view.pitch + 0.07) }
      : k === '+' || k === '=' ? { zoom: Math.min(3, view.zoom * 1.1) } : k === '-' ? { zoom: Math.max(0.5, view.zoom / 1.1) }
      : k === '0' || k === 'Home' ? home : null
    if (!next) return
    e.preventDefault(); setView({ ...view, ...next })
  }
  return (
    <>
      <Readout>{hover !== null ? tip(hover) : idle}</Readout>
      <div ref={wrap} className="q-plot q-surface" style={{ height: h }}>
        <canvas ref={canvas} style={{ width: w, height: h }} role="img" aria-label={label} tabIndex={0} onKeyDown={key}
          onPointerDown={(e) => { e.currentTarget.setPointerCapture(e.pointerId); drag.current = { x: e.clientX, y: e.clientY }; setHover(null) }}
          onPointerMove={move} onPointerUp={() => { drag.current = null }} onPointerCancel={() => { drag.current = null }}
          onPointerLeave={() => { if (!drag.current) setHover(null) }} onDoubleClick={() => setView(home)} />
      </div>
    </>
  )
}
