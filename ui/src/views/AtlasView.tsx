// Brain Atlas: everything the app knows, as one rotatable 3D map (Rassam's "Lobe Atlas" reference, 2026-11-25).
// Six regions keep the reference's anatomy; what sits in each is Lemma's own (see src/lemma/atlas.py). Points
// are real files and entries, lines are real references between them. The picture is atlas/gl.ts; the names, the ring and the
// pointer live on a plain canvas above it. Drag rotates, scroll zooms, click pins a point, Esc lets go. The camera is not React
// state: a loop runs while something moves and stops when it has settled.
import { useEffect, useMemo, useRef, useState, type KeyboardEvent, type PointerEvent } from 'react'
import { api, useQuery, type Atlas, type AtlasKind, type AtlasNode } from '../api'
import { HOME, SLOT, layout, project, tract, type Cam } from '../atlas/layout'
import { REGIONS, picture, type RGB } from '../atlas/gl'
import { X } from 'lucide-react'
import { BotWait } from '../components/BotWait'
import { Collapse, Notice, PageBar, Stat } from '../components/ui'
import './atlas.css'

const KIND: Record<AtlasKind, string> = {
  note: 'Vault note', decision: 'Decision', bot: 'Bot', subagent: 'Subagent', workflow: 'Workflow', tool: 'Tool',
  strategy: 'Strategy YAML', dsl: 'DSL function', feed: 'News feed',
}
// a region is named by what it holds (the server's `sub`); its anatomy (`name`) is the quiet second word
const holds = (r: { sub: string }) => r.sub.replace(' · ', ' and ')
const HUB = 8 // links from which a point is named at rest
const STARS = 24 // how many of the busiest points get the cross glint of the reference
/** Dot radius in px at zoom 1: area grows with the number of links, capped so hubs never hide their neighbours. */
const dot = (links: number) => Math.min(8, 1.5 + 0.5 * Math.sqrt(links))

function useSize() {
  const ref = useRef<HTMLDivElement>(null)
  const [size, setSize] = useState({ w: 0, h: 0 })
  useEffect(() => {
    const el = ref.current
    if (!el) return
    const ro = new ResizeObserver(([e]) => setSize({ w: Math.round(e.contentRect.width), h: Math.round(e.contentRect.height) }))
    ro.observe(el)
    return () => ro.disconnect()
  }, [])
  return [ref, size.w, size.h] as const
}

const css8 = (c: RGB, a = 1) => `rgba(${c.map((v) => Math.round(v * 255)).join(',')},${a.toFixed(3)})`
const lift = (c: RGB, t: number) => c.map((v) => v + (1 - v) * t) as RGB
const short = (s: string) => (s.length > 34 ? s.slice(0, 33) + '…' : s)
const near0 = (a: number, b: number) => Math.abs(a - b) < 0.002
const BORN_S = 1.5
const TOP = 40 // the title strip lies over the top of the canvas

export default function AtlasView() {
  const q = useQuery('atlas', api.atlas, 60_000)
  // a failed refresh keeps the last map (and its camera, pin and filters); only a first load that fails shows the error
  const bar = <div className="page atlas-page"><PageBar title="Brain Atlas" /></div>
  if (q.error && !q.data) return <div className="atlas atlas-msg">{bar}<Notice title="The atlas could not be built" action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error.message}</Notice></div>
  if (!q.data) return <div className="atlas atlas-msg">{bar}<BotWait bot="lemma" move="plan" title="Mapping the notes, bots, tools and strategies">The first map after a restart can take a minute.</BotWait></div>
  return <AtlasMap a={q.data} />
}

