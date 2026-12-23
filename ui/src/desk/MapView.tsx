// The Workflow map: every canvas the API returns (overview, bots, workflows) on a pannable, zoomable dotted grid.
import { Maximize, Minus, Pencil, Plus, X } from 'lucide-react'
import { useCallback, useEffect, useId, useLayoutEffect, useMemo, useRef, useState, type ReactNode } from 'react'
import type { AgentMap, MapCanvas, MapNode, Query } from '../api'
import { BotWait } from '../components/BotWait'
import { Notice, usePresence } from '../components/ui'
import { editable, FileEditor } from './FileEditor'
import { bounds, BOX, edgePath, layerKey, MARGIN, outPort, twoColumns } from './mapGeometry'
import { NodeView, wiringOf } from './MapNode'
import { rank } from './Team'

const MIN_K = 0.15
const MAX_K = 3
const READ_K = 0.85 // below this the names in the boxes are too small to read
const clampK = (k: number) => Math.min(MAX_K, Math.max(MIN_K, k))
const LAYERS: { key: string; label: string }[] = [{ key: 'model', label: 'Models' }, { key: 'tool', label: 'Tools' }, { key: 'memory', label: 'Memory' }]

/** What each kind of map shows, for someone seeing it for the first time (Explain mode). The id before the colon is the kind. */
const SAYS: Record<string, string> = {
  overview: 'Every bot in the app. Your question goes to one of them, or to a workflow that uses several.',
  knowledge: 'Which notes each bot reads before it answers, so you can see where its opinions come from.',
  bot: 'The path one question takes inside this bot, from left to right: its steps, the helpers it asks and the checks it must pass.',
  workflow: "A chain of bots, from left to right: each box works on what the one before it found, and a red dashed line is where it goes when a check fails.",
}
/** The API names these two maps for the people who built them. */
const titleOf = (c: MapCanvas) => c.id === 'overview' ? 'Every bot' : c.id === 'knowledge' ? 'What each bot reads' : c.title

// ── the pannable surface ─────────────────────────────────────────────────────

