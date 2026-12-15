// The hub: every screen as one tile under a tilted, dotted world (Rassam's reference of 2026-12-01, D-134). A tile
// shows one live number from its screen. Pointing at a tile, or at its marker over the map, lights the markets that
// screen covers; a click opens it. The five markets sit where they trade and are lit while their session is open.
// Drag turns the map, the wheel zooms it, a double-click puts it back. Drawn on a 2D canvas: no 3D library.
// Behind the map runs the React Bits Aurora (components/Aurora.tsx, from the @react-bits registry; Rassam's ask, D-201).
import { useEffect, useMemo, useRef, useState, type ReactNode, type RefObject } from 'react'
import { api, useQuery, type Market, type Meta } from '../api'
import { NAV } from '../components/AppMenu'
import Aurora from '../components/Aurora'
import { fmtNum, fmtSigned, marketOf, priceDecimals, tickerOf } from '../lib/format'
import { sessions } from '../lib/sessions'
import { setState, useStore, type View } from '../lib/store'
import { inkOf, landMask, loadWorld, rgba, type World } from '../world/geo'
import { ALL, PLACE } from '../world/places'
import './hub.css'

/** Where each screen's marker floats over the map: placed by eye so the twelve do not crowd. */
const SPOT: Partial<Record<View, [lon: number, lat: number, up: number]>> = {
  home: [-26, 66, 0.36], chart: [36, 74, 0.46], screener: [-100, 62, 0.28], brief: [122, 36, 0.36], heatmap: [-58, 80, 0.5],
  world: [68, 62, 0.3], news: [-128, 40, 0.3], insider: [-160, 66, 0.3], tests: [160, 58, 0.28], plan: [94, 54, 0.44], desk: [6, 82, 0.24], atlas: [172, 80, 0.5],
}
const INKS = ['--glow', '--data', '--data-2', '--up', '--text-1'] as const
const HOME_CAM = { yaw: 0, zoom: 1 }
const TILT = 0.92, PERSP = 0.34 // how far the map leans back, and how much nearer things grow

interface Tile { value: string; note: string; viz: ReactNode; markets: Market[]; busy?: boolean }

function Spark({ pts }: { pts: number[] }) {
  if (pts.length < 2) return <svg className="hub-viz" aria-hidden="true" />
  const lo = Math.min(...pts), hi = Math.max(...pts), span = hi - lo || 1
  const d = pts.map((v, i) => `${((i / (pts.length - 1)) * 100).toFixed(1)},${(24 - ((v - lo) / span) * 22).toFixed(1)}`).join(' ')
  return <svg className="hub-viz" viewBox="0 0 100 26" preserveAspectRatio="none" aria-hidden="true"><polyline points={d} fill="none" stroke="currentColor" strokeWidth="1" vectorEffect="non-scaling-stroke" /></svg>
}
/** Small bars. `signed`: rises above a middle line, falls below it, in the market's two colours. */
function Bars({ vals, signed }: { vals: number[]; signed?: boolean }) {
  const top = Math.max(...vals.map(Math.abs), 0) || 1, n = Math.max(vals.length, 1)
  return (
    <svg className="hub-viz" viewBox={`0 0 ${n * 4} 26`} preserveAspectRatio="none" aria-hidden="true">
      {vals.map((v, i) => {
        const h = (Math.abs(v) / top) * (signed ? 12 : 24)
        return <rect key={i} x={i * 4 + 0.5} width="3" y={signed ? (v >= 0 ? 13 - h : 13) : 26 - h} height={Math.max(h, 0.6)} className={signed ? (v >= 0 ? 'hub-up' : 'hub-dn') : undefined} />
      })}
    </svg>
  )
}
const WAIT: Omit<Tile, 'markets'> = { value: '…', note: 'loading', viz: <svg className="hub-viz" aria-hidden="true" />, busy: true }
const none = (what: string): Omit<Tile, 'markets'> => ({ value: 'n/a', note: `${what} did not load`, viz: <svg className="hub-viz" aria-hidden="true" /> })
const count = <T,>(list: T[], key: (x: T) => string): [string, number][] => {
  const m = new Map<string, number>()
  for (const x of list) m.set(key(x), (m.get(key(x)) ?? 0) + 1)
  return [...m].sort(([a], [b]) => a.localeCompare(b))
}