function AtlasMap({ a }: { a: Atlas }) {
  const [wrap, w, h] = useSize()
  const canvas = useRef<HTMLCanvasElement>(null)
  const cam = useRef<Cam>({ ...HOME }), goal = useRef<Cam>({ ...HOME }), spin = useRef({ yaw: 0, pitch: 0, at: 0 })
  const back = useRef<HTMLDivElement>(null), legend = useRef<HTMLElement>(null), card = useRef<HTMLElement>(null)
  const [hidden, setHidden] = useState<Set<string>>(() => new Set())
  const [labels, setLabels] = useState(true)
  // hover and pin hold node ids, not positions in the list: the list is re-read every minute and can change order
  const [hoverId, setHoverId] = useState<string | null>(null)
  const [pinnedId, setPinnedId] = useState<string | null>(null)
  const drag = useRef<{ x: number; y: number; moved: number } | null>(null)
  const screen = useRef<{ i: number; x: number; y: number; r: number; d: number }[]>([])

  const index = useMemo(() => new Map(a.nodes.map((n, i) => [n.id, i])), [a])
  const hover = hoverId === null ? null : index.get(hoverId) ?? null
  const pinned = pinnedId === null ? null : index.get(pinnedId) ?? null
  const idOf = (i: number | null) => (i === null ? null : a.nodes[i].id)
  const pos = useMemo(() => layout(a), [a])
  const near = useMemo(() => {
    const n: number[][] = a.nodes.map(() => [])
    for (const [i, j] of a.edges) { n[i].push(j); n[j].push(i) }
    return n
  }, [a])
  const f = pinned ?? hover
  const focus = f !== null && !hidden.has(a.nodes[f].region) ? f : null // a point in a hidden region is not focused
  const focusSet = useMemo(() => (focus === null ? null : new Set([focus, ...near[focus]])), [focus, near])

  // what the loop reads: the newest props without restarting it
  const now = useRef({ a, pos, near, w, h, hidden, labels, focus, focusSet })
  now.current = { a, pos, near, w, h, hidden, labels, focus, focusSet }
  const wake = useRef(() => {})

  useEffect(() => {
    const cv = canvas.current!, g = cv.getContext('2d')!, still = matchMedia('(prefers-reduced-motion: reduce)')
    const css = getComputedStyle(cv), font = css.getPropertyValue('--font')
    const probe = document.createElement('canvas').getContext('2d', { willReadFrequently: true })!
    const tok = (name: string): RGB => { // painted and read back, so any way of writing a colour works
      probe.fillStyle = css.getPropertyValue(name).trim(); probe.fillRect(0, 0, 1, 1)
      const d = probe.getImageData(0, 0, 1, 1).data; return [d[0] / 255, d[1] / 255, d[2] / 255]
    }
    const ink = tok('--text-2'), bright = tok('--text-1'), chip = css.getPropertyValue('--bg').trim(), line = css.getPropertyValue('--line-strong').trim()
    const slots = [1, 2, 3, 4, 5, 6].map((n) => tok(`--atlas-${n}`)), ground = tok('--chrome'), warm = tok('--data')

    let art: ReturnType<typeof picture> = null, glass = document.createElement('canvas')
    let seen: Atlas | null = null, frame = 0, last = 0, born = still.matches ? 1 : 0
    let region: number[] = [], col: RGB[] = [], size: number[] = [], ownOf: string | null = null
    let lit = new Float32Array(0), order = new Uint16Array(0), P: [number, number, number, number][] = [], dim = 0, own = 0, wave = 2, ring = 0
    const vis = new Float32Array(REGIONS).fill(1), tags = new Map<string, number>(), wide = new Map<string, number>()

    const open = () => { // a fresh canvas each time, since one that has lost its graphics card cannot be used again
      glass.remove(); glass = document.createElement('canvas'); back.current!.append(glass)
      glass.addEventListener('webglcontextlost', (e) => { e.preventDefault(); if (glass === e.target) { open(); wake.current() } }, { once: true })
      try { art = picture(glass) } catch (e) { console.error('Atlas picture', e); art = null }
      seen = null
    }
    const load = () => { // the list is re-read every minute: new buffers, same camera
      const { a, pos } = now.current, at = new Map(a.regions.map((r, i) => [r.key, Math.min(i, REGIONS - 1)]))
      region = a.nodes.map((n) => at.get(n.region) ?? 0); size = a.nodes.map((n) => dot(n.links)); col = a.regions.map((r) => slots[(SLOT[r.key] ?? 1) - 1])
      lit = new Float32Array(a.nodes.length).fill(1); order = new Uint16Array(a.nodes.length); ownOf = null
      const star = [...a.nodes].map((n) => n.links).sort((x, y) => y - x)[STARS] ?? 0
      if (art && !seen) art.glass((k) => at.get(k) ?? 0)
      art?.inks(col, ground, warm)
      art?.graph({ pos, region, key: a.regions.map((r) => r.key), links: a.nodes.map((n) => n.links), size, star: a.nodes.map((n) => n.links > Math.max(star, HUB)), edges: a.edges as [number, number][] })
      seen = a
    }

    const draw = (stamp: number) => {
      frame = 0
      const { a, pos, near, w, h, hidden, labels, focus, focusSet } = now.current
      if (!w || !h) return
      if (seen !== a) load()
      const calm = still.matches, dt = Math.min(0.05, last ? (stamp - last) / 1000 : 0.016), c = cam.current, t = goal.current
      last = stamp
      let busy = false
      const ease = (from: number, to: number, tau: number) => { if (calm || near0(from, to)) return to; busy = true; return from + (to - from) * (1 - Math.exp(-dt / tau)) }

      if (!drag.current && (Math.abs(spin.current.yaw) > 0.02 || Math.abs(spin.current.pitch) > 0.02)) { // a thrown brain turns on and slows down
        t.yaw += spin.current.yaw * dt; t.pitch = Math.max(-1.3, Math.min(1.3, t.pitch + spin.current.pitch * dt))
        const slow = Math.exp(-dt / 0.22); spin.current.yaw *= slow; spin.current.pitch *= slow; busy = true
      }
      const hold = drag.current ? 0.001 : 0.075
      c.yaw = ease(c.yaw, t.yaw, hold); c.pitch = ease(c.pitch, t.pitch, hold); c.zoom = ease(c.zoom, t.zoom, 0.075)
      if (born < 1) { born = Math.min(1, born + dt / BORN_S); busy = true }

      const mine = focus === null ? null : a.nodes[focus].id
      if (mine !== null && mine !== ownOf) { art?.own(focus!, near[focus!]); ownOf = mine; wave = calm ? 2 : 0; own = 1; ring = calm ? 1 : 0 }
      own = ease(own, mine === null ? 0 : 1, 0.07); dim = ease(dim, mine === null ? 0 : 1, 0.09); ring = ease(ring, 1, 0.06)
      if (mine === null && own === 0) ownOf = null
      if (wave < 1.5) { wave += dt * 2.6; busy = true }
      a.regions.forEach((r, i) => { if (i < REGIONS) vis[i] = ease(vis[i], hidden.has(r.key) ? 0 : 1, 0.08) })
      for (let i = 0; i < lit.length; i++) lit[i] = ease(lit[i], focusSet && !focusSet.has(i) ? 0 : 1, 0.07)

      // centred in what the legend leaves free
      const left = w > 900 ? 264 : 0, S = Math.min((w - left) / 3.9, h / 3.2) * c.zoom, cx = left + (w - left) / 2, cy = h / 2 - 0.12 * S
      P = pos.map((p) => project(p, c, cx, cy, S))
      let count = 0
      for (let i = 0; i < P.length; i++) if (vis[region[i]] > 0.01) order[count++] = i
      order.subarray(0, count).sort((i, j) => P[i][2] - P[j][2])
      const scr: typeof screen.current = [], show = (i: number) => !hidden.has(a.nodes[i].region), radius = (i: number) => size[i] * P[i][3] * Math.sqrt(c.zoom)
      for (let n = 0; n < count; n++) { const i = order[n]; if (show(i)) scr.push({ i, x: P[i][0], y: P[i][1], r: radius(i), d: P[i][2] }) }
      screen.current = scr

      const dpr = Math.min(2, window.devicePixelRatio || 1), cw = Math.round(w * dpr), ch = Math.round(h * dpr)
      art?.draw({ w, h, dpr, cx, cy, S, yaw: c.yaw, pitch: c.pitch, zoom: c.zoom, vis, lit, order, count, dim, own, wave, born })
      if (cv.width !== cw || cv.height !== ch) { cv.width = cw; cv.height = ch } // resizing reallocates: only on a real change
      g.setTransform(dpr, 0, 0, dpr, 0, 0)
      g.clearRect(0, 0, w, h)
      if (!art) { // no graphics card to draw on: plain curves and dots, the same map
        const ends = (i: number, j: number, k: number) => { const [m, n] = tract(pos[i], pos[j], a.nodes[i].region, a.nodes[j].region, k % 97).map((p) => project(p, c, cx, cy, S)); g.moveTo(P[i][0], P[i][1]); g.bezierCurveTo(m[0], m[1], n[0], n[1], P[j][0], P[j][1]) }
        g.lineWidth = 0.6; g.strokeStyle = css8(ink, 0.1 - 0.06 * dim); g.beginPath()
        a.edges.forEach(([i, j], k) => { if (show(i) && show(j)) ends(i, j, k) }); g.stroke()
        if (focus !== null) { g.lineWidth = 1.1; g.strokeStyle = css8(col[region[focus]], 0.8); g.beginPath(); near[focus].forEach((j, k) => { if (show(j)) ends(focus, j, k) }); g.stroke() }
        for (const p of scr) { g.fillStyle = css8(col[region[p.i]], (0.5 + 0.5 * Math.max(0, Math.min(1, (p.d + 1.2) / 2.4))) * (0.2 + 0.8 * lit[p.i])); g.beginPath(); g.arc(p.x, p.y, p.r, 0, Math.PI * 2); g.fill() }
      }
      if (focus !== null) {
        g.strokeStyle = css8(bright, 0.95 * ring); g.lineWidth = 1.5
        g.beginPath(); g.arc(P[focus][0], P[focus][1], radius(focus) + 4 + 7 * (1 - ring), 0, Math.PI * 2); g.stroke()
      }

      // names, each on its own ground: the focused point and its links, then the regions, then each region's busiest points, more of
      // them as you come closer. One that would touch an earlier one, or the panels, is left out; coming and going it fades.
      const box = cv.getBoundingClientRect(), placed: number[][] = []
      for (const el of [legend.current, card.current]) if (el) { const b = el.getBoundingClientRect(); placed.push([b.left - box.left - 4, b.top - box.top - 4, b.right - box.left + 4, b.bottom - box.top + 4]) }
      placed.push([w - 250, TOP, w, TOP + 32]) // the hint
      const want = new Map<string, { x: number; y: number; wide: number; text: string; style: string; ink: string; tick?: string; leader?: number[]; full: number }>()
      const put = (key: string, text: string, spots: number[][], style: string, colour: string, full: number, tick?: string, leader?: number[]) => {
        if (want.has(key)) return
        let tw = wide.get(style + text)
        if (tw === undefined) { g.font = style; tw = Math.ceil(g.measureText(text).width); wide.set(style + text, tw) }
        const bw = tw + (tick ? 20 : 14)
        for (const [sx, sy, side] of spots) {
          const x = Math.round(sx - bw / 2 + side * (bw / 2)), y = Math.round(sy - 9)
          if (x < 4 || x + bw > w - 4 || y < TOP + 4 || y + 18 > h - 4 || placed.some((b) => x < b[2] + 3 && x + bw + 3 > b[0] && y < b[3] + 2 && y + 20 > b[1])) continue
          placed.push([x, y, x + bw, y + 18]); want.set(key, { x, y, wide: bw, text, style, ink: colour, tick, leader, full }); return
        }
      }
      const name = (i: number, colour: string, full = 1) => {
        const [x, y] = P[i], r = radius(i) + 7
        put(a.nodes[i].id, short(a.nodes[i].label), [[x + r, y, 1], [x - r, y, -1], [x, y - r - 9, 0], [x, y + r + 9, 0]], `500 12px ${font}`, colour, full, css8(col[region[i]]))
      }
      if (focus !== null) name(focus, css8(bright))
      if (labels) for (const [k, r] of a.regions.entries()) { // outside the brain, on a line to its lobe, as on an anatomical plate
        const own = hidden.has(r.key) ? [] : scr.filter((p) => region[p.i] === k && p.x > 0 && p.x < w && p.y > TOP && p.y < h)
        if (!own.length) continue
        const mx = own.reduce((s, p) => s + p.x, 0) / own.length, my = own.reduce((s, p) => s + p.y, 0) / own.length
        let dx = mx - cx, dy = my - (cy + 0.12 * S) - 0.05 * S
        const len = Math.hypot(dx, dy) || 1; dx /= len; dy /= len
        let far = 0, edge = 0
        for (const p of scr) { const ux = p.x - mx, uy = p.y - my, along = ux * dx + uy * dy; if (Math.abs(ux * dy - uy * dx) < 46) { far = Math.max(far, along); if (region[p.i] === k) edge = Math.max(edge, along) } }
        const text = holds(r), c = css8(lift(col[k], 0.25)), half = text.length * 3.7 + 8
        const spots = [30, 44, 60, 80, 14].map((gap) => [Math.max(half + 6, Math.min(w - half - 6, mx + dx * (far + gap + half * Math.abs(dx)))), Math.max(TOP + 15, Math.min(h - 15, my + dy * (far + gap) + dy * 6)), 0])
        put(`region:${r.key}`, text, spots, `600 13px ${font}`, c, 1, undefined, [mx + dx * edge * 0.8, my + dy * edge * 0.8])
      }
      if (focus !== null) near[focus].filter(show).sort((i, j) => a.nodes[j].links - a.nodes[i].links).slice(0, 10).forEach((j) => name(j, css8(ink)))
      if (labels) for (const r of a.regions) {
        if (hidden.has(r.key)) continue
        a.nodes.map((n, i) => [n, i] as const).filter(([n, i]) => n.region === r.key && n.links >= HUB && P[i][0] > 0 && P[i][0] < w && P[i][1] > TOP && P[i][1] < h)
          .sort((x, y) => y[0].links - x[0].links).slice(0, Math.round(3 * c.zoom ** 1.4)).forEach(([, i]) => { if (focus === null) name(i, css8(ink)) })
      }
      for (const key of tags.keys()) if (!want.has(key)) tags.delete(key)
      g.textAlign = 'left'; g.textBaseline = 'middle'; g.lineWidth = 1
      for (const [key, l] of want) {
        const alpha = ease(tags.get(key) ?? (calm ? 1 : 0), l.full, 0.06); tags.set(key, alpha)
        g.globalAlpha = alpha * Math.min(1, Math.max(0, born * 4 - 3))
        if (l.leader) { // drawn before the ground, so the line ends at the name's edge
          g.strokeStyle = l.ink; g.fillStyle = l.ink; g.beginPath(); g.moveTo(l.x + l.wide / 2, l.y + 9); g.lineTo(l.leader[0], l.leader[1]); g.stroke()
          g.beginPath(); g.arc(l.leader[0], l.leader[1], 2, 0, Math.PI * 2); g.fill()
        }
        g.fillStyle = chip; g.fillRect(l.x, l.y, l.wide, 18); g.strokeStyle = line; g.strokeRect(l.x + 0.5, l.y + 0.5, l.wide - 1, 17)
        if (l.tick) { g.fillStyle = l.tick; g.fillRect(l.x + 5, l.y + 6, 3, 6) }
        g.font = l.style; g.fillStyle = l.ink; g.fillText(l.text, l.x + (l.tick ? 13 : 7), l.y + 9.5)
      }
      g.globalAlpha = 1
      if (busy) wake.current(); else last = 0
    }
    wake.current = () => { if (!frame) frame = requestAnimationFrame(draw) }
    open(); wake.current()
    return () => { cancelAnimationFrame(frame); wake.current = () => {}; const gone = art; art = null; const old = glass; glass = document.createElement('canvas'); old.remove(); gone?.end() }
  }, [])
  useEffect(() => wake.current())

  useEffect(() => { // the atlas fills the screen and never scrolls, so a plain wheel zooms
    const cv = canvas.current
    if (!cv) return
    const wheel = (e: WheelEvent) => {
      e.preventDefault()
      goal.current.zoom = Math.max(0.5, Math.min(4, goal.current.zoom * Math.exp(-e.deltaY * 0.0015))); wake.current()
    }
    cv.addEventListener('wheel', wheel, { passive: false })
    return () => cv.removeEventListener('wheel', wheel)
  }, [])
  const home = () => { // the shorter way round
    const turn = Math.PI * 2, c = cam.current
    c.yaw = HOME.yaw + ((((c.yaw - HOME.yaw + Math.PI) % turn) + turn) % turn) - Math.PI
    spin.current = { yaw: 0, pitch: 0, at: 0 }; goal.current = { ...HOME }; wake.current()
  }

  const pick = (mx: number, my: number) => {
    let best: number | null = null, bd = Infinity
    for (const p of screen.current) {
      const reach = Math.max(9, p.r + 5), d = (p.x - mx) ** 2 + (p.y - my) ** 2
      if (d <= reach * reach && d <= bd) { bd = d; best = p.i } // drawn far to near, so a tie goes to the nearer point
    }
    return best
  }
  const move = (e: PointerEvent<HTMLCanvasElement>) => {
    if (drag.current) {
      const dx = e.clientX - drag.current.x, dy = e.clientY - drag.current.y
      drag.current = { x: e.clientX, y: e.clientY, moved: drag.current.moved + Math.abs(dx) + Math.abs(dy) }
      // the near side follows the pointer: drag left and it turns left, drag up and it tips up
      const t = goal.current, dt = Math.max(0.004, (e.timeStamp - spin.current.at) / 1000)
      t.yaw += dx * 0.008; t.pitch = Math.max(-1.3, Math.min(1.3, t.pitch - dy * 0.006))
      spin.current = { yaw: dx * 0.008 / dt, pitch: -dy * 0.006 / dt, at: e.timeStamp }; wake.current()
      return
    }
    const b = e.currentTarget.getBoundingClientRect(), i = pick(e.clientX - b.left, e.clientY - b.top)
    e.currentTarget.style.cursor = i === null ? '' : 'pointer'
    setHoverId(idOf(i))
  }
  const up = (e: PointerEvent<HTMLCanvasElement>) => {
    const d = drag.current
    drag.current = null
    // held still before letting go, or only a click: it stays where it is
    if (e.timeStamp - spin.current.at > 60 || !d || d.moved <= 4) spin.current = { yaw: 0, pitch: 0, at: 0 }
    const v = spin.current; v.yaw = Math.max(-4, Math.min(4, v.yaw)); v.pitch = Math.max(-3, Math.min(3, v.pitch))
    wake.current()
    if (!d || d.moved > 4) return
    const b = e.currentTarget.getBoundingClientRect()
    setPinnedId(idOf(pick(e.clientX - b.left, e.clientY - b.top)))
  }
  const key = (e: KeyboardEvent) => {
    const k = e.key, cam = goal.current
    const next: Partial<Cam> | null = k === 'ArrowLeft' ? { yaw: cam.yaw - 0.12 } : k === 'ArrowRight' ? { yaw: cam.yaw + 0.12 }
      : k === 'ArrowUp' ? { pitch: Math.min(1.3, cam.pitch + 0.08) } : k === 'ArrowDown' ? { pitch: Math.max(-1.3, cam.pitch - 0.08) }
      : k === '+' || k === '=' ? { zoom: Math.min(4, cam.zoom * 1.15) } : k === '-' ? { zoom: Math.max(0.5, cam.zoom / 1.15) }
      : null
    if (k === 'Escape') { setPinnedId(null); return }
    if (k === '0' || k === 'Home') { e.preventDefault(); home(); return }
    if (!next) return
    e.preventDefault(); Object.assign(cam, next); wake.current()
  }
  const toggle = (r: string) => setHidden((s) => { const n = new Set(s); if (n.has(r)) n.delete(r); else n.add(r); return n })

  const shown = focus === null ? null : a.nodes[focus]
  const region = (key: string) => a.regions.find((r) => r.key === key)
  return (
    <div className="atlas">
      <div ref={wrap} className="atlas-stage">
        <div ref={back} className="atlas-art" aria-hidden="true" />
        <canvas ref={canvas} style={{ width: w, height: h }} tabIndex={0} role="img" onKeyDown={key}
          aria-label={`Brain Atlas: ${a.nodes.length} items of the app's knowledge and ${a.edges.length} links between them, in six regions: ${a.regions.map((r) => `${holds(r)} ${r.count}`).join(', ')}.`}
          onPointerDown={(e) => { e.currentTarget.setPointerCapture(e.pointerId); drag.current = { x: e.clientX, y: e.clientY, moved: 0 }; goal.current = { ...cam.current, zoom: goal.current.zoom }; spin.current = { yaw: 0, pitch: 0, at: e.timeStamp } }}
          onPointerMove={move} onPointerUp={up} onPointerCancel={() => { drag.current = null }}
          onPointerLeave={() => { if (!drag.current) setHoverId(null) }} onDoubleClick={home} />
      </div>

      <div className="page atlas-page">
        <PageBar title="Brain Atlas" stats={<>
          <Stat label="Items">{a.nodes.length}</Stat>
          <Stat label="Links">{a.edges.length}</Stat>
          <Stat label="Groups">{a.regions.length}</Stat>
        </>}>
          <div className="atlas-row">
            <button type="button" aria-pressed={labels} onClick={() => setLabels((v) => !v)}>Labels</button>
            <button type="button" onClick={() => setHidden(new Set())}>All</button>
            <button type="button" onClick={() => setHidden(new Set(a.regions.map((r) => r.key)))}>None</button>
          </div>
        </PageBar>
        <div className="atlas-body">
          <section ref={legend} className="atlas-legend" aria-label="Groups">
            <p className="atlas-lead">A map of what Lemma knows. Each dot is one note, bot, tool or strategy, and lines join those that refer to each other.</p>
            <h2>What each colour holds</h2>
            {a.regions.map((r) => (
              <button key={r.key} type="button" aria-pressed={!hidden.has(r.key)} onClick={() => toggle(r.key)}
                title={hidden.has(r.key) ? `Show ${holds(r)}` : `Hide ${holds(r)}`}>
                <i style={{ background: `var(--atlas-${SLOT[r.key] ?? 1})` }} aria-hidden="true" />
                <b>{holds(r)}</b><span>{r.name}</span><em className="num">{r.count}</em>
              </button>
            ))}
          </section>

          <p className="atlas-hint">Drag to rotate · Scroll to zoom · Click to pin</p>

        {/* read out only what is pinned: announcing every hover would talk over the screen reader */}
        <aside ref={card} className="atlas-card" data-pinned={(pinned !== null && focus === pinned) || undefined} aria-live={pinned !== null && focus === pinned ? 'polite' : 'off'}>
          {shown ? <Card n={shown} region={region(shown.region)} pinned={pinned !== null && focus === pinned} links={near[focus!].map((j) => a.nodes[j])}
            onPick={(id) => { // a link into a hidden region shows that region again, so the pin is visible
              const i = index.get(id)
              if (i !== undefined && hidden.has(a.nodes[i].region)) toggle(a.nodes[i].region)
              setPinnedId(id)
              canvas.current?.focus() // the pressed link goes with its card, and Esc is heard on the map
            }} onClose={() => setPinnedId(null)} />
            : <p className="mute">Point at a dot to read it; click to pin it and list its links.</p>}
        </aside>
        </div>
      </div>
    </div>
  )
}

