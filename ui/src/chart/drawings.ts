// Drawing state: trend lines and horizontals per symbol (saved), the position box's place (saved), and what is
// in progress right now (tool, first click, selection, measure; not saved).
// The long/short position IS the trade plan draft in lib/store.ts: this file only remembers where its box sits.
import { getState, setPlan } from '../lib/store'
import { createStore, isNum, readJson, writeJson } from './mini'

export interface Anchor { t: number; p: number } // real bar time (unix s, UTC) and price
export type ShapeTool = 'rect' | 'circle' | 'fib' | 'channel' | 'ray' | 'hray' | 'brush' | 'path' | 'elliott5' | 'elliottabc' | 'text' | 'prange' | 'emoji'
export type Drawing =
  | { id: string; kind: 'trend'; a: Anchor; b: Anchor }
  | { id: string; kind: 'hline'; p: number }
  | { id: string; kind: 'shape'; shape: ShapeTool; pts: Anchor[]; text?: string } // see shapes.ts
export type NewDrawing = Drawing extends infer D ? (D extends Drawing ? Omit<D, 'id'> : never) : never
export type Tool = 'cursor' | 'trend' | 'hline' | 'long' | 'short' | 'measure' | ShapeTool
export interface Box { t: number; span: number } // left edge time and width in bars
export interface Draft { kind: 'trend' | 'measure'; a: Anchor; b: Anchor | null }
export interface ShapeDraft { tool: ShapeTool; pts: Anchor[]; cursor: Anchor | null } // clicks placed so far, and the pointer
export interface TextAsk { id: string | null; anchor: Anchor; value: string } // the text box open for a new or existing text

export const POSITION = 'position' // the selection id of the plan's box

export interface DrawState {
  drawings: Record<string, Drawing[]> // by symbol
  boxes: Record<string, Box>
  magnet: boolean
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
}

const KEY = 'terminal.drawings.v1'
const isAnchor = (a: unknown): a is Anchor => !!a && isNum((a as Anchor).t) && isNum((a as Anchor).p)

function load(): Pick<DrawState, 'drawings' | 'boxes' | 'magnet' | 'stay' | 'locked'> {
  const raw = readJson(KEY) as { v?: number; drawings?: Record<string, unknown[]>; boxes?: Record<string, Box>; magnet?: boolean; stay?: boolean; locked?: boolean } | null
  const out = { drawings: {} as Record<string, Drawing[]>, boxes: {} as Record<string, Box>, magnet: false, stay: false, locked: false }
  if (!raw || raw.v !== 1) return out
  for (const [sym, list] of Object.entries(raw.drawings ?? {})) {
    if (!Array.isArray(list)) continue
    out.drawings[sym] = list.flatMap((d): Drawing[] => {
      const x = d as Drawing
      if (typeof x?.id !== 'string') return []
      if (x.kind === 'trend' && isAnchor(x.a) && isAnchor(x.b)) return [x]
      if (x.kind === 'hline' && isNum(x.p)) return [x]
      if (x.kind === 'shape' && typeof x.shape === 'string' && Array.isArray(x.pts) && x.pts.length > 0 && x.pts.every(isAnchor)) return [x]
      return []
    })
  }
  for (const [sym, b] of Object.entries(raw.boxes ?? {})) if (b && isNum(b.t) && isNum(b.span) && b.span >= 1) out.boxes[sym] = b
  out.magnet = raw.magnet === true
  out.stay = raw.stay === true
  out.locked = raw.locked === true
  return out
}

export const draw = createStore<DrawState>(
  { ...load(), tool: 'cursor', hidden: false, selected: null, draft: null, measure: null, shapeDraft: null, textAsk: null, emoji: '🙂' },
  (s) => writeJson(KEY, { v: 1, drawings: s.drawings, boxes: s.boxes, magnet: s.magnet, stay: s.stay, locked: s.locked }),
)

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
export const toggleStay = () => draw.set({ stay: !draw.get().stay })
export const toggleLocked = () => draw.set({ locked: !draw.get().locked, selected: null })
/** What a finished drawing does to the tool: back to the cursor, unless "stay in drawing mode" is on. */
export const afterDrawing = (): Partial<DrawState> => (draw.get().stay ? {} : { tool: 'cursor' })
export const toggleHidden = () => draw.set({ hidden: !draw.get().hidden })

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
