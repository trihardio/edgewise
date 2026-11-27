// Drawing state: trend lines and horizontals per symbol (saved), the position box's place (saved), and what is
// in progress right now (tool, first click, selection, measure; not saved).
// The long/short position IS the trade plan draft in lib/store.ts: this file only remembers where its box sits.
import { getState, setPlan } from '../lib/store'
import { cleanDrawing, cleanStyle, resolveStyle, shownOn, styleKey, type Style, type StyleKey, type Vis } from './drawstyle'
import { createStore, isNum, readJson, writeJson } from './mini'
import { TV_DEFAULTS } from './tvpresets'

export interface Anchor { t: number; p: number } // real bar time (unix s, UTC) and price
export type ShapeTool = 'rect' | 'circle' | 'fib' | 'channel' | 'ray' | 'hray' | 'brush' | 'path' | 'elliott5' | 'elliottabc' | 'text' | 'prange' | 'emoji'
  | 'xabcd' | 'cypher' | 'hs' | 'abcd' | 'tripattern' | 'threedrives' // TradingView's chart patterns
  | 'elliotttri' | 'elliottwxy' | 'elliottwxyxz' // its other Elliott waves (impulse and correction are elliott5, elliottabc)
  | 'cyclic' | 'timecycles' | 'sine' // its cycles
  | 'trendangle' | 'vline' | 'crossline' | 'regression' | 'flatbottom' | 'disjoint' // its lines and channels
  | 'pitchfork' | 'schiff' | 'modschiff' | 'insidepf' // its pitchforks
  | 'fibext' | 'fibchannel' | 'fibtimezone' | 'fibfan' | 'fibtime' | 'fibcircles' | 'fibspiral' | 'fibarcs' | 'fibwedge' | 'pitchfan' // its Fibonacci set
  | 'gannbox' | 'gannfixed' | 'gannsquare' | 'gannfan' // its Gann set
  | 'forecast' | 'barspattern' | 'ghostfeed' | 'sector' // its forecasting
  | 'avwap' | 'frvp' | 'avp' // its volume-based tools
  | 'daterange' | 'dprange' // its measurers (price range is prange)
  | 'highlighter' // its brushes (brush is brush)
  | 'arrowmarker' | 'arrow' | 'arrowup' | 'arrowdown' // its arrows
  | 'rotrect' | 'ellipse' | 'polyline' | 'triangle' | 'arc' | 'curve' | 'doublecurve' // its shapes
  | 'note' | 'pricenote' | 'pin' | 'table' | 'callout' | 'comment' | 'pricelabel' | 'signpost' | 'flagmark' // its text and notes
  | 'image' | 'post' | 'idea' // its content
/** What every drawing may carry: its look (only what differs from the tool's default), text, timeframes, name, lock;
 * `src` is the Image tool's picture, a data URL (drawstyle.ts IMAGE_MAX caps it, it lives in localStorage). */
export interface Extras { style?: Partial<Style>; text?: string; vis?: Vis; name?: string; locked?: boolean; hidden?: boolean; src?: string }
export type Drawing =
  | ({ id: string; kind: 'trend'; a: Anchor; b: Anchor } & Extras)
  | ({ id: string; kind: 'hline'; p: number } & Extras)
  | ({ id: string; kind: 'shape'; shape: ShapeTool; pts: Anchor[] } & Extras) // see shapes.ts
