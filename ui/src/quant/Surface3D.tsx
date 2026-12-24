// A 3D surface on a 2D canvas, drawn back to front (painter's algorithm), so no 3D library is needed.
// Drag rotates, pinch (or ctrl/⌘ + scroll) zooms, the arrow keys rotate, 0 resets. Height and colour both carry
// the value; colour is one hue from dark to light unless `ramp` names other stops. Cells with a missing corner are left
// open, never filled in. `walls` draws the two back walls with a value grid (the options-desk look); `flat` looks
// straight down, which turns the surface into a heat map.
import { useEffect, useRef, useState, type KeyboardEvent, type PointerEvent, type ReactNode } from 'react'
import { extent, Readout, ticks, useWidth } from './charts'

const HOME = { yaw: -0.62, pitch: 0.5, zoom: 1 }
const FLAT = { yaw: 0, pitch: Math.PI / 2 - 0.02, zoom: 0.92 }
const RAMP = ['--q-surf-lo', '--q-surf-hi']
const ZH = 0.95 // height of the value axis, in floor half-widths
const MAX_LABELS = 6

function rgb(hex: string): [number, number, number] {
  const h = hex.trim().replace('#', '')
  return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16)) as [number, number, number]
}

export function Surface3D({ z, cols, rows, colTitle, rowTitle, fmt, h, label, idle, tip, walls = false, flat = false, ramp = RAMP, colStep }: {
  z: (number | null)[][]; cols: string[]; rows: string[]; colTitle: string; rowTitle: string
  fmt: (v: number) => string; h: number; label: string; idle: ReactNode
  tip: (row: number, col: number, v: number) => ReactNode
  /** back walls with a value grid · top-down view · CSS colour variables from low to high (a module constant, not a fresh array) */
  walls?: boolean; flat?: boolean; ramp?: string[]
  /** label every nth column, when the automatic spacing would land between round values */
  colStep?: number
}) {
  const [wrap, w] = useWidth()
  const canvas = useRef<HTMLCanvasElement>(null)
  const [view, setView] = useState(HOME)
  const [hover, setHover] = useState<[number, number] | null>(null)
  const drag = useRef<{ x: number; y: number } | null>(null)
  const pts = useRef<{ r: number; c: number; x: number; y: number }[]>([])
  const home = flat ? FLAT : HOME
  const wasFlat = useRef(flat)
  useEffect(() => { // the Flat switch moves the camera; dragging afterwards is free again
    if (wasFlat.current !== flat) { wasFlat.current = flat; setView(home) }
    else if (flat) setView(FLAT)
  }, [flat])

  useEffect(() => {
    const cv = canvas.current
    if (!cv || !w) return
    const dpr = window.devicePixelRatio || 1
    cv.width = w * dpr; cv.height = h * dpr
    const g = cv.getContext('2d')!
    g.setTransform(dpr, 0, 0, dpr, 0, 0)
    g.clearRect(0, 0, w, h)
    const css = getComputedStyle(cv)
    // the canvas turns any CSS colour into #rrggbb, so the two ends can be mixed here whatever syntax the tokens use
    const hex = (name: string) => { g.fillStyle = css.getPropertyValue(name).trim(); return rgb(g.fillStyle as string) }
    const stops = ramp.map(hex)
    const shade = (t: number) => { // position 0..1 along the ramp's stops
      const f = Math.max(0, Math.min(1, t)) * (stops.length - 1), i = Math.min(stops.length - 2, Math.floor(f))
      return `rgb(${stops[i].map((v, k) => Math.round(v + (stops[i + 1][k] - v) * (f - i))).join(' ')})`
    }
    const ink = css.getPropertyValue('--faint').trim(), rule = css.getPropertyValue('--line-strong').trim()
    const seam = css.getPropertyValue('--panel-2').trim(), mark = css.getPropertyValue('--text-1').trim()
    const [z0, z1] = extent(z.flat())
    const nr = z.length, nc = cols.length
    const sin = Math.sin(view.yaw), cos = Math.cos(view.yaw), sp = Math.sin(view.pitch), cp = Math.cos(view.pitch)
    const S = Math.min(w, h * 1.3) * 0.3 * view.zoom, cx = w / 2, cy = h / 2 - 4
    /** floor position (-1..1 each way) and height (0..ZH) → screen x, y and depth (larger is nearer the viewer) */
    const project = (X: number, Y: number, Z: number) => {
      const xr = X * cos - Y * sin, yr = X * sin + Y * cos
      return [cx + S * xr, cy + S * (yr * sp - (Z - ZH / 2) * cp), yr] as const
    }
    const fx = (c: number) => (nc < 2 ? 0 : (c / (nc - 1)) * 2 - 1), fy = (r: number) => (nr < 2 ? 0 : (r / (nr - 1)) * 2 - 1)
    const fz = (v: number) => (z1 === z0 ? ZH / 2 : ((v - z0) / (z1 - z0)) * ZH)

    // floor outline and the value axis, behind the surface
    g.lineWidth = 1; g.strokeStyle = rule; g.fillStyle = ink
    g.font = `400 10.5px ${css.getPropertyValue('--font')}`
    const corners = ([[-1, -1], [1, -1], [1, 1], [-1, 1]] as const).map(([X, Y]) => ({ X, Y, p: project(X, Y, 0) }))
    g.beginPath(); corners.forEach(({ p }, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); g.stroke()
    const edgeY = cos >= 0 ? 1 : -1, edgeX = sin >= 0 ? 1 : -1 // the floor edges nearest the viewer
    const zt = ticks(z0, z1, 4)
    g.textBaseline = 'middle'
    if (walls && cp < 0.2) {
      // seen from above the walls are edge-on: the colour key carries the values
    } else if (walls) {
      // the two walls behind the surface, each with a line per value tick and six uprights; values on both outer edges
      const seg = (a: readonly number[], b: readonly number[]) => { g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke() }
      const wall = (ax: number, ay: number, bx: number, by: number) => {
        const q = [project(ax, ay, 0), project(bx, by, 0), project(bx, by, ZH), project(ax, ay, ZH)]
        g.beginPath(); q.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath()
        g.globalAlpha = 0.16; g.fillStyle = rule; g.fill(); g.globalAlpha = 0.55
        for (const v of zt) seg(project(ax, ay, fz(v)), project(bx, by, fz(v)))
        for (let i = 0; i <= 6; i++) { const X = ax + (bx - ax) * i / 6, Y = ay + (by - ay) * i / 6; seg(project(X, Y, 0), project(X, Y, ZH)) }
        g.globalAlpha = 1
      }
      wall(-edgeX, -edgeY, edgeX, -edgeY); wall(-edgeX, -edgeY, -edgeX, edgeY)
      g.fillStyle = ink
      for (const [X, Y] of [[edgeX, -edgeY], [-edgeX, edgeY]]) {
        const side = project(X, Y, 0)[0] < cx ? -1 : 1
        g.textAlign = side < 0 ? 'right' : 'left'
        for (const v of zt) {
          const p = project(X, Y, fz(v))
          seg(p, [p[0] + 4 * side, p[1]]); g.fillText(fmt(v), p[0] + 7 * side, p[1])
        }
      }
    } else {
      const post = corners.reduce((a, b) => (b.p[0] < a.p[0] ? b : a)) // the leftmost corner carries the value axis
      const top = project(post.X, post.Y, ZH)
      g.beginPath(); g.moveTo(post.p[0], post.p[1]); g.lineTo(top[0], top[1]); g.stroke()
      g.textAlign = 'right'
      for (const v of zt) {
        const p = project(post.X, post.Y, fz(v))
        g.beginPath(); g.moveTo(p[0] - 4, p[1]); g.lineTo(p[0], p[1]); g.stroke()
        g.fillText(fmt(v), p[0] - 7, p[1])
      }
    }

    // surface cells, far to near
    const vert = z.map((row, r) => row.map((v, c) => (v === null ? null : project(fx(c), fy(r), fz(v)))))
    const cells: { d: number; q: (readonly [number, number, number])[]; t: number }[] = []
    for (let r = 0; r < nr - 1; r++) for (let c = 0; c < nc - 1; c++) {
      const q = [vert[r][c], vert[r][c + 1], vert[r + 1][c + 1], vert[r + 1][c]]
      if (q.some((p) => p === null)) continue
      const vals = [z[r][c]!, z[r][c + 1]!, z[r + 1][c + 1]!, z[r + 1][c]!]
      const mean = vals.reduce((a, b) => a + b, 0) / 4
      cells.push({ d: q.reduce((a, p) => a + p![2], 0), q: q as (readonly [number, number, number])[], t: z1 === z0 ? 0.5 : (mean - z0) / (z1 - z0) })
    }
    cells.sort((a, b) => a.d - b.d)
    g.strokeStyle = seam; g.lineWidth = 0.5
    for (const { q, t } of cells) {
      g.fillStyle = shade(t)
      g.beginPath(); q.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); g.fill(); g.stroke()
    }

    // floor labels on the two edges nearest the viewer, in front of the surface. Axis titles go first and always
    // print; a tick label that would touch another label or leave the canvas is skipped, so nothing overlaps.
    g.fillStyle = ink; g.textBaseline = 'middle'
    const placed: number[][] = []
    const put = (text: string, x: number, y: number, align: CanvasTextAlign, force: boolean) => {
      const tw = g.measureText(text).width
      if (force) { x = Math.max(tw / 2 + 4, Math.min(w - tw / 2 - 4, x)); y = Math.max(9, Math.min(h - 9, y)) }
      const x0 = align === 'right' ? x - tw : align === 'center' ? x - tw / 2 : x
      const box = [x0 - 4, y - 8, x0 + tw + 4, y + 8]
      const clash = placed.some((b) => box[0] < b[2] && box[2] > b[0] && box[1] < b[3] && box[3] > b[1])
      if (!force && (clash || box[0] < 0 || box[2] > w || box[1] < 0 || box[3] > h)) return
      placed.push(box); g.textAlign = align; g.fillText(text, x, y)
    }
    const axes = [
      { n: nc, at: (i: number, off: number) => project(fx(i), edgeY * off, 0), text: cols, title: colTitle },
      { n: nr, at: (i: number, off: number) => project(edgeX * off, fy(i), 0), text: rows, title: rowTitle },
    ]
    for (const a of axes) { const p = a.at((a.n - 1) / 2, 1.5); put(a.title, p[0], p[1], 'center', true) }
    for (const a of axes) {
      const step = (a.text === cols && colStep) || Math.ceil(a.n / MAX_LABELS)
      for (let i = 0; i < a.n; i += step) {
        const inner = a.at(i, 1), p = a.at(i, 1.14)
        put(a.text[i], p[0], p[1], p[0] < inner[0] - 1 ? 'right' : p[0] > inner[0] + 1 ? 'left' : 'center', false)
      }
    }

    pts.current = vert.flatMap((row, r) => row.flatMap((p, c) => (p ? [{ r, c, x: p[0], y: p[1] }] : [])))
    const hp = hover && vert[hover[0]]?.[hover[1]]
    if (hp) { g.beginPath(); g.arc(hp[0], hp[1], 4.5, 0, Math.PI * 2); g.strokeStyle = mark; g.lineWidth = 2; g.stroke() }
  }, [z, cols, rows, colTitle, rowTitle, fmt, w, h, view, hover, walls, ramp, colStep])

  useEffect(() => { // pinch arrives as ctrl + wheel; a plain two-finger scroll must keep scrolling the page
    const cv = canvas.current
    if (!cv) return
    const wheel = (e: WheelEvent) => {
      if (!e.ctrlKey && !e.metaKey) return
      e.preventDefault()
      setView((v) => ({ ...v, zoom: Math.max(0.6, Math.min(2, v.zoom * Math.exp(-e.deltaY * 0.01))) }))
    }
    cv.addEventListener('wheel', wheel, { passive: false })
    return () => cv.removeEventListener('wheel', wheel)
  }, [])

  const move = (e: PointerEvent<HTMLCanvasElement>) => {
    if (drag.current) {
      const dx = e.clientX - drag.current.x, dy = e.clientY - drag.current.y
      drag.current = { x: e.clientX, y: e.clientY }
      // the near side follows the pointer: drag left and the surface turns left, drag down and it tips down
      setView((v) => ({ ...v, yaw: v.yaw - dx * 0.01, pitch: Math.max(0.12, Math.min(1.35, v.pitch + dy * 0.008)) }))
      return
    }
    const b = e.currentTarget.getBoundingClientRect(), mx = e.clientX - b.left, my = e.clientY - b.top
    let best: { r: number; c: number } | null = null, bd = 18 * 18
    for (const p of pts.current) { const d = (p.x - mx) ** 2 + (p.y - my) ** 2; if (d < bd) { bd = d; best = p } }
    setHover((cur) => (best ? (cur && cur[0] === best.r && cur[1] === best.c ? cur : [best.r, best.c]) : null))
  }
  const key = (e: KeyboardEvent) => {
    const k = e.key
    const next = k === 'ArrowLeft' ? { yaw: view.yaw + 0.12 } : k === 'ArrowRight' ? { yaw: view.yaw - 0.12 }
      : k === 'ArrowUp' ? { pitch: Math.max(0.12, view.pitch - 0.07) } : k === 'ArrowDown' ? { pitch: Math.min(1.35, view.pitch + 0.07) }
      : k === '+' || k === '=' ? { zoom: Math.min(2, view.zoom * 1.1) } : k === '-' ? { zoom: Math.max(0.6, view.zoom / 1.1) }
      : k === '0' || k === 'Home' ? home : null
    if (!next) return
    e.preventDefault(); setView({ ...view, ...next })
  }
  const v = hover ? z[hover[0]]?.[hover[1]] : null
  return (
    <>
      <Readout>{hover && v !== null && v !== undefined ? tip(hover[0], hover[1], v) : idle}</Readout>
      <div ref={wrap} className="q-plot q-surface" style={{ height: h }}>
        <canvas ref={canvas} style={{ width: w, height: h }} role="img" aria-label={label} tabIndex={0} onKeyDown={key}
          onPointerDown={(e) => { e.currentTarget.setPointerCapture(e.pointerId); drag.current = { x: e.clientX, y: e.clientY }; setHover(null) }}
          onPointerMove={move} onPointerUp={() => { drag.current = null }} onPointerCancel={() => { drag.current = null }}
          onPointerLeave={() => { if (!drag.current) setHover(null) }} onDoubleClick={() => setView(home)} />
        <span className="q-surface-key num" aria-hidden="true">
          <i style={ramp === RAMP ? undefined : { background: `linear-gradient(90deg, ${ramp.map((c) => `var(${c})`).join(', ')})` }} />{fmt(extent(z.flat())[0])} to {fmt(extent(z.flat())[1])}
        </span>
      </div>
    </>
  )
}
