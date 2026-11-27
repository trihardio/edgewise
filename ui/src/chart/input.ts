// Mouse handling for the drawing tools. Lightweight Charts listens for mousedown on its own canvases, so ours is a
// capture listener on the chart's container: when a tool is active, or the pointer is on a drawing, we take the
// event (the chart does not pan); otherwise the chart gets it as usual. Nothing here places an order.
import type { IChartApi, ISeriesApi, SeriesType } from 'lightweight-charts'
import type { Candle } from '../api'
import { priceDecimals } from '../lib/format'
import { getState, setPlan } from '../lib/store'
import { addDrawing, afterDrawing, draw, drawingsOf, findDrawing, openEditor, POSITION, setBox, updateDrawing, type Anchor, type Box, type ShapeTool, type Tool } from './drawings'
import { atr14, barStep, logicalOfTime, roundTo, timeOfLogical } from './geometry'
import { prefs, setRange } from './prefs'
import { isShapeTool, SHAPE_POINTS } from './shapes'
import type { DrawingsPrimitive, Hit } from './primitive'
import { getUi, setUi, toast } from './state'

export interface InputEnv {
  el: HTMLElement
  chart: IChartApi
  series(): ISeriesApi<SeriesType> | null
  prim: DrawingsPrimitive
  candles(): Candle[]
  symbol(): string
}

interface Pt { x: number; y: number }
interface Orig { a?: Anchor; b?: Anchor; pts?: Anchor[]; plan?: { entry: number; stop: number | null; targets: number[] }; box?: Box }
type Gesture =
  | { kind: 'tool'; tool: Tool; down: Pt }
  | { kind: 'drag'; hit: Hit; down: Pt; l0: number; p0: number; orig: Orig }

const TWO_POINT: Tool[] = ['trend', 'measure']
const num = (v: string) => { const n = Number(v.replace(/,/g, '')); return v.trim() && Number.isFinite(n) && n > 0 ? n : null }