export type NewDrawing = Drawing extends infer D ? (D extends Drawing ? Omit<D, 'id'> : never) : never
export type Tool = 'cursor' | 'trend' | 'hline' | 'long' | 'short' | 'measure' | 'range' | 'infoline' | 'extended' | ShapeTool // info and extended lines are trend lines (TRENDS)
/** TradingView's info line and extended line are trend lines with a preset: stats always shown, or extended both ways. */
export const TRENDS: Partial<Record<Tool, { name: string; style: Partial<Style> }>> = {
  infoline: { name: 'Info line', style: { stats: 'values', statsAlways: true } },
  extended: { name: 'Extended line', style: { extend: 'both' } },
}
/** The fixed-range tool: two clicks pick the candles the volume and delta flow profiles count (prefs.ts ranges). */
export const RANGE_TOOL = 'range' satisfies Tool
export interface Box { t: number; span: number } // left edge time and width in bars
export interface Draft { kind: 'trend' | 'measure' | 'range'; a: Anchor; b: Anchor | null }
export interface ShapeDraft { tool: ShapeTool; pts: Anchor[]; cursor: Anchor | null } // clicks placed so far, and the pointer
export interface TextAsk { id: string | null; anchor: Anchor; value: string } // the text box open for a new or existing text
export type EditTab = 'inputs' | 'style' | 'text' | 'coords' | 'vis'
/** The settings dialog: which drawing (or the position box), the tab, and the drawing as it was, for Cancel. */
export interface Edit { id: string; tab: EditTab; orig: Drawing | null; origPos: Partial<Style> | null; origPlan?: { entry: string; stop: string; targets: string[] } }

export const POSITION = 'position' // the selection id of the plan's box

export interface DrawState {
  drawings: Record<string, Drawing[]> // by symbol
  boxes: Record<string, Box>
  magnet: boolean
  magnetMode: 'weak' | 'strong' // TradingView's two magnets: weak snaps only near a price, strong always
  cmdMagnet: boolean // ⌘ held: the magnet is flipped for as long as it is (not saved)
  stay: boolean // keep the tool after a drawing is placed
  locked: boolean // drawings and the plan box can't be dragged
  tool: Tool
  hidden: boolean
  selected: string | null
  draft: Draft | null // first click placed, second pending
  measure: { a: Anchor; b: Anchor } | null // the finished measurement, until the next click
  shapeDraft: ShapeDraft | null
  textAsk: TextAsk | null
  emoji: string // what the Icons tool stamps
  pos: Partial<Record<'long' | 'short', Partial<Style>>> // the position box's look and inputs (account, risk…)
  edit: Edit | null
}

const KEY = 'terminal.drawings.v1'
function load(): Pick<DrawState, 'drawings' | 'boxes' | 'magnet' | 'magnetMode' | 'stay' | 'locked' | 'pos'> {
  const raw = readJson(KEY) as { v?: number; drawings?: Record<string, unknown[]>; boxes?: Record<string, Box>; magnet?: boolean; magnetMode?: string; stay?: boolean; locked?: boolean; pos?: Record<string, unknown> } | null
  const out = { drawings: {} as Record<string, Drawing[]>, boxes: {} as Record<string, Box>, magnet: false, magnetMode: 'strong' as DrawState['magnetMode'], stay: false, locked: false, pos: {} as DrawState['pos'] }
  if (!raw || raw.v !== 1) return out
  for (const [sym, list] of Object.entries(raw.drawings ?? {})) {
    if (!Array.isArray(list)) continue
    out.drawings[sym] = list.flatMap((d) => cleanDrawing(d) ?? [])
  }
  for (const [sym, b] of Object.entries(raw.boxes ?? {})) if (b && isNum(b.t) && isNum(b.span) && b.span >= 1) out.boxes[sym] = b
  for (const side of ['long', 'short'] as const) { const st = cleanStyle(raw.pos?.[side]); if (st) out.pos[side] = st }
  out.magnet = raw.magnet === true
  out.magnetMode = raw.magnetMode === 'weak' ? 'weak' : 'strong'
  out.stay = raw.stay === true
  out.locked = raw.locked === true
  return out
}

export const draw = createStore<DrawState>(
  { ...load(), cmdMagnet: false, tool: 'cursor', hidden: false, selected: null, draft: null, measure: null, shapeDraft: null, textAsk: null, emoji: '🙂', edit: null },
  (s) => writeJson(KEY, { v: 1, drawings: s.drawings, boxes: s.boxes, magnet: s.magnet, magnetMode: s.magnetMode, stay: s.stay, locked: s.locked, pos: s.pos }),
)