function Stage({ canvas, hidden, sel, onSel, avatars }: {
  canvas: MapCanvas
  hidden: ReadonlySet<string>
  sel: string | null
  onSel: (id: string | null) => void
  avatars: Record<string, string>
}) {
  const svgRef = useRef<SVGSVGElement>(null)
  const gRef = useRef<SVGGElement>(null)
  const patRef = useRef<SVGPatternElement>(null)
  const view = useRef({ x: 0, y: 0, k: 1 })
  const touched = useRef(false) // once the user pans or zooms, a resize no longer re-fits
  const moved = useRef(false) // a drag must not count as a click on a node
  const [zoom, setZoom] = useState(1)
  const uid = useId().replace(/:/g, '')

  const nodes = useMemo(() => canvas.nodes.filter((n) => !hidden.has(layerKey(n.layer) ?? '')), [canvas, hidden])
  const byId = useMemo(() => new Map(canvas.nodes.map((n) => [n.id, n])), [canvas])
  const edges = useMemo(() => {
    const shown = new Set(nodes.map((n) => n.id))
    return canvas.edges.filter((e) => shown.has(e.from) && shown.has(e.to))
  }, [canvas, nodes])
  const wiring = useMemo(() => new Map(nodes.map((n) => [n.id, wiringOf(n, edges)])), [nodes, edges])
  const linked = useMemo(() => {
    if (!sel) return null
    const s = new Set([sel])
    for (const e of edges) if (e.from === sel || e.to === sel) { s.add(e.from); s.add(e.to) }
    return s
  }, [sel, edges])

  const apply = useCallback(() => {
    const { x, y, k } = view.current
    const t = `translate(${x},${y}) scale(${k})`
    gRef.current?.setAttribute('transform', t)
    patRef.current?.setAttribute('patternTransform', t)
    setZoom(k)
  }, [])

  const zoomAt = useCallback((cx: number, cy: number, factor: number) => {
    const v = view.current
    const k = clampK(v.k * factor)
    const s = k / v.k
    v.x = cx - (cx - v.x) * s
    v.y = cy - (cy - v.y) * s
    v.k = k
    touched.current = true
    apply()
  }, [apply])

  const zoomBy = (factor: number) => {
    const r = svgRef.current?.getBoundingClientRect()
    if (r) zoomAt(r.width / 2, r.height / 2, factor)
  }

  /** Opens at a size you can read, starting where the work starts; the Fit button shows the whole map however small that is. */
  const whole = useRef(false)
  const fit = useCallback(() => {
    const r = svgRef.current?.getBoundingClientRect()
    if (!r || !r.width || !nodes.length) return
    const b = bounds(nodes)
    const w = b.maxX - b.minX, h = b.maxY - b.minY
    const room = r.height - 56 // the zoom bar sits over the bottom of the canvas
    const all = clampK(Math.min(1.25, r.width / w, room / h))
    const k = whole.current ? all : Math.max(READ_K, all)
    const first = nodes.find((n) => n.kind === 'trigger') ?? nodes.reduce((a, n) => (n.x < a.x ? n : a))
    // only boxes and the start, so nothing is written under the lowest ones: they may use the whole height
    const boxes = nodes.every((n) => BOX.has(n.kind) || n === first) ? (h - MARGIN.top - MARGIN.low) * k : Infinity
    view.current = {
      k,
      x: w * k <= r.width ? (r.width - w * k) / 2 - b.minX * k : -b.minX * k,
      y: h * k <= room ? (room - h * k) / 2 - b.minY * k : boxes <= r.height ? (r.height - boxes) / 2 - (b.minY + MARGIN.top) * k : room / 2 - (first.y + first.h / 2) * k,
    }
    apply()
  }, [nodes, apply])

  const refit = () => { touched.current = false; whole.current = true; fit() }
  useLayoutEffect(() => { touched.current = false; fit() }, [fit])

  useEffect(() => {
    const svg = svgRef.current
    if (!svg) return
    const ro = new ResizeObserver(() => { if (!touched.current) fit() })
    ro.observe(svg)
    return () => ro.disconnect()
  }, [fit])

  // drag to pan, two fingers to pinch, wheel to zoom
  useEffect(() => {
    const svg = svgRef.current
    if (!svg) return
    const pts = new Map<number, { x: number; y: number }>()
    let travel = 0
    const mid = () => {
      const [a, b] = [...pts.values()]
      return { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, d: Math.hypot(a.x - b.x, a.y - b.y) || 1 }
    }
    const down = (e: PointerEvent) => {
      if (e.pointerType === 'mouse' && e.button !== 0) return
      pts.set(e.pointerId, { x: e.clientX, y: e.clientY })
      if (pts.size === 1) { travel = 0; moved.current = false } else moved.current = true
    }
    const move = (e: PointerEvent) => {
      const p = pts.get(e.pointerId)
      if (!p) return
      if (pts.size === 1) {
        const dx = e.clientX - p.x, dy = e.clientY - p.y
        p.x = e.clientX; p.y = e.clientY
        travel += Math.abs(dx) + Math.abs(dy)
        if (travel < 4) return // a click, not a drag
        moved.current = touched.current = true
        view.current.x += dx; view.current.y += dy
        svg.classList.add('is-drag')
        apply()
      } else if (pts.size === 2) {
        const before = mid()
        p.x = e.clientX; p.y = e.clientY
        const after = mid()
        const r = svg.getBoundingClientRect()
        view.current.x += after.x - before.x; view.current.y += after.y - before.y
        zoomAt(after.x - r.left, after.y - r.top, after.d / before.d)
      }
    }
    const up = (e: PointerEvent) => {
      pts.delete(e.pointerId)
      if (!pts.size) { svg.classList.remove('is-drag'); setTimeout(() => { moved.current = false }, 0) }
    }
    const wheel = (e: WheelEvent) => {
      e.preventDefault()
      const r = svg.getBoundingClientRect()
      zoomAt(e.clientX - r.left, e.clientY - r.top, Math.exp(-e.deltaY * (e.ctrlKey ? 0.01 : 0.0015)))
    }
    svg.addEventListener('pointerdown', down)
    window.addEventListener('pointermove', move)
    window.addEventListener('pointerup', up)
    window.addEventListener('pointercancel', up)
    svg.addEventListener('wheel', wheel, { passive: false })
    return () => {
      svg.removeEventListener('pointerdown', down)
      window.removeEventListener('pointermove', move)
      window.removeEventListener('pointerup', up)
      window.removeEventListener('pointercancel', up)
      svg.removeEventListener('wheel', wheel)
    }
  }, [apply, zoomAt])

  const pick = useCallback((id: string) => { if (!moved.current) onSel(id) }, [onSel])

  const labelled = new Set<string>()
  return (
    <div className="map-stage" onKeyDown={(e) => {
      if (e.key === 'f' || e.key === 'F') refit()
      else if (e.key === '+' || e.key === '=') zoomBy(1.25)
      else if (e.key === '-') zoomBy(0.8)
    }}>
      <svg ref={svgRef} className="map-svg" role="group" aria-label={`${canvas.title}: workflow graph. Drag to pan, scroll to zoom.`}
        onClick={() => { if (!moved.current) onSel(null) }}>
        <defs>
          <pattern ref={patRef} id={`${uid}d`} width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1.2" cy="1.2" r="1.2" className="map-dot" /></pattern>
          <marker id={`${uid}a`} viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" className="map-arrow" /></marker>
          <marker id={`${uid}f`} viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" className="map-arrow-fail" /></marker>
        </defs>
        <rect width="100%" height="100%" fill={`url(#${uid}d)`} />
        <g ref={gRef}>
          <g>
            {edges.map((e, i) => {
              const a = byId.get(e.from), b = byId.get(e.to)
              if (!a || !b) return null
              const hit = sel !== null && (e.from === sel || e.to === sel)
              let label = null
              if (e.label && (a.kind === 'router' || a.kind === 'gate') && !labelled.has(`${e.from}-${e.port}`)) {
                labelled.add(`${e.from}-${e.port}`)
                const [x1, y1] = outPort(a, e.port ?? 0, e.ports ?? 1)
                label = <text x={x1 + 12} y={y1 - 5} className={`me-label${sel && !hit ? ' is-dim' : ''}`}>{e.label}</text>
              }
              return (
                <g key={i}>
                  <path d={edgePath(e, a, b)} className={`me me-${e.type}${hit ? ' is-hl' : ''}${sel && !hit ? ' is-dim' : ''}`}
                    markerEnd={e.type === 'attach' ? undefined : `url(#${uid}${e.type === 'fail' ? 'f' : 'a'})`} />
                  {label}
                </g>
              )
            })}
          </g>
          <g>
            {nodes.map((n) => (
              <NodeView key={n.id} n={n} wiring={wiring.get(n.id)!} avatar={n.info.bot ? avatars[n.info.bot] : undefined}
                selected={n.id === sel} dim={linked !== null && !linked.has(n.id)} onPick={pick} />
            ))}
          </g>
        </g>
      </svg>
      <div className="map-zoom" role="group" aria-label="Zoom">
        <button type="button" className="tb-btn tb-icon" aria-label="Zoom out" onClick={() => zoomBy(0.8)}><Minus size={16} strokeWidth={1.6} aria-hidden="true" /></button>
        <span className="num" aria-live="polite">{Math.round(zoom * 100)}%</span>
        <button type="button" className="tb-btn tb-icon" aria-label="Zoom in" onClick={() => zoomBy(1.25)}><Plus size={16} strokeWidth={1.6} aria-hidden="true" /></button>
        <i className="tb-sep" aria-hidden="true" />
        <button type="button" className="tb-btn" onClick={refit}><Maximize size={15} strokeWidth={1.6} aria-hidden="true" />Fit</button>
      </div>
    </div>
  )
}

