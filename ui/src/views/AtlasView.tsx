// Brain Atlas: everything the app knows, as one rotatable 3D map (Rassam's "Lobe Atlas" reference, 2026-11-25).
// Six regions keep the reference's anatomy; what sits in each is Edgewise's own (see src/edgewise/atlas.py). Points
// are real files and entries, lines are real references between them. Drawn on a 2D canvas back to front, like the
// Quant surfaces, so no 3D library. Drag rotates, scroll zooms, click pins a point, Esc lets go.
import { useEffect, useMemo, useRef, useState, type KeyboardEvent, type PointerEvent } from 'react'
import { api, useQuery, type Atlas, type AtlasKind, type AtlasNode } from '../api'
import { HOME, SLOT, dust, layout, project, type Cam } from '../atlas/layout'
import { X } from 'lucide-react'
import { Collapse, Notice, PageBar, Stat } from '../components/ui'
import './atlas.css'

const KIND: Record<AtlasKind, string> = {
  note: 'Vault note', decision: 'Decision', bot: 'Bot', subagent: 'Subagent', workflow: 'Workflow', tool: 'Tool',
  strategy: 'Strategy YAML', dsl: 'DSL function', feed: 'News feed',
}
const SHORT: Record<string, string> = { frontal: 'FRO', parietal: 'PAR', temporal: 'TEM', occipital: 'OCC', cerebellum: 'CER', stem: 'STM' }
const HUB = 8 // links from which a point gets a halo
const GLINT = 15 // links from which it also gets the cross glint of the reference
const DUST = 520
/** Dot radius in px at zoom 1: area grows with the number of links, capped so hubs never hide their neighbours. */
const dot = (links: number) => Math.min(7.5, 1.7 + 0.55 * Math.sqrt(links))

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

const rgb = (s: string): [number, number, number] => {
  const h = s.trim().replace('#', '')
  return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16)) as [number, number, number]
}
const rgba = (c: [number, number, number], a: number) => `rgba(${c[0]},${c[1]},${c[2]},${a.toFixed(3)})`
const lift = (c: [number, number, number], t: number) => c.map((v) => Math.round(v + (255 - v) * t)) as [number, number, number]

export default function AtlasView() {
  const q = useQuery('atlas', api.atlas, 60_000)
  // a failed refresh keeps the last map (and its camera, pin and filters); only a first load that fails shows the error
  const bar = <div className="page atlas-page"><PageBar title="Brain Atlas" /></div>
  if (q.error && !q.data) return <div className="atlas atlas-msg">{bar}<Notice title="The atlas could not be built">{q.error.message}</Notice></div>
  if (!q.data) return <div className="atlas atlas-msg">{bar}<p className="mute arrive-fade">Mapping the vault, bots, tools and strategies…</p></div>
  return <AtlasMap a={q.data} />
}

