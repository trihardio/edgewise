// The five markets where they trade, on a dotted world: a green light while a session is open (D-134's hub map, cut
// down to that one job in D-216). Drawn on a 2D canvas only when something changed, so it costs nothing at rest.
// Drag turns it; a double-click puts it back.
import { useEffect, useMemo, useRef, useState } from 'react'
import { sessions } from '../lib/sessions'
import { inkOf, landMask, loadWorld, rgba, type World } from './geo'
import { ALL, PLACE } from './places'

const TILT = 0.62, PERSP = 0.24 // how far the map leans back, and how much nearer things grow

export function MarketsMap({ tz }: { tz: string }) {
  const ref = useRef<HTMLCanvasElement>(null)
  const [world, setWorld] = useState<World | null>(null)
  useEffect(() => { let on = true; loadWorld().then((w) => on && setWorld(w), () => {}); return () => { on = false } }, [])
  const land = useMemo(() => {
    if (!world) return []
    const is = landMask(world), dots: [number, number][] = []
    for (let lat = -54; lat <= 78; lat += 2.4) for (let lon = -180; lon < 180; lon += 2.4) if (is(lon + 1.2, lat + 1.2)) dots.push([lon + 1.2, lat + 1.2])
    return dots
  }, [world])

  useEffect(() => {
    const cv = ref.current!, g = cv.getContext('2d')!
    const ink = Object.fromEntries(['--text-1', '--text-2', '--mute', '--up', '--bg'].map((t) => [t, inkOf(cv, t)])) as Record<string, [number, number, number]>
    const font = getComputedStyle(cv).fontFamily
    let yaw = 0, raf = 0
    const draw = () => {
      raf = 0
      const w = cv.clientWidth, h = cv.clientHeight, dpr = window.devicePixelRatio || 1
      if (!w || !h) return
      cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr)
      g.setTransform(dpr, 0, 0, dpr, 0, 0)
      const ct = Math.cos(TILT), st = Math.sin(TILT), S = Math.min(w * 0.47, h * 1.02), cx = w / 2, cy = h * 0.56
      const cs = Math.cos(yaw), sn = Math.sin(yaw)
      // the map is a plane 2 wide and 1 deep, north at the back; `up` lifts a point off it
      const at = (lon: number, lat: number, up = 0): [number, number, number] => {
        const X = lon / 180, Z = -lat / 180, x = X * cs - Z * sn, z = X * sn + Z * cs, k = 1 / (1 - (z * st + up * ct) * PERSP)
        return [cx + x * S * k, cy + (z * ct - up * st) * S * k, k]
      }
      g.fillStyle = rgba(ink['--text-2'], 0.3)
      for (const [lon, lat] of land) { const [x, y, k] = at(lon, lat); g.beginPath(); g.arc(x, y, 0.95 * k, 0, 7); g.fill() }
      const now = new Map(sessions(tz).map((s) => [s.label, s]))
      const label = (txt: string, x: number, y: number) => { g.lineJoin = 'round'; g.lineWidth = 4; g.strokeStyle = rgba(ink['--bg'], 0.9); g.strokeText(txt, x, y); g.fillText(txt, x, y) }
      for (const m of ALL) {
        const p = PLACE[m], [x, y] = at(p.lon, p.lat), s = now.get(p.session), c = s?.open ? ink['--up'] : ink['--mute']
        const glow = g.createRadialGradient(x, y, 0, x, y, 26)
        glow.addColorStop(0, rgba(c, s?.open ? 0.4 : 0.12)); glow.addColorStop(1, rgba(c, 0))
        g.fillStyle = glow; g.beginPath(); g.arc(x, y, 26, 0, 7); g.fill()
        g.fillStyle = rgba(c, 1); g.beginPath(); g.arc(x, y, 3.5, 0, 7); g.fill()
        const side = p.left || x > w - 110 ? -1 : 1
        g.textAlign = side < 0 ? 'right' : 'left'; g.textBaseline = 'middle'
        g.font = `600 12px ${font}`; g.fillStyle = rgba(ink['--text-1'], 1); label(p.name, x + side * 10, y - 7)
        g.font = `400 12px ${font}`; g.fillStyle = rgba(s?.open ? ink['--up'] : ink['--mute'], 1); label(s?.state ?? '', x + side * 10, y + 8)
      }
    }
    const ask = () => { if (!raf) raf = requestAnimationFrame(draw) }
    const size = new ResizeObserver(ask); size.observe(cv)
    const clock = window.setInterval(ask, 30_000) // a session opens or closes
    let from: { x: number; yaw: number } | null = null
    const down = (e: PointerEvent) => { from = { x: e.clientX, yaw }; cv.setPointerCapture(e.pointerId) }
    const move = (e: PointerEvent) => { if (from) { yaw = Math.max(-0.5, Math.min(0.5, from.yaw + (e.clientX - from.x) * 0.004)); ask() } }
    const up = () => { from = null }
    const home = () => { yaw = 0; ask() }
    cv.addEventListener('pointerdown', down); cv.addEventListener('pointermove', move); cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); cv.addEventListener('dblclick', home)
    return () => {
      size.disconnect(); window.clearInterval(clock); cancelAnimationFrame(raf)
      cv.removeEventListener('pointerdown', down); cv.removeEventListener('pointermove', move); cv.removeEventListener('pointerup', up); cv.removeEventListener('pointercancel', up); cv.removeEventListener('dblclick', home)
    }
  }, [land, tz])

  const list = sessions(tz)
  return <canvas ref={ref} className="markets-map" role="img" aria-label={`Markets now: ${ALL.map((m) => `${PLACE[m].name} ${list.find((s) => s.label === PLACE[m].session)?.state ?? ''}`).join('; ')}`} />
}
