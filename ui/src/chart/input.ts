// Mouse handling for the drawing tools. Lightweight Charts listens for mousedown on its own canvases, so ours is a
// capture listener on the chart's container: when a tool is active, or the pointer is on a drawing, we take the
// event (the chart does not pan); otherwise the chart gets it as usual. Nothing here places an order.
import type { IChartApi, ISeriesApi, SeriesType } from 'lightweight-charts'
import type { Candle } from '../api'
import { marketOf, priceDecimals, typedNumber } from '../lib/format'
import { getState, setPlan } from '../lib/store'
import { addDrawing, adoptCopy, adoptPosition, afterDrawing, cancel, draw, drawingsOf, magnetNow, findDrawing, openEditor, POSITION, RANGE_SEL, selectedRange, setBox, TRENDS, updateDrawing, type Anchor, type Box, type Drawing, type ShapeTool, type Tool } from './drawings'
import { atr14, barStep, boxTime, dragBox, dragRange, freePrice, logicalOfTime, planDecimals, placeBox, roundTo, timeOfLogical } from './geometry'
import { addRange, prefs, profileShown, rangeKey, setDfp, setRanges, type CandleRange } from './prefs'
import { isImageSrc, isNote } from './drawstyle'
import { FREEHAND, isShapeTool, OPEN, SHAPE_POINTS } from './shapes'
import { TV_POS, type DrawingsPrimitive, type Hit, type PositionCopy } from './primitive'
import { snapPrice } from './paperlayer'
import { setUi, toast } from './state'

export interface InputEnv {
  el: HTMLElement
  chart: IChartApi
  series(): ISeriesApi<SeriesType> | null
  prim: DrawingsPrimitive
  candles(): Candle[]
  symbol(): string
  copies(): Drawing[] // the copied TradingView drawings that can become the trader's own
  positions(): PositionCopy[] // the copied TradingView long/short positions
  picking(): boolean // bar replay waits for its start bar: every press is the chart's, also one on a line or with a tool in hand
}

interface Pt { x: number; y: number }
interface Orig { a?: Anchor; b?: Anchor; pts?: Anchor[]; plan?: { entry: number; stop: number | null; targets: number[] }; box?: Box; range?: CandleRange }
type Gesture =
  | { kind: 'tool'; tool: Tool; down: Pt }
  | { kind: 'drag'; hit: Hit; down: Pt; l0: number; p0: number; orig: Orig }

const TWO_POINT: Tool[] = ['trend', 'measure', 'range', 'infoline', 'extended']
type TwoPoint = 'trend' | 'measure' | 'range' | 'infoline' | 'extended'
const draftKind = (t: TwoPoint) => (t === 'infoline' || t === 'extended' ? 'trend' : t) // info and extended lines preview as trend lines
const WEAK_PX = 12 // the weak magnet snaps only this close to an open, high, low or close
const num = (v: string) => { const n = typedNumber(v); return n !== null && n > 0 ? n : null }

/** Pick a picture from this computer for the Image tool: made smaller until it fits IMAGE_MAX (it is kept in localStorage),
 * as WebP (PNG where WebP can't be written). Null when nothing was picked or it can't be made to fit. */
export function pickImage(): Promise<string | null> {
  return new Promise((done) => {
    const inp = document.createElement('input')
    inp.type = 'file'; inp.accept = 'image/png,image/jpeg,image/gif,image/webp'
    inp.onchange = () => { const f = inp.files?.[0]; if (!f) done(null); else shrink(f).then(done, () => { toast('That image could not be read'); done(null) }) }
    inp.addEventListener('cancel', () => done(null))
    inp.click()
  })
}
async function shrink(f: File): Promise<string | null> {
  const url = URL.createObjectURL(f)
  try {
    const img = await new Promise<HTMLImageElement>((ok, bad) => { const i = new Image(); i.onload = () => ok(i); i.onerror = bad; i.src = url })
    for (const [side, q] of [[1000, 0.85], [800, 0.8], [600, 0.75], [400, 0.7], [300, 0.6]]) {
      const k = Math.min(1, side / Math.max(1, img.naturalWidth, img.naturalHeight))
      const cv = document.createElement('canvas')
      cv.width = Math.max(1, Math.round(img.naturalWidth * k)); cv.height = Math.max(1, Math.round(img.naturalHeight * k))
      cv.getContext('2d')?.drawImage(img, 0, 0, cv.width, cv.height)
      const src = cv.toDataURL('image/webp', q)
      if (isImageSrc(src)) return src
    }
    toast('That image is too big to keep on the chart, even made smaller')
    return null
  } finally { URL.revokeObjectURL(url) }
}