function AtlasMap({ a }: { a: Atlas }) {
  const [wrap, w, h] = useSize()
  const canvas = useRef<HTMLCanvasElement>(null)
  const [cam, setCam] = useState<Cam>(HOME)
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
  const motes = useMemo(() => dust(DUST), [])
  const near = useMemo(() => {
    const n: number[][] = a.nodes.map(() => [])
    for (const [i, j] of a.edges) { n[i].push(j); n[j].push(i) }
    return n
  }, [a])
  const f = pinned ?? hover
  const focus = f !== null && !hidden.has(a.nodes[f].region) ? f : null // a point in a hidden region is not focused
  const focusSet = useMemo(() => (focus === null ? null : new Set([focus, ...near[focus]])), [focus, near])

  useEffect(() => {
    const cv = canvas.current
    if (!cv || !w || !h) return
    const dpr = window.devicePixelRatio || 1
    const cw = Math.round(w * dpr), ch = Math.round(h * dpr)
    if (cv.width !== cw || cv.height !== ch) { cv.width = cw; cv.height = ch } // resizing reallocates: only on a real change
    const g = cv.getContext('2d')!
    g.setTransform(dpr, 0, 0, dpr, 0, 0)
    g.clearRect(0, 0, w, h)
    const css = getComputedStyle(cv)
    const tok = (name: string) => { g.fillStyle = css.getPropertyValue(name).trim(); return rgb(g.fillStyle as string) }
    const col: Record<string, [number, number, number]> = {}
    for (const r of a.regions) col[r.key] = tok(`--atlas-${SLOT[r.key] ?? 1}`)
    const ink = tok('--text-2'), bright = tok('--text-1'), faint = tok('--faint')
    const font = css.getPropertyValue('--font-mono')
    // centred a little right of the middle: the legend and the card take the left edge
    const S = Math.min(w, h * 1.25) * 0.27 * cam.zoom, cx = w / 2 + Math.min(110, w * 0.06), cy = h / 2 + 10
    const P = pos.map((p) => project(p, cam, cx, cy, S))
    const show = (i: number) => !hidden.has(a.nodes[i].region)

    // dust: the faint outline of the brain, nearer motes a little brighter
    for (const m of motes) {
      const [x, y, d, k] = project(m, cam, cx, cy, S)
      g.fillStyle = rgba(faint, 0.07 + 0.09 * Math.max(0, Math.min(1, (d + 1.5) / 3)))
      g.fillRect(x, y, 1.1 * k, 1.1 * k)
    }

    // links, behind the points: all of them faint, the focused point's in its region's colour
    g.lineWidth = 0.6
    g.strokeStyle = rgba(ink, focus === null ? 0.075 : 0.03)
    g.beginPath()
    for (const [i, j] of a.edges) {
      if (!show(i) || !show(j)) continue
      g.moveTo(P[i][0], P[i][1]); g.lineTo(P[j][0], P[j][1])
    }
    g.stroke()
    if (focus !== null && show(focus)) {
      g.lineWidth = 1.1
      g.strokeStyle = rgba(lift(col[a.nodes[focus].region] ?? ink, 0.25), 0.7)
      g.beginPath()
      for (const j of near[focus]) if (show(j)) { g.moveTo(P[focus][0], P[focus][1]); g.lineTo(P[j][0], P[j][1]) }
      g.stroke()
    }

    // points, far to near
    const order = a.nodes.map((_, i) => i).filter(show).sort((i, j) => P[i][2] - P[j][2])
    const scr: typeof screen.current = []
    for (const i of order) {
      const n = a.nodes[i], [x, y, d, k] = P[i], c = col[n.region] ?? ink
      const depth = Math.max(0, Math.min(1, (d + 1.6) / 3.2))
      let alpha = 0.45 + 0.55 * depth
      if (focusSet && !focusSet.has(i)) alpha *= 0.2
      const r = dot(n.links) * k * Math.sqrt(cam.zoom)
      if (n.links >= HUB) {
        const halo = g.createRadialGradient(x, y, 0, x, y, r * 3.4)
        halo.addColorStop(0, rgba(c, 0.32 * alpha)); halo.addColorStop(1, rgba(c, 0))
        g.fillStyle = halo; g.beginPath(); g.arc(x, y, r * 3.4, 0, Math.PI * 2); g.fill()
      }
      if (n.links >= GLINT) {
        g.strokeStyle = rgba(bright, 0.22 * alpha); g.lineWidth = 0.7
        g.beginPath(); g.moveTo(x - r * 3, y); g.lineTo(x + r * 3, y); g.moveTo(x, y - r * 3); g.lineTo(x, y + r * 3); g.stroke()
      }
      g.fillStyle = rgba(c, alpha); g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill()
      g.fillStyle = rgba(lift(c, 0.55), alpha); g.beginPath(); g.arc(x, y, r * 0.45, 0, Math.PI * 2); g.fill()
      scr.push({ i, x, y, r, d })
    }
    screen.current = scr
    if (focus !== null && show(focus)) {
      const [x, y, , k] = P[focus], r = dot(a.nodes[focus].links) * k * Math.sqrt(cam.zoom)
      g.strokeStyle = rgba(bright, 0.9); g.lineWidth = 1.5
      g.beginPath(); g.arc(x, y, r + 3.5, 0, Math.PI * 2); g.stroke()
    }

    // labels: the focused point and its links first, then region names, then each region's three busiest points;
    // a label that would touch one already placed is skipped, so nothing overlaps
    const placed: number[][] = []
    const put = (text: string, x: number, y: number, style: string, colour: string) => {
      g.font = style
      const tw = g.measureText(text).width, box = [x - tw / 2 - 3, y - 7, x + tw / 2 + 3, y + 7]
      if (box[0] < 4 || box[2] > w - 4 || box[1] < 4 || box[3] > h - 4) return
      if (placed.some((b) => box[0] < b[2] && box[2] > b[0] && box[1] < b[3] && box[3] > b[1])) return
      placed.push(box); g.fillStyle = colour; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, x, y)
    }
    const short = (s: string) => (s.length > 34 ? s.slice(0, 33) + '…' : s)
    const nodeLabel = (i: number, colour: string) => { const [x, y, , k] = P[i]; put(short(a.nodes[i].label), x, y - 9 - 3 * k, `500 11px ${font}`, colour) }
    if (focus !== null && show(focus)) {
      nodeLabel(focus, rgba(bright, 1))
      near[focus].filter(show).sort((i, j) => a.nodes[j].links - a.nodes[i].links).slice(0, 10).forEach((j) => nodeLabel(j, rgba(ink, 0.95)))
    }
    if (labels) {
      for (const r of a.regions) { // the name sits just above the cluster's highest point on screen, centred on it
        if (hidden.has(r.key)) continue
        const own = scr.filter((p) => a.nodes[p.i].region === r.key)
        if (!own.length) continue
        const x = own.reduce((s, p) => s + p.x, 0) / own.length, y = Math.min(...own.map((p) => p.y - p.r))
        put(r.name.toUpperCase(), x, y - 12, `600 10.5px ${font}`, rgba(lift(col[r.key] ?? ink, 0.35), 0.95))
      }
      for (const r of a.regions) {
        if (hidden.has(r.key)) continue
        a.nodes.map((n, i) => [n, i] as const).filter(([n]) => n.region === r.key && n.links >= HUB)
          .sort((x, y) => y[0].links - x[0].links).slice(0, 3).forEach(([, i]) => nodeLabel(i, rgba(ink, focus === null ? 0.85 : 0.35)))
      }
    }

    // compass, bottom right: anterior, left and superior as the model turns
    const ox = w - 58, oy = h - 58
    g.strokeStyle = rgba(faint, 0.6); g.lineWidth = 1
    g.beginPath(); g.arc(ox, oy, 15, 0, Math.PI * 2); g.stroke()
    g.font = `500 10px ${font}`; g.fillStyle = rgba(faint, 0.95); g.textAlign = 'center'; g.textBaseline = 'middle'
    for (const [axis, label] of [[[1, 0, 0], 'A'], [[0, 1, 0], 'L'], [[0, 0, 1], 'S']] as const) {
      const [x, y] = project(axis as unknown as [number, number, number], { ...cam, zoom: 1 }, ox, oy, 34)
      g.beginPath(); g.moveTo(ox, oy); g.lineTo(x, y); g.stroke()
      g.fillText(label, ox + (x - ox) * 1.28, oy + (y - oy) * 1.28)
    }
  }, [a, pos, motes, near, w, h, cam, hidden, labels, focus, focusSet])

  useEffect(() => { // the atlas fills the screen and never scrolls, so a plain wheel zooms
    const cv = canvas.current
    if (!cv) return
    const wheel = (e: WheelEvent) => {
      e.preventDefault()
      setCam((c) => ({ ...c, zoom: Math.max(0.5, Math.min(4, c.zoom * Math.exp(-e.deltaY * 0.0015))) }))
    }
    cv.addEventListener('wheel', wheel, { passive: false })
    return () => cv.removeEventListener('wheel', wheel)
  }, [])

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
      setCam((c) => ({ ...c, yaw: c.yaw + dx * 0.008, pitch: Math.max(-1.3, Math.min(1.3, c.pitch - dy * 0.006)) }))
      return
    }
    const b = e.currentTarget.getBoundingClientRect(), i = pick(e.clientX - b.left, e.clientY - b.top)
    setHoverId(idOf(i))
  }
  const up = (e: PointerEvent<HTMLCanvasElement>) => {
    const d = drag.current
    drag.current = null
    if (!d || d.moved > 4) return
    const b = e.currentTarget.getBoundingClientRect()
    setPinnedId(idOf(pick(e.clientX - b.left, e.clientY - b.top)))
  }
  const key = (e: KeyboardEvent) => {
    const k = e.key
    const next: Partial<Cam> | null = k === 'ArrowLeft' ? { yaw: cam.yaw - 0.12 } : k === 'ArrowRight' ? { yaw: cam.yaw + 0.12 }
      : k === 'ArrowUp' ? { pitch: Math.min(1.3, cam.pitch + 0.08) } : k === 'ArrowDown' ? { pitch: Math.max(-1.3, cam.pitch - 0.08) }
      : k === '+' || k === '=' ? { zoom: Math.min(4, cam.zoom * 1.15) } : k === '-' ? { zoom: Math.max(0.5, cam.zoom / 1.15) }
      : k === '0' || k === 'Home' ? HOME : null
    if (k === 'Escape') { setPinnedId(null); return }
    if (!next) return
    e.preventDefault(); setCam({ ...cam, ...next })
  }
  const toggle = (r: string) => setHidden((s) => { const n = new Set(s); if (n.has(r)) n.delete(r); else n.add(r); return n })

  const shown = focus === null ? null : a.nodes[focus]
  const region = (key: string) => a.regions.find((r) => r.key === key)
  return (
    <div className="atlas">
      <div ref={wrap} className="atlas-stage">
        <canvas ref={canvas} style={{ width: w, height: h }} tabIndex={0} role="img" onKeyDown={key}
          aria-label={`Brain Atlas: ${a.nodes.length} items of the app's knowledge and ${a.edges.length} links between them, in six regions: ${a.regions.map((r) => `${r.name} (${r.sub}) ${r.count}`).join(', ')}.`}
          onPointerDown={(e) => { e.currentTarget.setPointerCapture(e.pointerId); drag.current = { x: e.clientX, y: e.clientY, moved: 0 } }}
          onPointerMove={move} onPointerUp={up} onPointerCancel={() => { drag.current = null }}
          onPointerLeave={() => { if (!drag.current) setHoverId(null) }} onDoubleClick={() => setCam(HOME)} />
      </div>

      <div className="page atlas-page">
        <PageBar title="Brain Atlas" stats={<>
          <Stat label="Items">{a.nodes.length}</Stat>
          <Stat label="Links">{a.edges.length}</Stat>
          <Stat label="Regions">{a.regions.length}</Stat>
        </>}>
          <div className="atlas-row">
            <button type="button" aria-pressed={labels} onClick={() => setLabels((v) => !v)}>Labels</button>
            <button type="button" onClick={() => setHidden(new Set())}>All</button>
            <button type="button" onClick={() => setHidden(new Set(a.regions.map((r) => r.key)))}>None</button>
          </div>
          <div className="atlas-row">
            {a.regions.map((r) => (
              <button key={r.key} type="button" aria-pressed={!hidden.has(r.key)} onClick={() => toggle(r.key)} title={`${r.name}: ${r.sub}`}>
                {SHORT[r.key] ?? r.key.slice(0, 3).toUpperCase()}
              </button>
            ))}
          </div>
        </PageBar>
        <div className="atlas-body">
          <section className="atlas-legend" aria-label="Regions">
            <h2>Anatomical regions</h2>
            {a.regions.map((r) => (
              <button key={r.key} type="button" aria-pressed={!hidden.has(r.key)} onClick={() => toggle(r.key)}
                title={hidden.has(r.key) ? `Show ${r.name}` : `Hide ${r.name}`}>
                <i style={{ background: `var(--atlas-${SLOT[r.key] ?? 1})` }} aria-hidden="true" />
                <b>{r.name}</b><span>{r.sub}</span><em className="num">{String(r.count).padStart(2, '0')}</em>
              </button>
            ))}
          </section>

          <p className="atlas-hint">Drag to rotate · Scroll to zoom · Click to pin</p>

        {/* read out only what is pinned: announcing every hover would talk over the screen reader */}
        <aside className="atlas-card" data-pinned={(pinned !== null && focus === pinned) || undefined} aria-live={pinned !== null && focus === pinned ? 'polite' : 'off'}>
          {shown ? <Card n={shown} region={region(shown.region)} pinned={pinned !== null && focus === pinned} links={near[focus!].map((j) => a.nodes[j])}
            onPick={(id) => { // a link into a hidden region shows that region again, so the pin is visible
              const i = index.get(id)
              if (i !== undefined && hidden.has(a.nodes[i].region)) toggle(a.nodes[i].region)
              setPinnedId(id)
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
        {KIND[n.kind] ?? n.kind} · {region?.name ?? n.region}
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