// ── style ────────────────────────────────────────────────────────────────────

export { styleKey }
/** The look a drawing is painted with: the tool's default (Rassam's TradingView), then this drawing's own changes. */
export const styleOf = (d: Drawing): Style => resolveStyle(TV_DEFAULTS, d)
export const posStyle = (side: 'long' | 'short'): Style => ({ ...TV_DEFAULTS[side], ...draw.get().pos[side] })
export const setPosStyle = (side: 'long' | 'short', patch: Partial<Style>) => draw.set({ pos: { ...draw.get().pos, [side]: { ...draw.get().pos[side], ...patch } } })
/** Shown right now: not hidden one by one, and on this timeframe. */
export const isShown = (d: Drawing, tf = getState().tf) => !d.hidden && shownOn(d.vis, tf)
export const findDrawing = (id: string | null, sym = symbol()) => (id ? drawingsOf(draw.get(), sym).find((d) => d.id === id) ?? null : null)
export function setStyle(id: string, patch: Partial<Style>) {
  const d = findDrawing(id)
  if (d) updateDrawing(symbol(), id, { style: { ...d.style, ...patch } })
}

const symbol = () => getState().symbol
const newId = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7)

export const drawingsOf = (s: DrawState, sym: string): Drawing[] => s.drawings[sym] ?? []

export function addDrawing(sym: string, d: NewDrawing): string {
  const id = newId()
  draw.set({ drawings: { ...draw.get().drawings, [sym]: [...drawingsOf(draw.get(), sym), { ...d, id } as Drawing] } })
  return id
}

export function updateDrawing(sym: string, id: string, patch: Partial<Drawing>) {
  draw.set({ drawings: { ...draw.get().drawings, [sym]: drawingsOf(draw.get(), sym).map((d) => (d.id === id ? ({ ...d, ...patch } as Drawing) : d)) } })
}

export function setBox(sym: string, box: Box) { draw.set({ boxes: { ...draw.get().boxes, [sym]: box } }) }

export function setTool(tool: Tool) {
  // picking a tool drops anything half-drawn (the measurement too) and shows hidden drawings, like TradingView
  draw.set({ tool, draft: null, measure: null, shapeDraft: null, selected: null, ...(tool === 'cursor' ? {} : { hidden: false }) })
}

/** Esc: first the tool and the half-drawn line, then the selection. */
export function cancel() {
  const s = draw.get()
  draw.set(s.tool !== 'cursor' || s.draft || s.measure || s.shapeDraft ? { tool: 'cursor', draft: null, measure: null, shapeDraft: null } : { selected: null })
}