/** One number from each screen. Every figure is that screen's own data, read again on its own timer. */
function useTiles(): Partial<Record<View, Tile>> {
  const symbol = useStore((s) => s.symbol)
  const movers = useQuery('hub:movers', () => api.movers(20), 60_000)
  const quote = useQuery(`hub:quote:${symbol}`, () => api.quotes([symbol]), 60_000)
  const spark = useQuery(`hub:spark:${symbol}`, () => api.sparklines([symbol]), 300_000)
  const scanIdx = useQuery('hub:scan:idx', () => api.scanToday('idx', 'swing'), 300_000)
  const scanCrypto = useQuery('hub:scan:crypto', () => api.scanToday('crypto', 'swing'), 300_000)
  const call = useQuery('hub:call', api.briefCall, 300_000)
  const vix = useQuery('hub:vix', api.quant.vix, 300_000)
  const cal = useQuery('hub:calendar', api.quant.calendar, 300_000)
  const breaking = useQuery('hub:breaking', api.breaking, 120_000)
  const grades = useQuery('hub:grades', api.strategyGrades, 300_000)
  const paper = useQuery('hub:paper', api.paper, 60_000)
  const bots = useQuery('hub:bots', api.bots, 600_000)
  const atlas = useQuery('hub:atlas', api.atlas, 600_000)
  const chain = useQuery('hub:onchain', () => api.onchain(false), 60_000) // reads only: the live feeds start on the Insider screen
  const from = <T,>(q: { data?: T; error?: unknown }, what: string, make: (d: T) => Omit<Tile, 'markets'>) => (q.data ? make(q.data) : q.error ? none(what) : WAIT)

  return {
    home: { markets: ALL, ...from(movers, 'The movers', (d) => {
      const top = [...d.movers].sort((a, b) => Math.abs(b.change_pct) - Math.abs(a.change_pct))[0]
      return top ? { value: `${fmtSigned(top.change_pct, 2)}%`, note: `${top.ticker}, the largest move in ${d.window}`, viz: <Bars signed vals={[...d.movers].sort((a, b) => b.change_pct - a.change_pct).map((m) => m.change_pct)} /> } : none('The movers')
    }) },
    chart: { markets: [marketOf(symbol)], ...from(quote, 'The quote', (d) => {
      const q = d.quotes[0]
      if (!q || q.last === null) return none('The quote')
      return { value: fmtNum(q.last, priceDecimals(symbol, q.last)), note: `${tickerOf(symbol)}${q.change_pct === null ? '' : `, ${fmtSigned(q.change_pct, 2)}% on the day`}`, viz: <Spark pts={spark.data?.sparks[0]?.points ?? []} /> }
    }) },
    screener: { markets: ['idx', 'us', 'crypto'], ...(scanIdx.data && scanCrypto.data
      ? { value: String(scanIdx.data.rows.length + scanCrypto.data.rows.length), note: `swing setups today: IDX ${scanIdx.data.rows.length}, crypto ${scanCrypto.data.rows.length}`, viz: <Bars vals={[scanIdx.data.rows.length, scanCrypto.data.rows.length, scanIdx.data.runs.length, scanCrypto.data.runs.length]} /> }
      : scanIdx.error || scanCrypto.error ? none("Today's scans") : WAIT) },
    brief: { markets: ['idx', 'crypto'], ...from(call, 'The IHSG call', (d) => {
      const next = d.horizons.find((h) => h.key === 'next') ?? d.horizons[0]
      return next ? { value: `${Math.round(next.morning.p_up * 100)}%`, note: `chance the IHSG closes higher: ${next.morning.call.toLowerCase()}`, viz: <Bars vals={d.horizons.map((h) => h.morning.p_up)} /> } : none('The IHSG call')
    }) },
    heatmap: { markets: ALL, ...from(vix, 'The VIX', (d) => ({ value: fmtNum(d.now.VIX.value, 2), note: `VIX, ${d.mood.toLowerCase()}, ${fmtSigned(d.now.VIX.change, 2)} on the day`, viz: <Spark pts={d.series.VIX.slice(-90).map((p) => p[1])} /> })) },
    world: { markets: ['us', 'forex', 'idx', 'commodity'], ...from(cal, 'The calendar', (d) => {
      const now = Date.now() / 1000, ahead = d.events.filter((e) => e.time >= now), high = ahead.filter((e) => e.impact === 'High')
      const days = Array.from({ length: 7 }, (_, i) => ahead.filter((e) => Math.floor((e.time - now) / 86400) === i).length)
      const hours = high[0] ? (high[0].time - now) / 3600 : 0
      return { value: String(high.length), note: high[0] ? `high-impact releases ahead; next: ${high[0].currency} ${high[0].title}, in ${hours < 48 ? `${Math.max(1, Math.round(hours))} h` : `${Math.round(hours / 24)} days`}` : 'high-impact releases ahead this week', viz: <Bars vals={days} /> }
    }) },
    news: { markets: ALL, ...from(breaking, 'Breaking news', (d) => {
      const per = Array.from({ length: d.hours }, (_, i) => d.items.filter((n) => Math.floor((d.fetched_at - n.published) / 3600) === d.hours - 1 - i).length)
      return { value: String(d.items.length), note: d.items[0] ? `breaking in ${d.hours} h; newest from ${d.items[0].source}` : `nothing breaking in ${d.hours} h`, viz: <Bars vals={per} /> }
    }) },
    insider: { markets: ['crypto'], ...from(chain, 'The on-chain feeds', (d) => ({ value: fmtNum(d.counts.btc + d.counts.eth, 0), note: `big on-chain moves recorded in ${d.config.keep_hours} h${d.watching ? ', feeds running' : ''}`, viz: <Bars vals={d.core.assets.map((a) => a.events)} /> })) },
    tests: { markets: [...new Set((grades.data?.grades ?? []).flatMap((g) => (g.market ? [g.market] : [])))], ...from(grades, 'The strategy grades', (d) => {
      const by = count(d.grades, (g) => g.grade), good = d.grades.filter((g) => g.grade === 'A' || g.grade === 'B').length
      return { value: `${good} of ${d.grades.length}`, note: `strategies graded B or better (${by.map(([g, n]) => `${g} ${n}`).join(', ')})`, viz: <Bars vals={by.map(([, n]) => n)} /> }
    }) },
    plan: { markets: [...new Set((paper.data?.positions ?? []).map((p) => p.market as Market))], ...from(paper, 'The paper book', (d) => {
      const by = count(d.positions, (p) => p.market)
      return { value: String(d.positions.length), note: `paper positions open, ${d.orders.length} orders waiting${by.length ? ` (${by.map(([m, n]) => `${m} ${n}`).join(', ')})` : ''}`, viz: <Bars vals={by.map(([, n]) => n)} /> }
    }) },
    desk: { markets: ALL, ...from(bots, 'The bots', (d) => ({ value: String(d.bots.length), note: `bots with ${d.bots.reduce((n, b) => n + b.subagents.length, 0)} subagents between them`, viz: <Bars vals={d.bots.map((b) => b.subagents.length)} /> })) },
    atlas: { markets: [], ...from(atlas, 'The atlas', (d) => ({ value: fmtNum(d.nodes.length, 0), note: `notes, bots, tools and strategies, with ${fmtNum(d.edges.length, 0)} links`, viz: <Bars vals={d.regions.map((r) => r.count)} /> })) },
  }
}