// the long/short box becomes an order, so its prices stay real ones: the exchange's price steps on IDX, fine steps elsewhere
const planDec = (sym: string, v: number) => planDecimals(v, priceDecimals(sym, v))
/** A plan price as text, dragged or typed. */
export const planText = (sym: string, v: number) => { if (marketOf(sym) === 'idx') return String(snapPrice(v, true, 0)); const dec = planDec(sym, v), s = String(roundTo(v, dec)); return s.includes('e') ? v.toFixed(dec) : s } // never 1e-7

/** A candle range's settings are those of the profile that draws it. */
export const openRangeSettings = () => setUi({ indDialog: profileShown(prefs.get(), 'dfp', getState().tf) ? 'dfp' : 'vp' })

export function attachInput(env: InputEnv): () => void {
  const { el, chart } = env
  const ts = chart.timeScale()
  let g: Gesture | null = null
  let lastPt: Pt = { x: 0, y: 0 } // the last point added to a brush stroke
  let pressed: Pt | null = null // a press on no drawing: the chart pans, but if it doesn't move it selects the range under it
  // ⇧ held while drawing or dragging: horizontal lock (Rassam, 2026-11-29). A point keeps its reference's price (a line's
  // first point, a shape's previous point, a dragged point's own), so only its time moves. Read from every mouse event.
  let shift = false
  const lock = (a: Anchor | null, ref: Anchor | null | undefined): Anchor | null => (shift && a && ref ? { t: a.t, p: ref.p } : a)

  const media = (e: MouseEvent): Pt => { const r = el.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top } }
  const inPane = (p: Pt) => { const s = chart.paneSize(); return p.x >= 0 && p.y >= 0 && p.x <= s.width && p.y <= s.height }
  const priceAt = (y: number) => env.series()?.coordinateToPrice(y) ?? null
  const fmt = (v: number) => planText(env.symbol(), v)

  /** Pointer -> time and price. Magnet (TradingView's): snap to the bar under the pointer and its nearest open, high, low
   * or close (a wick end or a body edge). Strong always snaps; weak only when that price is within WEAK_PX of the pointer. */
  function anchorAt(pt: Pt, magnet: 'off' | 'weak' | 'strong'): Anchor | null {
    const c = env.candles()
    const l = ts.coordinateToLogical(pt.x), p = priceAt(pt.y)
    if (!c.length || l === null || p === null) return null
    let lg: number = l, price: number = p
    const i = Math.round(l)
    if (magnet !== 'off' && i >= 0 && i < c.length) {
      const b = c[i]
      const near = [b.o, b.h, b.l, b.c].reduce((best, v) => (Math.abs(v - p) < Math.abs(best - p) ? v : best))
      const y = env.series()?.priceToCoordinate(near)
      if (magnet === 'strong' || (y !== null && y !== undefined && Math.abs(y - pt.y) <= WEAK_PX)) { lg = i; price = near }
    }
    return { t: timeOfLogical(c, lg), p: freePrice(price) }
  }

  const snapFor = (tool: Tool) => (tool === 'range' ? 'off' : magnetNow()) // the range picks whole candles; prices don't matter

  /** Long or short: write entry, stop and target into the plan draft. The stop is 1 ATR(14) away, the target 2R. */
  function placePosition(side: 'long' | 'short', a: Anchor) {
    const sym = env.symbol()
    const dec = planDec(sym, a.p)
    let risk = atr14(env.candles()) ?? a.p * 0.01
    if (side === 'long' && a.p - risk <= 0) risk = a.p * 0.01 // never a stop at or below zero
    risk = Math.max(risk, 10 ** -dec) // and never rounded onto the entry
    const dir = side === 'long' ? 1 : -1
    setPlan(sym, { side, entry: fmt(a.p), stop: fmt(a.p - dir * risk), targets: [fmt(a.p + dir * 2 * risk)] })
    const c = env.candles(), m = marketOf(sym), l = logicalOfTime(c, a.t)
    setBox(sym, { t: boxTime(c, m, l), end: boxTime(c, m, l + 12) }) // 12 bars of this timeframe, kept as times
    draw.set({ ...afterDrawing(), selected: POSITION })
    prefs.set({ panel: 'plan' })
    toast(`${side === 'long' ? 'Long' : 'Short'} plan drawn: stop 1 ATR away, target 2R. Drag the handles or edit it in the Trade plan. Nothing is sent.`)
  }

  function startDrag(hit: Hit, pt: Pt): Gesture | null {
    const sym = env.symbol(), c = env.candles()
    const l0 = ts.coordinateToLogical(pt.x), p0 = priceAt(pt.y)
    if (l0 === null || p0 === null) return null
    const orig: Orig = {}
    if (hit.id.startsWith(RANGE_SEL)) {
      const range = selectedRange(hit.id)
      if (!range) return null
      orig.range = range
    } else if (hit.id === POSITION) {
      const plan = getState().plans[sym]
      const entry = plan ? num(plan.entry) : null
      if (!plan || entry === null) return null
      orig.plan = { entry, stop: num(plan.stop), targets: plan.targets.flatMap((t) => num(t) ?? []) }
      const { t, end } = placeBox(c, marketOf(sym), draw.get().boxes[sym])
      orig.box = { t, end }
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
    const magnet = magnetNow()
    const dl = l - gs.l0, dp = shift ? 0 : p - gs.p0
    const step = barStep(c)
    const { part, id } = gs.hit
    if (gs.orig.range) {
      const key = rangeKey(sym, getState().tf), next = dragRange(c, gs.orig.range, part as 'from' | 'to' | 'body', l - gs.l0)
      setRanges(key, (prefs.get().ranges[key] ?? []).map((r) => (r.id === next.id ? next : r)))
      return
    }
    const snapped = anchorAt(pt, magnet)
    const target = drawingsOf(draw.get(), sym).find((x) => x.id === id)
    if (target?.kind === 'shape') { // a shape made with the drawing tools: drag a handle to move one point, the line to move all
      if (part === 'body' && gs.orig.pts) updateDrawing(sym, id, { pts: gs.orig.pts.map((a) => ({ t: timeOfLogical(c, logicalOfTime(c, a.t, step) + dl, step), p: freePrice(a.p + dp) })) })
      // a channel's third handle sits under its second point (shapes.ts handlePoints), so it moves up and down only
      else if (part.startsWith('p') && snapped) { const k = Number(part.slice(1)), at = lock(snapped, gs.orig.pts?.[k])!, to = target.shape === 'channel' && k === 2 ? { ...at, t: target.pts[1].t } : at; updateDrawing(sym, id, { pts: target.pts.map((a, j) => (j === k ? to : a)) }) }
      return
    }
    if (part === 'a' || part === 'b') { if (snapped) updateDrawing(sym, id, { [part]: lock(snapped, gs.orig[part]) }) }
    else if (part === 'line' && gs.orig.a && gs.orig.b) {
      const mv = (a: Anchor): Anchor => ({ t: timeOfLogical(c, logicalOfTime(c, a.t, step) + dl, step), p: freePrice(a.p + dp) })
      updateDrawing(sym, id, { a: mv(gs.orig.a), b: mv(gs.orig.b) })
    } else if (part === 'hline') { if (!shift) updateDrawing(sym, id, { p: freePrice(p) }) } // a price line has no time to move
    else if (id === POSITION && gs.orig.plan && gs.orig.box) {
      const move = (edge: 'right' | 'entry' | 'body') => setBox(sym, dragBox(c, marketOf(sym), gs.orig.box!, edge, dl))
      const price = shift ? -1 : snapped?.p ?? p // locked: the stop and target handles stay put (they only move price)
      if (part === 'stop' && price > 0) setPlan(sym, { stop: fmt(price) })
      else if (part === 'target' && price > 0) setPlan(sym, { targets: [fmt(price), ...(getState().plans[sym]?.targets.slice(1) ?? [])] })
      else if (part === 'right') move('right')
      else if (part === 'entry' && (price > 0 || shift)) { // TradingView's round handle: the entry price and the start; the right edge stays
        if (!shift) setPlan(sym, { entry: fmt(price) })
        move('entry')
      }
      else if (part === 'body') {
        const { entry, stop, targets } = gs.orig.plan
        const all = [entry, ...(stop === null ? [] : [stop]), ...targets]
        if (all.some((v) => v + dp <= 0)) return
        setPlan(sym, { entry: fmt(entry + dp), ...(stop === null ? {} : { stop: fmt(stop + dp) }), targets: targets.length ? targets.map((t) => fmt(t + dp)) : [''] })
        move('body')
      }
    }
  }

  /** The fixed range: the candles from one click to the other (either order) become one more range for the profiles,
   * selected; with neither profile on, the Delta Flow Profile is turned on so the pick shows. */
  function commitRange(a: Anchor, b: Anchor) {
    const c = env.candles()
    if (!c.length) return
    const step = barStep(c), bar = (t: number) => c[Math.max(0, Math.min(c.length - 1, Math.round(logicalOfTime(c, t, step))))].t
    const [t1, t2] = [bar(a.t), bar(b.t)]
    const id = addRange(rangeKey(env.symbol(), getState().tf), { from: Math.min(t1, t2), to: Math.max(t1, t2) })
    if (!prefs.get().dfp.on && !prefs.get().vp.on) setDfp({ on: true })
    draw.set({ ...afterDrawing(), draft: null, selected: RANGE_SEL + id })
  }

  function commit(tool: TwoPoint, a: Anchor, b: Anchor | null) {
    if (tool === 'range') { commitRange(a, b ?? a); return }
    if (!b || (a.t === b.t && a.p === b.p)) { draw.set({ ...afterDrawing(), draft: null }); return }
    if (tool === 'trend' || tool === 'infoline' || tool === 'extended') {
      const preset = TRENDS[tool]
      draw.set({ ...afterDrawing(), draft: null, selected: addDrawing(env.symbol(), { kind: 'trend', a, b, ...(preset ? { name: preset.name, style: preset.style } : {}) }) })
    }
    else draw.set({ ...afterDrawing(), draft: null, measure: { a, b }, selected: null })
  }

  /** A shape tool's click (or the end of a drag): add a point, or finish the shape. */
  function finishShape(tool: ShapeTool, pts: Anchor[] | null) {
    const s = draw.get()
    if (!pts || pts.length < (SHAPE_POINTS[tool] || 2)) { draw.set({ shapeDraft: null, ...afterDrawing() }); return }
    if (tool === 'text') { draw.set({ shapeDraft: null, textAsk: { id: null, anchor: pts[0], value: '' } }); return }
    const text = tool === 'emoji' ? s.emoji : undefined
    const sym = env.symbol()
    if (tool === 'image') { // the picture is picked now (the click still counts as the user's gesture for the file dialog)
      const box = pts
      draw.set({ shapeDraft: null, ...afterDrawing() })
      void pickImage().then((src) => { if (src) draw.set({ selected: addDrawing(sym, { kind: 'shape', shape: 'image', pts: box, src }) }) })
      return
    }
    if (tool === 'barspattern') { // the copy lands just after the copied bars, its first open on their first open
      const c = env.candles(), step = barStep(c), hi = Math.max(pts[0].t, pts[1].t), lo = Math.min(pts[0].t, pts[1].t)
      const first = c.find((k) => k.t >= lo)
      pts = [...pts, { t: timeOfLogical(c, logicalOfTime(c, hi, step) + 1, step), p: first?.o ?? pts[0].p }]
    }
    const id = addDrawing(sym, { kind: 'shape', shape: tool, pts, ...(text ? { text } : {}) })
    draw.set({ ...afterDrawing(), shapeDraft: null, selected: id })
    if (isNote(tool)) openEditor(id, 'text') // like TradingView: a note, callout or card opens for its text at once
  }

  function shapeUp(tool: ShapeTool, down: Pt, pt: Pt, clicks: number) {
    const s = draw.get(), sd = s.shapeDraft?.tool === tool ? s.shapeDraft : null
    const here = lock(anchorAt(pt, magnetNow()), sd?.pts.at(-1) ?? anchorAt(down, magnetNow()))
    if (!here) return
    if (FREEHAND.includes(tool)) { finishShape(tool, sd?.pts ?? null); return }
    if (OPEN.includes(tool)) { // a click adds a point, a double-click ends the path
      if (clicks >= 2) finishShape(tool, sd?.pts ?? null)
      else draw.set({ shapeDraft: { tool, pts: [...(sd?.pts ?? []), here], cursor: null } })
      return
    }
    const n = SHAPE_POINTS[tool]
    if (n === 1) { finishShape(tool, [here]); return }
    const first = sd ? null : anchorAt(down, magnetNow())
    if (!sd && !first) return
    const moved = Math.hypot(pt.x - down.x, pt.y - down.y) > 4
    const pts = sd ? [...sd.pts, here] : moved && n === 2 ? [first!, here] : [first!]
    if (pts.length >= n) finishShape(tool, pts)
    else draw.set({ shapeDraft: { tool, pts, cursor: null } })
  }

  const onMove = (e: MouseEvent) => {
    if (!g) return
    const pt = media(e)
    shift = e.shiftKey
    if (g.kind === 'drag') { applyDrag(g, pt); return }
    const s = draw.get()
    if (isShapeTool(g.tool)) {
      const tool = g.tool
      if (FREEHAND.includes(tool)) { // freehand: a point every few pixels
        const first = anchorAt(g.down, 'off'), here = lock(anchorAt(pt, 'off'), first) // freehand: never snapped to bars, like TradingView's brush
        if (here && Math.hypot(pt.x - lastPt.x, pt.y - lastPt.y) > 3) { draw.set({ shapeDraft: { tool, pts: [...(s.shapeDraft?.pts ?? (first ? [first] : [])), here], cursor: null } }); lastPt = pt }
      } else if (SHAPE_POINTS[tool] >= 2 && Math.hypot(pt.x - g.down.x, pt.y - g.down.y) > 4) { // dragging from the first point
        const first = s.shapeDraft?.pts[0] ?? anchorAt(g.down, magnetNow())
        const pts = s.shapeDraft?.pts ?? (first ? [first] : [])
        if (first) draw.set({ shapeDraft: { tool, pts, cursor: lock(anchorAt(pt, magnetNow()), pts.at(-1)) } })
      }
      return
    }
    if (TWO_POINT.includes(g.tool) && Math.hypot(pt.x - g.down.x, pt.y - g.down.y) > 4) {
      const snap = snapFor(g.tool), a = s.draft?.a ?? anchorAt(g.down, snap)
      if (a) draw.set({ draft: { kind: draftKind(g.tool as TwoPoint), a, b: lock(anchorAt(pt, snap), a) } })
    }
  }

  const end = () => {
    g = null
    window.removeEventListener('mousemove', onMove)
    window.removeEventListener('mouseup', onUp)
  }

  const onUp = (e: MouseEvent) => {
    if (e.button !== 0) return // a right-click mid-gesture is onMenu's
    const gs = g
    end()
    shift = e.shiftKey
    if (!gs || gs.kind === 'drag') return
    const s = draw.get()
    if (s.tool !== gs.tool) return // Esc or another tool was chosen mid-gesture
    const pt = media(e)
    const moved = Math.hypot(pt.x - gs.down.x, pt.y - gs.down.y) > 4
    if (isShapeTool(gs.tool)) { shapeUp(gs.tool, gs.down, pt, e.detail); return }
    if (TWO_POINT.includes(gs.tool)) {
      const tool = gs.tool as TwoPoint
      const snap = snapFor(tool)
      if (s.draft) commit(tool, s.draft.a, lock(anchorAt(pt, snap), s.draft.a))
      else if (moved) { const a = anchorAt(gs.down, snap); if (a) commit(tool, a, lock(anchorAt(pt, snap), a)) }
      else { const a = anchorAt(pt, snap); if (a) draw.set({ draft: { kind: draftKind(tool), a, b: tool === 'range' ? a : null } }) }
      return
    }
    const a = anchorAt(gs.down, magnetNow())
    if (!a) return
    if (gs.tool === 'hline') draw.set({ ...afterDrawing(), selected: addDrawing(env.symbol(), { kind: 'hline', p: a.p }) })
    else if (gs.tool === 'long' || gs.tool === 'short') placePosition(gs.tool, a)
  }

  const begin = (next: Gesture) => {
    g = next
    window.addEventListener('mousemove', onMove)
    window.addEventListener('mouseup', onUp)
  }

  const onDown = (e: MouseEvent) => {
    if (e.button !== 0 || g || !env.series()) return
    const pt = media(e)
    pressed = null
    if (!inPane(pt) || env.picking()) return
    const s = draw.get()
    shift = e.shiftKey
    if (s.tool !== 'cursor') { e.stopPropagation(); e.preventDefault(); lastPt = pt; begin({ kind: 'tool', tool: s.tool, down: pt }); return }
    shift = e.shiftKey
    const found = s.locked ? null : env.prim.hit(pt.x, pt.y) // ⇧ + press on a drawing: a horizontally locked drag
    if (e.shiftKey && !found) { e.stopPropagation(); e.preventDefault(); draw.set({ tool: 'measure', measure: null }); begin({ kind: 'tool', tool: 'measure', down: pt }); return } // ⇧ + click on the chart: measure, like TradingView
    if (!found) { if (!s.locked) pressed = pt; if (s.selected || s.measure) draw.set({ selected: null, measure: null }); return } // the chart pans
    // a copied TradingView position becomes the plan's box, and this press is on that box
    const own = found.id.startsWith(TV_POS) ? env.positions().find((c) => TV_POS + c.id === found.id) : undefined
    if (found.id.startsWith(TV_POS) && !(own && adoptPosition(env.symbol(), own.id, own.pos, fmt))) return
    const hit: Hit = found.id.startsWith(TV_POS) ? { id: POSITION, part: 'body' } : found
    const copy = env.copies().find((d) => d.id === hit.id)
    if (copy) adoptCopy(env.symbol(), copy)
    if (hit.id !== POSITION && findDrawing(hit.id, env.symbol())?.locked) { draw.set({ selected: hit.id, measure: null }); return } // locked: selected, not moved
    const gs = startDrag(hit, pt)
    if (!gs) return
    e.stopPropagation(); e.preventDefault()
    draw.set({ selected: hit.id })
    begin(gs)
  }

  // a right-click (or ⌃-click) drops an unfinished drawing and puts the tool down, like TradingView and Esc
  const onMenu = (e: MouseEvent) => {
    if (draw.get().tool === 'cursor') return
    e.preventDefault()
    if (g?.kind === 'tool') end()
    cancel()
  }

  const onClick = (e: MouseEvent) => {
    const pt = media(e), from = pressed
    pressed = null
    if (!from || Math.hypot(pt.x - from.x, pt.y - from.y) > 4) return
    const id = env.prim.rangeAt(pt.x, pt.y)
    if (id) draw.set({ selected: id })
  }

  // pointer feedback and the rubber band between the first click and the second
  const onHover = (e: MouseEvent) => {
    if (g) return
    if (env.picking()) { el.dataset.hit = ''; onLeave(); return }
    const pt = media(e), s = draw.get()
    shift = e.shiftKey
    if (s.draft && inPane(pt)) { const b = lock(anchorAt(pt, snapFor(s.draft.kind)), s.draft.a); if (b) draw.set({ draft: { ...s.draft, b } }); return }
    if (s.shapeDraft && inPane(pt)) { const b = lock(anchorAt(pt, magnetNow()), s.shapeDraft.pts.at(-1)); if (b) draw.set({ shapeDraft: { ...s.shapeDraft, cursor: b } }); return }
    const hit = s.tool === 'cursor' && !s.locked && inPane(pt) ? env.prim.hit(pt.x, pt.y) : null
    el.dataset.hit = !hit ? '' : hit.part === 'from' || hit.part === 'to' ? 'ew' : hit.part === 'stop' || hit.part === 'target' || hit.part === 'hline' ? 'ns' : 'move'
    // the position box shows its stats and handles while hovered, a candle range its outline
    const hover = hit?.id ?? (s.tool === 'cursor' && !s.locked && inPane(pt) ? env.prim.rangeAt(pt.x, pt.y) : null)
    if (s.hover !== hover) draw.set({ hover })
  }
  const onLeave = () => { if (!g && draw.get().hover) draw.set({ hover: null }) }

  // double-click a drawing (or the position box) to open its settings; a text opens on its Text tab
  const onDouble = (e: MouseEvent) => {
    const pt = media(e), s = draw.get()
    if (s.tool !== 'cursor' || s.locked || !inPane(pt)) return
    const hit = env.prim.hit(pt.x, pt.y)
    if (!hit) return
    if (hit.id.startsWith(RANGE_SEL)) { openRangeSettings(); return }
    const d = drawingsOf(s, env.symbol()).find((x) => x.id === hit.id)
    openEditor(hit.id, d && d.kind === 'shape' && d.shape === 'text' ? 'text' : undefined)
  }

  // ⌘ held flips the magnet (TradingView); mouse events carry the key too, in case a keyup was missed (window switch)
  const onMeta = (e: KeyboardEvent | MouseEvent) => { if (draw.get().cmdMagnet !== e.metaKey) draw.set({ cmdMagnet: e.metaKey }) }
  const offMeta = () => { if (draw.get().cmdMagnet) draw.set({ cmdMagnet: false }) }
  window.addEventListener('keydown', onMeta)
  window.addEventListener('keyup', onMeta)
  window.addEventListener('blur', offMeta)
  el.addEventListener('mousemove', onMeta)
  el.addEventListener('mousedown', onDown, true)
  el.addEventListener('click', onClick)
  el.addEventListener('contextmenu', onMenu)
  el.addEventListener('mousemove', onHover)
  el.addEventListener('mouseleave', onLeave)
  el.addEventListener('dblclick', onDouble)
  return () => {
    el.removeEventListener('dblclick', onDouble)
    window.removeEventListener('keydown', onMeta)
    window.removeEventListener('keyup', onMeta)
    window.removeEventListener('blur', offMeta)
    el.removeEventListener('mousemove', onMeta)
    el.removeEventListener('mousedown', onDown, true)
    el.removeEventListener('click', onClick)
    el.removeEventListener('contextmenu', onMenu)
    el.removeEventListener('mousemove', onHover)
    el.removeEventListener('mouseleave', onLeave)
    window.removeEventListener('mousemove', onMove)
    window.removeEventListener('mouseup', onUp)
  }
}