// ── details of the clicked node ──────────────────────────────────────────────

const list = (v: unknown): string[] => (Array.isArray(v) ? v.map(String) : [])

function Field({ title, children }: { title: string; children: ReactNode }) {
  return <section className="mi-field"><h4 className="label">{title}</h4>{children}</section>
}

function Info({ node, canvases, leaving, onOpen, onClose, onEdit }: { node: MapNode; canvases: MapCanvas[]; leaving?: boolean; onOpen: (id: string) => void; onClose: () => void; onEdit: (path: string) => void }) {
  const i = node.info
  // the API types `inputs` as a list, but bot nodes send a name -> default object; take both
  const inputs = Array.isArray(i.inputs) ? i.inputs.map((v) => [String(v), ''] as const) : Object.entries((i.inputs ?? {}) as Record<string, unknown>).map(([k, v]) => [k, v === null || v === undefined ? '' : String(v)] as const)
  const target = i.link ? canvases.find((c) => c.id === i.link) : undefined
  return (
    <aside className="map-info selectable" data-leaving={leaving || undefined} inert={leaving} aria-label={`${node.label} details`}>
      <header>
        <div>
          <p className="mi-type label">{i.type ?? node.kind}</p>
          <h3>{node.label}</h3>
        </div>
        <button type="button" className="tb-btn tb-icon" aria-label="Close details" onClick={onClose}><X size={18} strokeWidth={1.6} aria-hidden="true" /></button>
      </header>
      {target && <button type="button" className="btn btn-primary btn-block" onClick={() => onOpen(target.id)}>Open {target.title}</button>}
      {editable(i.file) && (
        <button type="button" className="btn btn-quiet btn-block" onClick={() => onEdit(i.file as string)}>
          <Pencil size={14} strokeWidth={1.6} aria-hidden="true" />Edit {String(i.file).endsWith('.md') ? 'prompt and model' : 'this file'}
        </button>
      )}
      {i.description && <p>{i.description}</p>}
      {i.note && <Field title="Step note"><p>{i.note}</p></Field>}
      {i.step && <Field title="Step"><code>{i.step}</code></Field>}
      {i.condition && <Field title="Condition"><p><code>{i.condition}</code></p>{i.on_fail && <p className="mute">On false, go to <code>{i.on_fail}</code></p>}</Field>}
      {list(i.conditions).length > 0 && <Field title="Branches"><ul>{list(i.conditions).map((c) => <li key={c}><code>{c}</code></li>)}</ul></Field>}
      {i.model && <Field title="Model"><code>{i.model}</code></Field>}
      {inputs.length > 0 && <Field title="Inputs"><ul>{inputs.map(([k, v]) => <li key={k}><code>{k}</code>{v && <span className="mute"> {v}</span>}</li>)}</ul></Field>}
      {(i.tools?.length ?? 0) > 0 && <Field title="Tools"><ul>{i.tools!.map((t) => <li key={t.id}><code>{t.id}</code> <span className="mute">{t.desc}</span></li>)}</ul></Field>}
      {list(i.subagents).length > 0 && <Field title="Subagents"><p className="mi-chips">{list(i.subagents).map((s) => <code key={s}>{s}</code>)}</p></Field>}
      {list(i.steps).length > 0 && <Field title="Steps"><p className="mi-chips">{list(i.steps).map((s) => <code key={s}>{s}</code>)}</p></Field>}
      {i.impl && <Field title="Implementation"><p><code>{i.impl}</code>{i.status && <span className="mute"> {i.status}</span>}</p></Field>}
      {list(i.markets).length > 0 && <Field title="Markets"><p>{list(i.markets).join(', ')}</p></Field>}
      {list(i.used_by).length > 0 && <Field title="Used by"><ul>{list(i.used_by).map((u) => <li key={u}>{u}</li>)}</ul></Field>}
      {list(i.outputs).length > 0 && <Field title="Outputs"><ul>{list(i.outputs).map((o) => <li key={o}>{o}</li>)}</ul></Field>}
      {i.file && <Field title="File"><code>{i.file}</code></Field>}
      {i.prompt && <Field title="Prompt (excerpt)"><pre>{i.prompt}</pre></Field>}
    </aside>
  )
}