export const toggleMagnet = () => draw.set({ magnet: !draw.get().magnet })
/** Pick weak or strong; picking one turns the magnet on, like TradingView. */
export const setMagnetMode = (magnetMode: DrawState['magnetMode']) => draw.set({ magnetMode, magnet: true })
/** The snap in force now: the magnet setting, flipped while ⌘ is held. */
export const magnetNow = (): 'off' | DrawState['magnetMode'] => { const s = draw.get(); return s.magnet !== s.cmdMagnet ? s.magnetMode : 'off' }
export const toggleStay = () => draw.set({ stay: !draw.get().stay })
export const toggleLocked = () => draw.set({ locked: !draw.get().locked, selected: null })
/** What a finished drawing does to the tool: back to the cursor, unless "stay in drawing mode" is on. */
export const afterDrawing = (): Partial<DrawState> => (draw.get().stay ? {} : { tool: 'cursor' })
/** Hide or show all drawings. Showing them also brings back the ones hidden one by one (the bar's "Hide"). */
// ── undo / redo (⌘Z, ⌘⇧Z): snapshots of every symbol's drawings ──────────────────────────────────────────────────────
// A change within 500 ms of the last one joins its step, so a drag or a live preview in the settings dialog undoes in one go.
const UNDO_DEPTH = 100
type Step = { snap: DrawState['drawings']; at: number } // `at`: when it went on the stack, to order it against symbol changes
const undoStack: Step[] = [], redoStack: Step[] = []
let lastChange = 0, replaying = false, seen = draw.get().drawings
draw.subscribe(() => {
  const cur = draw.get().drawings
  if (cur === seen) return
  if (!replaying) {
    const now = Date.now()
    if (now - lastChange > 500) { undoStack.push({ snap: seen, at: now }); if (undoStack.length > UNDO_DEPTH) undoStack.shift() }
    lastChange = now
    redoStack.length = 0
  }
  seen = cur
})
function replay(from: Step[], to: Step[]): boolean {
  const step = from.pop()
  if (!step) return false
  to.push({ snap: draw.get().drawings, at: Date.now() })
  replaying = true
  draw.set({ drawings: step.snap, selected: null, draft: null, shapeDraft: null })
  replaying = false
  lastChange = 0 // the next edit starts a new step
  return true
}
/** Undo the last drawing change (any symbol). False when there is nothing to undo. */
export const undo = () => replay(undoStack, redoStack)
/** Redo what undo took back. False when there is nothing to redo. */
export const redo = () => replay(redoStack, undoStack)
/** When the newest undo / redo step was made (0 = none), so ⌘Z can pick the newer of a drawing edit and a symbol change. */
export const undoAt = () => undoStack.at(-1)?.at ?? 0
export const redoAt = () => redoStack.at(-1)?.at ?? 0

export function toggleHidden() {
  const s = draw.get(), sym = symbol()
  if (!s.hidden) { draw.set({ hidden: true }); return }
  const list = drawingsOf(s, sym)
  draw.set({ hidden: false, ...(list.some((d) => d.hidden) ? { drawings: { ...s.drawings, [sym]: list.map(({ hidden: _h, ...d }) => d as Drawing) } } : {}) })
}

// ── one drawing: the floating bar and the settings dialog ───────────────────

const listOf = () => drawingsOf(draw.get(), symbol())
const setList = (list: Drawing[]) => draw.set({ drawings: { ...draw.get().drawings, [symbol()]: list } })

export function cloneDrawing(id: string) {
  const d = findDrawing(id)
  if (!d) return
  const { id: _old, ...rest } = d
  draw.set({ selected: addDrawing(symbol(), { ...rest, locked: undefined } as NewDrawing) })
}
/** Bring to front (painted last, picked first) or send to back. */
export function reorder(id: string, front: boolean) {
  const list = listOf(), d = list.find((x) => x.id === id)
  if (!d) return
  const rest = list.filter((x) => x.id !== id)
  setList(front ? [...rest, d] : [d, ...rest])
}
export function hideDrawing(id: string) { updateDrawing(symbol(), id, { hidden: true }); draw.set({ selected: null }) }
export function toggleDrawingLock(id: string) { const d = findDrawing(id); if (d) updateDrawing(symbol(), id, { locked: d.locked ? undefined : true }) }
export function removeDrawing(id: string) { setList(listOf().filter((d) => d.id !== id)); draw.set({ selected: null }) }