function Card({ n, region, pinned, links, onPick, onClose }: {
  n: AtlasNode; region?: Atlas['regions'][number]; pinned: boolean; links: AtlasNode[]
  onPick: (id: string) => void; onClose: () => void
}) {
  const top = [...links].sort((x, y) => y.links - x.links)
  return (
    <>
      <p className="atlas-kind">
        <i style={{ background: `var(--atlas-${SLOT[n.region] ?? 1})` }} aria-hidden="true" />
        {KIND[n.kind] ?? n.kind} · {region ? holds(region) : n.region}
        {pinned && <button type="button" className="atlas-x" onClick={onClose} aria-label="Unpin"><X size={14} strokeWidth={1.6} aria-hidden="true" /></button>}
      </p>
      <h3>{n.label}</h3>
      {n.sub && <p className="atlas-sub">{n.sub}</p>}
      {n.path && <p className="atlas-path">{n.path}</p>}
      <p className="atlas-sub num">{n.links} {n.links === 1 ? 'link' : 'links'}</p>
      <Collapse open={pinned && top.length > 0}>
        <ul className="atlas-links">
          {top.slice(0, 12).map((m) => (
            <li key={m.id}><button type="button" onClick={() => onPick(m.id)}>
              <i style={{ background: `var(--atlas-${SLOT[m.region] ?? 1})` }} aria-hidden="true" />{m.label}
            </button></li>
          ))}
          {top.length > 12 && <li className="mute">+{top.length - 12} more</li>}
        </ul>
      </Collapse>
    </>
  )
}