function mulberry(seed: number) { return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 } }

/** The map behind the tiles. `active` is the screen whose markets are lit; `onPoint` and `onOpen` answer the pointer. */
function Scene({ active, covers, tz, foot, onPoint, onOpen }: { active: View | null; covers: Partial<Record<View, Market[]>>; tz: string; foot: RefObject<HTMLElement | null>; onPoint: (v: View | null) => void; onOpen: (v: View) => void }) {
  const ref = useRef<HTMLCanvasElement>(null)
  const [world, setWorld] = useState<World | null>(null)
  const live = useRef({ active, covers, cam: { ...HOME_CAM }, spots: [] as { v: View; x: number; y: number }[] })
  live.current.active = active; live.current.covers = covers
  useEffect(() => { let on = true; loadWorld().then((w) => on && setWorld(w), () => {}); return () => { on = false } }, [])
  const land = useMemo(() => {
    if (!world) return []
    const is = landMask(world), dots: [number, number][] = []
    for (let lat = -56; lat <= 82; lat += 2) for (let lon = -180; lon < 180; lon += 2) if (is(lon + 1, lat + 1)) dots.push([lon + 1, lat + 1])
    return dots
  }, [world])

  useEffect(() => {
    const cv = ref.current!, g = cv.getContext('2d')!
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches
    const ink = Object.fromEntries(['--text-1', '--text-2', '--faint', '--up', '--chrome', ...INKS].map((t) => [t, inkOf(cv, t)])) as Record<string, [number, number, number]>
    const font = getComputedStyle(cv).fontFamily
    // a label sits over land dots and light beams: a dark outline under the text keeps it readable
    const label = (txt: string, x: number, y: number) => { g.lineJoin = 'round'; g.lineWidth = 3.5; g.strokeStyle = rgba(ink['--chrome'], 0.85); g.strokeText(txt, x, y); g.fillText(txt, x, y) }
    const rnd = mulberry(7), stars = Array.from({ length: 280 }, () => ({ x: rnd(), y: rnd(), a: 0.15 + rnd() * 0.6, f: 0.4 + rnd() * 1.4, big: rnd() > 0.95 }))
    let raf = 0, last = 0

    const draw = (ms: number) => {
      raf = requestAnimationFrame(draw)
      if (ms - last < 33 || document.hidden) return // 30 frames a second is plenty for drifting light
      last = ms
      const t = still ? 0 : ms / 1000
      const w = cv.clientWidth, h = cv.clientHeight, dpr = window.devicePixelRatio || 1
      if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr) }
      g.setTransform(dpr, 0, 0, dpr, 0, 0)
      g.clearRect(0, 0, w, h)
      const { cam, active: on, covers: cov } = live.current
      const free = h - (foot.current?.offsetHeight ?? 0) // the map keeps to the room above the tiles, which wrap to two rows in a narrow window
      const S = Math.min(w * 0.37, free * 0.9 - 30) * cam.zoom, cx = w / 2, cy = free * 0.68
      const cs = Math.cos(cam.yaw), sn = Math.sin(cam.yaw), ct = Math.cos(TILT), st = Math.sin(TILT)
      // the map is a plane 2 wide and 1 deep, north at the back; `up` lifts a point off it
      const at = (lon: number, lat: number, up = 0): [number, number, number] => {
        const X = lon / 180, Z = -lat / 180, x = X * cs - Z * sn, z = X * sn + Z * cs, k = 1 / (1 - (z * st + up * ct) * PERSP)
        return [cx + x * S * k, cy + (z * ct - up * st) * S * k, k]
      }

      for (const s of stars) {
        const a = s.a * (0.72 + 0.28 * Math.sin(t * s.f + s.x * 40)), x = s.x * w, y = s.y * h
        g.fillStyle = rgba(ink['--text-1'], a)
        g.fillRect(x, y, s.big ? 1.8 : 1, s.big ? 1.8 : 1)
        if (s.big) { g.fillStyle = rgba(ink['--text-1'], a * 0.35); g.fillRect(x - 4, y + 0.4, 9.8, 1); g.fillRect(x + 0.4, y - 4, 1, 9.8) }
      }

      if (world) {
        g.strokeStyle = rgba(ink['--text-2'], 0.26); g.lineWidth = 0.7
        g.beginPath()
        for (const c of world.countries) for (const r of c.rings) {
          if (r[1] < -60) continue // Antarctica: below the dots, it only drew a long line under the map
          for (let i = 0; i < r.length; i += 2) {
            const [x, y] = at(r[i], r[i + 1])
            if (i && Math.abs(r[i] - r[i - 2]) < 90) g.lineTo(x, y); else g.moveTo(x, y) // no stroke across the map where an outline is cut at the date line
          }
        }
        g.stroke()
        g.fillStyle = rgba(ink['--text-2'], 0.46)
        for (const [lon, lat] of land) { const [x, y, k] = at(lon, lat); g.fillRect(x, y, 1.3 * k, 1.3 * k) }
      }

      // the markets: a pool of light and a ring each, bright while the session is open or the lit screen covers it
      const lit = new Set(on ? cov[on] ?? [] : [])
      const open = new Map(sessions(tz).map((s) => [s.label, s]))
      const tint = on ? ink[INKS[Math.max(0, NAV.findIndex((n) => n.view === on)) % INKS.length]] : ink['--glow']
      for (const m of ALL) {
        const p = PLACE[m], [x, y, k] = at(p.lon, p.lat, p.up), s = open.get(p.session), hot = lit.has(m)
        const c = hot ? tint : ink['--text-1'], r = (hot ? 54 : 26) * k
        if (p.up) { // what hangs in orbit: a dotted line down to its shadow on the map
          const [bx, by] = at(p.lon, p.lat)
          g.setLineDash([1.5, 4]); g.strokeStyle = rgba(ink['--text-2'], 0.5); g.lineWidth = 1
          g.beginPath(); g.moveTo(x, y); g.lineTo(bx, by); g.stroke(); g.setLineDash([])
          g.beginPath(); g.ellipse(bx, by, 13 * k, 13 * k * ct, 0, 0, Math.PI * 2); g.stroke()
        }
        g.save(); g.translate(x, y); g.scale(1, p.up ? 1 : ct)
        const glow = g.createRadialGradient(0, 0, 0, 0, 0, r)
        glow.addColorStop(0, rgba(c, hot ? 0.5 : s?.open ? 0.22 : 0.06)); glow.addColorStop(1, rgba(c, 0))
        g.fillStyle = glow; g.beginPath(); g.arc(0, 0, r, 0, Math.PI * 2); g.fill()
        g.restore()
        g.strokeStyle = rgba(c, hot ? 0.95 : s?.open ? 0.7 : 0.3); g.lineWidth = hot ? 1.4 : 1
        g.beginPath(); g.ellipse(x, y, 11 * k, 11 * k * (p.up ? 0.42 : ct), 0, 0, Math.PI * 2); g.stroke()
        g.fillStyle = rgba(s?.open ? ink['--up'] : ink['--faint'], 0.95)
        g.beginPath(); g.arc(x, y, 1.8, 0, Math.PI * 2); g.fill()
        g.font = `${hot ? 600 : 400} 11.5px ${font}`; g.textAlign = p.left ? 'right' : 'left'; g.textBaseline = 'middle'
        g.fillStyle = rgba(ink['--text-1'], hot ? 1 : 0.62)
        label(p.name, x + (p.left ? -16 : 16) * k, y + 14 * k)
        g.fillStyle = rgba(ink['--text-2'], hot ? 0.9 : 0.5)
        label(s ? s.state : '', x + (p.left ? -16 : 16) * k, y + 28 * k)
      }

      // the screens: a small ringed marker each; the lit one sends its light down to the markets it covers
      const spots: typeof live.current.spots = []
      NAV.forEach((n, i) => {
        const sp = SPOT[n.view]
        if (!sp) return
        const bob = still ? 0 : Math.sin(t * 0.6 + i * 1.7) * 0.008, [x, y] = at(sp[0], sp[1], sp[2] + bob), hot = n.view === on
        const c = ink[INKS[i % INKS.length]]
        spots.push({ v: n.view, x, y })
        for (const m of cov[n.view] ?? []) {
          const p = PLACE[m], [ex, ey, ek] = at(p.lon, p.lat, p.up)
          for (let j = 0; j < 7; j++) {
            const off = (j - 3) / 3, mx = (x + ex) / 2 + off * 16, my = (y + ey) / 2, tx = ex + off * 9 * ek, ty = ey + Math.abs(off) * -2
            const beam = g.createLinearGradient(x, y, ex, ey)
            beam.addColorStop(0, rgba(c, hot ? 0.75 : 0.07)); beam.addColorStop(1, rgba(c, hot ? 0.22 : 0.02))
            g.strokeStyle = beam; g.lineWidth = hot ? 0.8 : 0.5
            g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(mx, my, tx, ty); g.stroke()
            if (hot && !still) { // light travelling down the strand
              const u = (t * 0.22 + j / 7 + i * 0.13) % 1, v = 1 - u
              g.fillStyle = rgba(ink['--text-1'], 0.9 * Math.sin(u * Math.PI))
              g.beginPath(); g.arc(v * v * x + 2 * v * u * mx + u * u * tx, v * v * y + 2 * v * u * my + u * u * ty, 1.3, 0, Math.PI * 2); g.fill()
            }
          }
        }
        g.strokeStyle = rgba(hot ? ink['--text-1'] : c, hot ? 0.95 : 0.4); g.lineWidth = 1
        g.beginPath(); g.ellipse(x, y, hot ? 19 : 13, hot ? 7 : 5, -0.25, 0, Math.PI * 2); g.stroke()
        g.beginPath(); g.ellipse(x, y, hot ? 13 : 9, hot ? 4.5 : 3.2, 0.5 + t * (hot ? 0.5 : 0.15), 0, Math.PI * 2); g.stroke()
        g.save(); g.shadowColor = rgba(c, 0.9); g.shadowBlur = hot ? 16 : 6
        g.fillStyle = rgba(hot ? ink['--text-1'] : c, hot ? 1 : 0.6); g.beginPath(); g.arc(x, y, hot ? 3.2 : 2, 0, Math.PI * 2); g.fill()
        g.restore()
        g.font = `${hot ? 600 : 400} ${hot ? 14 : 12.5}px ${font}`; g.textAlign = 'left'; g.textBaseline = 'middle'
        g.fillStyle = rgba(ink['--text-1'], hot ? 1 : 0.42)
        label(n.short, x + (hot ? 28 : 20), y + 1)
      })
      live.current.spots = spots
    }
    raf = requestAnimationFrame(draw)

    // the pointer: over a marker it points at that screen; a drag turns the map; the wheel zooms
    let drag: { x: number; yaw: number; moved: boolean } | null = null
    const near = (e: PointerEvent | MouseEvent) => {
      const r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top
      return live.current.spots.find((s) => Math.hypot(s.x - x + 16, s.y - y) < 34)?.v ?? null
    }
    const move = (e: PointerEvent) => {
      if (drag) {
        if (Math.abs(e.clientX - drag.x) > 4) drag.moved = true
        live.current.cam.yaw = Math.max(-0.7, Math.min(0.7, drag.yaw + (e.clientX - drag.x) * 0.004))
        return
      }
      const v = near(e)
      cv.style.cursor = v ? 'pointer' : 'grab'
      onPoint(v)
    }
    const down = (e: PointerEvent) => { drag = { x: e.clientX, yaw: live.current.cam.yaw, moved: false }; cv.setPointerCapture(e.pointerId) }
    const up = (e: PointerEvent) => { const d = drag; drag = null; const v = near(e); if (d && !d.moved && v) onOpen(v) }
    const wheel = (e: WheelEvent) => { e.preventDefault(); live.current.cam.zoom = Math.max(0.75, Math.min(1.6, live.current.cam.zoom * Math.exp(-e.deltaY * 0.0015))) }
    const home = () => { live.current.cam = { ...HOME_CAM } }
    const leave = () => onPoint(null)
    cv.addEventListener('pointermove', move); cv.addEventListener('pointerdown', down); cv.addEventListener('pointerup', up)
    cv.addEventListener('wheel', wheel, { passive: false }); cv.addEventListener('dblclick', home); cv.addEventListener('pointerleave', leave)
    return () => {
      cancelAnimationFrame(raf)
      cv.removeEventListener('pointermove', move); cv.removeEventListener('pointerdown', down); cv.removeEventListener('pointerup', up)
      cv.removeEventListener('wheel', wheel); cv.removeEventListener('dblclick', home); cv.removeEventListener('pointerleave', leave)
    }
  }, [world, land, tz, foot, onPoint, onOpen])

  return <canvas ref={ref} className="hub-canvas" role="img" aria-label="A map of the world with the five markets and the screens that cover them. The tiles below hold the same screens." />
}