/** Open the settings dialog; the drawing (or plan and box look) as it is now is kept for Cancel. */
export function openEditor(id: string, tab?: EditTab) {
  if (id === POSITION) {
    const plan = getState().plans[symbol()]
    const side = plan?.side ?? 'long'
    draw.set({ selected: id, edit: { id, tab: tab ?? 'inputs', orig: null, origPos: draw.get().pos[side] ?? {}, origPlan: plan ? { entry: plan.entry, stop: plan.stop, targets: plan.targets } : undefined } })
    return
  }
  const d = findDrawing(id)
  if (!d) return
  const k = styleKey(d)
  draw.set({ selected: id, edit: { id, tab: tab ?? (k === 'text' ? 'text' : k === 'emoji' ? 'coords' : 'style'), orig: d, origPos: null } })
}
/** Ok keeps what the dialog changed; Cancel puts the drawing back as it was when the dialog opened. */
export function closeEditor(keep: boolean) {
  const e = draw.get().edit
  if (!e) return
  draw.set({ edit: null })
  if (keep) return
  if (e.orig) { const orig = e.orig; setList(listOf().map((d) => (d.id === orig.id ? orig : d))) }
  if (e.id === POSITION) {
    const side = getState().plans[symbol()]?.side ?? 'long'
    draw.set({ pos: { ...draw.get().pos, [side]: e.origPos ?? {} } })
    if (e.origPlan) setPlan(symbol(), e.origPlan)
  }
}

// ── templates: Rassam's TradingView ones (tvpresets.ts) and the ones saved here ──

export interface SavedTemplate { style: Partial<Style>; text?: string }
const TPL_KEY = 'terminal.drawtemplates.v1'
function loadTemplates(): Partial<Record<StyleKey, Record<string, SavedTemplate>>> {
  const raw = readJson(TPL_KEY) as Record<string, Record<string, { style?: unknown; text?: unknown }>> | null
  const out: Partial<Record<StyleKey, Record<string, SavedTemplate>>> = {}
  if (!raw || typeof raw !== 'object') return out
  for (const [k, list] of Object.entries(raw)) {
    if (!(k in TV_DEFAULTS) || !list || typeof list !== 'object') continue
    const ok: Record<string, SavedTemplate> = {}
    for (const [name, t] of Object.entries(list)) {
      const style = cleanStyle(t?.style)
      if (style && name.trim()) ok[name] = { style, ...(typeof t.text === 'string' && t.text ? { text: t.text } : {}) }
    }
    if (Object.keys(ok).length) out[k as StyleKey] = ok
  }
  return out
}
export const templates = createStore(loadTemplates(), (s) => writeJson(TPL_KEY, s))
export function saveTemplate(key: StyleKey, name: string, t: SavedTemplate) {
  templates.set({ [key]: { ...templates.get()[key], [name.trim()]: t } })
}
export function deleteTemplate(key: StyleKey, name: string) {
  const { [name]: _gone, ...rest } = templates.get()[key] ?? {}
  templates.set({ [key]: rest })
}

/** Lines, horizontals and the measurement. The plan is left alone unless `withPlan`. Returns how many drawings went. */
export function clearDrawings(withPlan: boolean): number {
  const sym = symbol()
  const n = drawingsOf(draw.get(), sym).length
  const { [sym]: _gone, ...rest } = draw.get().drawings
  draw.set({ drawings: rest, draft: null, measure: null, shapeDraft: null, selected: null })
  if (withPlan) clearPlanLevels(sym)
  return n
}

export function clearPlanLevels(sym: string) {
  setPlan(sym, { entry: '', stop: '', targets: [''] })
  const { [sym]: _gone, ...boxes } = draw.get().boxes
  draw.set({ boxes })
}

/** Delete: the selected line, or the plan's levels when the box is selected. */
export function deleteSelected(): string | null {
  const s = draw.get(), sym = symbol()
  if (!s.selected) return null
  if (s.selected === POSITION) { clearPlanLevels(sym); draw.set({ selected: null }); return 'Plan levels cleared' }
  draw.set({ drawings: { ...s.drawings, [sym]: drawingsOf(s, sym).filter((d) => d.id !== s.selected) }, selected: null })
  return 'Drawing removed'
}

/** Symbol changed: nothing half-drawn or selected carries over. */
export const resetTransient = () => draw.set({ draft: null, measure: null, shapeDraft: null, textAsk: null, selected: null, tool: 'cursor' })