// ── the screen ───────────────────────────────────────────────────────────────

export function MapView({ map }: { map: Query<AgentMap> }) {
  const data = map.data
  const [canvasId, setCanvasId] = useState('overview')
  const [sel, setSel] = useState<string | null>(null)
  // tools start hidden, as in docs/agent-canvas.html: a bot has up to 18, and their edges bury the flow
  const [hidden, setHidden] = useState<ReadonlySet<string>>(new Set(['tool']))
  // the map file in the editor: kept after it shuts so the window can leave, and a new key per opening gives a fresh editor
  const [ed, setEd] = useState<{ path: string; n: number; open: boolean } | null>(null)
  const startEdit = (path: string) => setEd((e) => ({ path, n: (e?.n ?? 0) + 1, open: true }))

  const chosen = data?.canvases.find((c) => c.id === canvasId) ?? data?.canvases[0]
  const canvas = useMemo(() => (chosen?.id === 'overview' ? twoColumns(chosen, rank) : chosen), [chosen])
  const node = canvas?.nodes.find((n) => n.id === sel)
  // the details panel fades out before it goes: keep the last node for that moment
  const infoState = usePresence(!!node)
  const lastNode = useRef(node)
  if (node) lastNode.current = node
  const infoNode = node ?? lastNode.current
  const open = (id: string) => { setCanvasId(id); setSel(null) }
  const toggle = (k: string) => setHidden((h) => { const n = new Set(h); if (!n.delete(k)) n.add(k); return n })

  useEffect(() => {
    const esc = (e: KeyboardEvent) => { if (e.key === 'Escape' && sel) setSel(null) }
    window.addEventListener('keydown', esc)
    return () => window.removeEventListener('keydown', esc)
  }, [sel])

  const counts = useMemo(() => {
    const c: Record<string, number> = {}
    for (const n of canvas?.nodes ?? []) { const k = layerKey(n.layer); if (k) c[k] = (c[k] ?? 0) + 1 }
    return c
  }, [canvas])

  const groups = useMemo(() => {
    const g = new Map<string, MapCanvas[]>()
    for (const c of data?.canvases ?? []) g.set(c.group, [...(g.get(c.group) ?? []), c])
    return [...g]
  }, [data])

  let main
  if (!data && map.error) main = <div className="map-msg"><Notice title="The map did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={map.refresh}>Try again</button>}>{map.error.message}</Notice></div>
  else if (!data) main = <BotWait bot="lemma" move="plan" title="Drawing the map">Every bot, helper and tool, and what each one passes on.</BotWait>
  else if (!canvas) main = <div className="map-msg"><Notice title="The map is empty">The backend returned no canvases. Check that agents/ and workflows/ hold YAML, run `make map`, then reload.</Notice></div>
  else if (!canvas.nodes.length) main = <div className="map-msg"><Notice title={`${canvas.title} has no nodes`}>This canvas is defined but empty. Check its YAML in {canvas.file}.</Notice></div>
  else main = (
    <>
      <header className="map-bar">
        <div className="map-title">
          <h2>{titleOf(canvas)}</h2>
          {canvas.subtitle && canvas.id !== 'overview' && <p className="mute" title={canvas.subtitle}>{canvas.subtitle}</p>}
        </div>
        {editable(canvas.file) && (
          <button type="button" className="btn btn-quiet btn-sm" onClick={() => startEdit(canvas.file)} title={`Edit the steps in ${canvas.file}`}>
            <Pencil size={14} strokeWidth={1.6} aria-hidden="true" />Edit workflow
          </button>
        )}
        <div className="seg" role="group" aria-label="Sub-nodes">
          {LAYERS.filter((l) => counts[l.key]).map((l) => (
            <button key={l.key} type="button" aria-pressed={!hidden.has(l.key)} onClick={() => toggle(l.key)}>{l.label} <span className="num">{counts[l.key]}</span></button>
          ))}
        </div>
      </header>
      <p className="plain map-plain">{SAYS[canvas.id.split(':')[0]] ?? SAYS.workflow} Click a box to read what it does. Drag to move, scroll to zoom.</p>
      <Stage key={canvas.id} canvas={canvas} hidden={hidden} sel={sel} onSel={setSel} avatars={data.avatars ?? {}} />
      {infoState && infoNode && <Info node={infoNode} canvases={data.canvases} leaving={infoState === 'leaving'} onOpen={open} onClose={() => setSel(null)} onEdit={startEdit} />}
    </>
  )

  return (
    <div className="map">
      <nav className="panel map-nav" aria-label="Canvases">
        {groups.map(([group, items]) => (
          <section key={group}>
            <h2 className="panel-head">{group}</h2>
            <ul>
              {items.map((c) => (
                <li key={c.id}>
                  <button type="button" className="map-item" aria-current={c.id === canvas?.id ? 'true' : undefined} onClick={() => open(c.id)}>
                    <span>{titleOf(c)}</span><span className="num mute" title={`${c.nodes.length} boxes`}>{c.nodes.length}</span>
                  </button>
                </li>
              ))}
            </ul>
          </section>
        ))}
        {data && <p className="map-gen mute num">Map drawn {data.generated_at}</p>}
      </nav>
      <section className="panel map-main" aria-label="Workflow map">{main}</section>
      {ed && <FileEditor key={ed.n} path={ed.path} open={ed.open} onClose={() => setEd((e) => e && { ...e, open: false })} onSaved={map.refresh} />}
    </div>
  )
}