const open = (v: View) => setState({ view: v })

export default function HubView({ meta }: { meta: Meta }) {
  const tiles = useTiles()
  const [tile, setTile] = useState<View | null>(null) // the tile under the pointer or the keyboard
  const [mark, setMark] = useState<View | null>(null) // the marker under the pointer on the map
  const [turn, setTurn] = useState(0) // with nothing pointed at, the light walks from screen to screen
  const foot = useRef<HTMLElement>(null)
  const pointed = tile ?? mark
  useEffect(() => {
    if (pointed || matchMedia('(prefers-reduced-motion: reduce)').matches) return
    const id = setInterval(() => setTurn((n) => (n + 1) % NAV.length), 4200)
    return () => clearInterval(id)
  }, [pointed])
  const active = pointed ?? NAV[turn].view
  const covers = useMemo(() => Object.fromEntries(NAV.map((n) => [n.view, tiles[n.view]?.markets ?? []])) as Partial<Record<View, Market[]>>,
    [NAV.map((n) => (tiles[n.view]?.markets ?? []).join()).join('|')]) // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <div className="hub">
      <div className="hub-aurora"><Aurora /></div>
      <Scene active={active} covers={covers} tz={meta.display_timezone} foot={foot} onPoint={setMark} onOpen={open} />
      <div className="page hub-page">
        <header className="hub-title">
          <h1>Today on the desk</h1>
          <p>Point at a screen to see the markets it covers. Click to open it.</p>
        </header>
        <span />
        <nav ref={foot} className="hub-tiles" aria-label="Screens" onPointerLeave={() => setTile(null)}>
          {NAV.map((n) => {
            const t = tiles[n.view], busy = !t || t.busy === true
            return (
              <button key={n.view} type="button" className="hub-tile" aria-current={n.view === active ? 'true' : undefined} title={n.label}
                data-busy={busy || undefined} aria-busy={busy || undefined}
                onPointerEnter={() => setTile(n.view)} onFocus={() => setTile(n.view)} onBlur={() => setTile(null)} onClick={() => open(n.view)}>
                <span>{n.short}</span>
                <b className="num">{t?.value ?? '…'}</b>
                <small>{t?.note ?? ''}</small>
                {t?.viz}
              </button>
            )
          })}
        </nav>
      </div>
    </div>
  )
}