export function attachInput(env: InputEnv): () => void {
  const { el, chart } = env
  const ts = chart.timeScale()
  let g: Gesture | null = null
  let lastPt: Pt = { x: 0, y: 0 } // the last point added to a brush stroke

  const media = (e: MouseEvent): Pt => { const r = el.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top } }
  const inPane = (p: Pt) => { const s = chart.paneSize(); return p.x >= 0 && p.y >= 0 && p.x <= s.width && p.y <= s.height }
  const priceAt = (y: number) => env.series()?.coordinateToPrice(y) ?? null
  const roundPrice = (v: number) => roundTo(v, priceDecimals(env.symbol(), v))
  const fmt = (v: number) => String(roundPrice(v))

  /** Pointer -> time and price. With the magnet on, snap to the nearest bar and its nearest O, H, L or C. */
  function anchorAt(pt: Pt, magnet: boolean): Anchor | null {
    const c = env.candles()
    const l = ts.coordinateToLogical(pt.x), p = priceAt(pt.y)
    if (!c.length || l === null || p === null) return null
    let lg: number = l, price: number = p
    const i = Math.round(l)
    if (magnet && i >= 0 && i < c.length) {
      lg = i
      const b = c[i]
      price = [b.o, b.h, b.l, b.c].reduce((best, v) => (Math.abs(v - p) < Math.abs(best - p) ? v : best))
    }
    return { t: timeOfLogical(c, lg), p: roundPrice(price) }
  }

  /** Long or short: write entry, stop and target into the plan draft. The stop is 1 ATR(14) away, the target 2R. */
  function placePosition(side: 'long' | 'short', a: Anchor) {
    const sym = env.symbol()
    const dec = priceDecimals(sym, a.p)
    let risk = atr14(env.candles()) ?? a.p * 0.01
    if (side === 'long' && a.p - risk <= 0) risk = a.p * 0.01 // never a stop at or below zero
    risk = Math.max(risk, 10 ** -dec) // and never rounded onto the entry
    const dir = side === 'long' ? 1 : -1
    setPlan(sym, { side, entry: fmt(a.p), stop: fmt(a.p - dir * risk), targets: [fmt(a.p + dir * 2 * risk)] })
    setBox(sym, { t: a.t, span: 12 })
    draw.set({ ...afterDrawing(), selected: POSITION })
    prefs.set({ panel: 'plan' })
    toast(`${side === 'long' ? 'Long' : 'Short'} plan drawn: stop 1 ATR away, target 2R. Drag the handles or edit it in the Trade plan. Nothing is sent.`)
  }

  function startDrag(hit: Hit, pt: Pt): Gesture | null {
    const sym = env.symbol(), c = env.candles()
    const l0 = ts.coordinateToLogical(pt.x), p0 = priceAt(pt.y)
    if (l0 === null || p0 === null) return null
    const orig: Orig = {}
    if (hit.id === POSITION) {
      const plan = getState().plans[sym]
      const entry = plan ? num(plan.entry) : null
      if (!plan || entry === null) return null
      orig.plan = { entry, stop: num(plan.stop), targets: plan.targets.flatMap((t) => num(t) ?? []) }
      orig.box = draw.get().boxes[sym] ?? { t: c[c.length - 1].t, span: 12 }
    } else {
      const d = drawingsOf(draw.get(), sym).find((x) => x.id === hit.id)
      if (!d) return null
      if (d.kind === 'trend') { orig.a = d.a; orig.b = d.b }
      else if (d.kind === 'shape') orig.pts = d.pts
    }
    return { kind: 'drag', hit, down: pt, l0, p0, orig }
  }

  function applyDrag(gs: Extract<Gesture, { kind: 'drag' }>, pt: Pt) {
    const sym = env.symbol(), c = env.candles()
    const l = ts.coordinateToLogical(pt.x), p = priceAt(pt.y)
    if (l === null || p === null || !c.length) return
    const magnet = draw.get().magnet
    const dl = l - gs.l0, dp = p - gs.p0
    const step = barStep(c)
    const { part, id } = gs.hit
    const snapped = anchorAt(pt, magnet)
    const target = drawingsOf(draw.get(), sym).find((x) => x.id === id)
    if (target?.kind === 'shape') { // a shape made with the drawing tools: drag a handle to move one point, the line to move all
      if (part === 'body' && gs.orig.pts) updateDrawing(sym, id, { pts: gs.orig.pts.map((a) => ({ t: timeOfLogical(c, logicalOfTime(c, a.t, step) + dl, step), p: roundPrice(a.p + dp) })) })
      else if (part.startsWith('p') && snapped) updateDrawing(sym, id, { pts: target.pts.map((a, k) => (k === Number(part.slice(1)) ? snapped : a)) })
      return
    }
    if (part === 'a' || part === 'b') { if (snapped) updateDrawing(sym, id, { [part]: snapped }) }
    else if (part === 'line' && gs.orig.a && gs.orig.b) {
      const mv = (a: Anchor): Anchor => ({ t: timeOfLogical(c, logicalOfTime(c, a.t, step) + dl, step), p: roundPrice(a.p + dp) })
      updateDrawing(sym, id, { a: mv(gs.orig.a), b: mv(gs.orig.b) })
    } else if (part === 'hline') updateDrawing(sym, id, { p: roundPrice(p) })
    else if (id === POSITION && gs.orig.plan && gs.orig.box) {
      const price = snapped?.p ?? p
      if (part === 'stop' && price > 0) setPlan(sym, { stop: fmt(price) })
      else if (part === 'target' && price > 0) setPlan(sym, { targets: [fmt(price), ...(getState().plans[sym]?.targets.slice(1) ?? [])] })
      else if (part === 'right') setBox(sym, { t: gs.orig.box.t, span: Math.max(2, Math.round(l - logicalOfTime(c, gs.orig.box.t, step))) })
      else if (part === 'body') {
        const { entry, stop, targets } = gs.orig.plan
        const all = [entry, ...(stop === null ? [] : [stop]), ...targets]
        if (all.some((v) => v + dp <= 0)) return
        setPlan(sym, { entry: fmt(entry + dp), ...(stop === null ? {} : { stop: fmt(stop + dp) }), targets: targets.length ? targets.map((t) => fmt(t + dp)) : [''] })
        setBox(sym, { t: timeOfLogical(c, logicalOfTime(c, gs.orig.box.t, step) + dl, step), span: gs.orig.box.span })
      }
    }
  }

  function commit(tool: 'trend' | 'measure', a: Anchor, b: Anchor | null) {
    if (!b || (a.t === b.t && a.p === b.p)) { draw.set({ ...afterDrawing(), draft: null }); return }
    if (tool === 'trend') draw.set({ ...afterDrawing(), draft: null, selected: addDrawing(env.symbol(), { kind: 'trend', a, b }) })
    else draw.set({ ...afterDrawing(), draft: null, measure: { a, b }, selected: null })
  }

  /** A shape tool's click (or the end of a drag): add a point, or finish the shape. */
  function finishShape(tool: ShapeTool, pts: Anchor[] | null) {
    const s = draw.get()
    if (!pts || pts.length < (SHAPE_POINTS[tool] || 2)) { draw.set({ shapeDraft: null, ...afterDrawing() }); return }
    if (tool === 'text') { draw.set({ shapeDraft: null, textAsk: { id: null, anchor: pts[0], value: '' } }); return }
    const text = tool === 'emoji' ? s.emoji : undefined
    draw.set({ ...afterDrawing(), shapeDraft: null, selected: addDrawing(env.symbol(), { kind: 'shape', shape: tool, pts, ...(text ? { text } : {}) }) })
  }

  function shapeUp(tool: ShapeTool, down: Pt, pt: Pt, clicks: number) {
    const s = draw.get(), sd = s.shapeDraft?.tool === tool ? s.shapeDraft : null
    const here = anchorAt(pt, s.magnet)
    if (!here) return
    if (tool === 'brush') { finishShape(tool, sd?.pts ?? null); return }
    if (tool === 'path') { // a click adds a point, a double-click ends the path
      if (clicks >= 2) finishShape(tool, sd?.pts ?? null)
      else draw.set({ shapeDraft: { tool, pts: [...(sd?.pts ?? []), here], cursor: null } })
      return
    }
    const n = SHAPE_POINTS[tool]
    if (n === 1) { finishShape(tool, [here]); return }
    const first = sd ? null : anchorAt(down, s.magnet)
    if (!sd && !first) return
    const moved = Math.hypot(pt.x - down.x, pt.y - down.y) > 4
    const pts = sd ? [...sd.pts, here] : moved && n === 2 ? [first!, here] : [first!]
    if (pts.length >= n) finishShape(tool, pts)
    else draw.set({ shapeDraft: { tool, pts, cursor: null } })
  }

  const onMove = (e: MouseEvent) => {
    if (!g) return
    const pt = media(e)
    if (g.kind === 'drag') { applyDrag(g, pt); return }
    const s = draw.get()
    if (isShapeTool(g.tool)) {
      const tool = g.tool
      if (tool === 'brush') { // freehand: a point every few pixels
        const here = anchorAt(pt, s.magnet), first = anchorAt(g.down, s.magnet)
        if (here && Math.hypot(pt.x - lastPt.x, pt.y - lastPt.y) > 3) { draw.set({ shapeDraft: { tool, pts: [...(s.shapeDraft?.pts ?? (first ? [first] : [])), here], cursor: null } }); lastPt = pt }
      } else if (SHAPE_POINTS[tool] >= 2 && Math.hypot(pt.x - g.down.x, pt.y - g.down.y) > 4) { // dragging from the first point
        const first = s.shapeDraft?.pts[0] ?? anchorAt(g.down, s.magnet)
        if (first) draw.set({ shapeDraft: { tool, pts: s.shapeDraft?.pts ?? [first], cursor: anchorAt(pt, s.magnet) } })
      }
      return
    }
    if (TWO_POINT.includes(g.tool) && Math.hypot(pt.x - g.down.x, pt.y - g.down.y) > 4) {
      const a = s.draft?.a ?? anchorAt(g.down, s.magnet)
      if (a) draw.set({ draft: { kind: g.tool as 'trend' | 'measure', a, b: anchorAt(pt, s.magnet) } })
    }
  }

  const onUp = (e: MouseEvent) => {
    const gs = g
    g = null
    window.removeEventListener('mousemove', onMove)
    window.removeEventListener('mouseup', onUp)
    if (!gs || gs.kind === 'drag') return
    const s = draw.get()
    if (s.tool !== gs.tool) return // Esc or another tool was chosen mid-gesture
    const pt = media(e)
    const moved = Math.hypot(pt.x - gs.down.x, pt.y - gs.down.y) > 4
    if (isShapeTool(gs.tool)) { shapeUp(gs.tool, gs.down, pt, e.detail); return }
    if (gs.tool === 'trend' || gs.tool === 'measure') {
      if (s.draft) commit(gs.tool, s.draft.a, anchorAt(pt, s.magnet))
      else if (moved) { const a = anchorAt(gs.down, s.magnet); if (a) commit(gs.tool, a, anchorAt(pt, s.magnet)) }
      else { const a = anchorAt(pt, s.magnet); if (a) draw.set({ draft: { kind: gs.tool, a, b: null } }) }
      return
    }
    const a = anchorAt(gs.down, s.magnet)
    if (!a) return
    if (gs.tool === 'hline') draw.set({ ...afterDrawing(), selected: addDrawing(env.symbol(), { kind: 'hline', p: a.p }) })
    else if (gs.tool === 'long' || gs.tool === 'short') placePosition(gs.tool, a)
  }

  /** Picking a candle range for the profiles: the first click marks one end, the second the other (either order). */
  function pickRange(pick: { key: string; first: number | null }, pt: Pt) {
    const c = env.candles(), l = ts.coordinateToLogical(pt.x)
    if (!c.length || l === null) return
    const t = c[Math.max(0, Math.min(c.length - 1, Math.round(l)))].t
    if (pick.first === null) { setUi({ rangePick: { ...pick, first: t } }); toast('Now click the last candle of the range'); return }
    setRange(pick.key, { from: Math.min(pick.first, t), to: Math.max(pick.first, t) })
    setUi({ rangePick: null })
  }

  const begin = (next: Gesture) => {
    g = next
    window.addEventListener('mousemove', onMove)
    window.addEventListener('mouseup', onUp)
  }

  const onDown = (e: MouseEvent) => {
    if (e.button !== 0 || g || !env.series()) return
    const pt = media(e)
    if (!inPane(pt)) return
    const pick = getUi().rangePick
    if (pick) { e.stopPropagation(); e.preventDefault(); pickRange(pick, pt); return }
    const s = draw.get()
    if (s.tool !== 'cursor') { e.stopPropagation(); e.preventDefault(); lastPt = pt; begin({ kind: 'tool', tool: s.tool, down: pt }); return }
    const hit = s.locked ? null : env.prim.hit(pt.x, pt.y)
    if (!hit) { if (s.selected || s.measure) draw.set({ selected: null, measure: null }); return } // the chart pans
    if (hit.id !== POSITION && findDrawing(hit.id, env.symbol())?.locked) { draw.set({ selected: hit.id, measure: null }); return } // locked: selected, not moved
    const gs = startDrag(hit, pt)
    if (!gs) return
    e.stopPropagation(); e.preventDefault()
    draw.set({ selected: hit.id })
    begin(gs)
  }

  // pointer feedback and the rubber band between the first click and the second
  const onHover = (e: MouseEvent) => {
    if (g) return
    const pt = media(e), s = draw.get()
    if (s.draft && inPane(pt)) { const b = anchorAt(pt, s.magnet); if (b) draw.set({ draft: { ...s.draft, b } }); return }
    if (s.shapeDraft && inPane(pt)) { const b = anchorAt(pt, s.magnet); if (b) draw.set({ shapeDraft: { ...s.shapeDraft, cursor: b } }); return }
    const hit = s.tool === 'cursor' && !s.locked && inPane(pt) ? env.prim.hit(pt.x, pt.y) : null
    el.dataset.hit = !hit ? '' : hit.part === 'stop' || hit.part === 'target' || hit.part === 'hline' ? 'ns' : 'move'
  }

  // double-click a drawing (or the position box) to open its settings; a text opens on its Text tab
  const onDouble = (e: MouseEvent) => {
    const pt = media(e), s = draw.get()
    if (s.tool !== 'cursor' || s.locked || !inPane(pt)) return
    const hit = env.prim.hit(pt.x, pt.y)
    if (!hit) return
    const d = drawingsOf(s, env.symbol()).find((x) => x.id === hit.id)
    openEditor(hit.id, d && d.kind === 'shape' && d.shape === 'text' ? 'text' : undefined)
  }

  el.addEventListener('mousedown', onDown, true)
  el.addEventListener('mousemove', onHover)
  el.addEventListener('dblclick', onDouble)
  return () => {
    el.removeEventListener('dblclick', onDouble)
    el.removeEventListener('mousedown', onDown, true)
    el.removeEventListener('mousemove', onHover)
    window.removeEventListener('mousemove', onMove)
    window.removeEventListener('mouseup', onUp)
  }
}
