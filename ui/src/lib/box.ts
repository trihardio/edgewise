// A floating panel's place and size: moved by its header, resized from any edge or corner. Pure, so it can be tested.
export interface Box { x: number; y: number; w: number; h: number }
export interface Room { w: number; h: number; top: number } // the window, and the lowest edge of the bar on top
export const EDGES = ['n', 'e', 's', 'w', 'ne', 'se', 'sw', 'nw'] as const
export type Edge = (typeof EDGES)[number]

const MIN_W = 340, MIN_H = 320, MARGIN = 8
const clamp = (v: number, lo: number, hi: number) => Math.round(Math.max(lo, Math.min(v, hi)))

/** The box as it can be shown: whole, on screen, under the bar. The kept box is never changed by a small window. */
export function fitBox(b: Box, r: Room): Box {
  const w = clamp(b.w, Math.min(MIN_W, r.w - 2 * MARGIN), r.w - 2 * MARGIN)
  const h = clamp(b.h, Math.min(MIN_H, r.h - r.top - MARGIN), r.h - r.top - MARGIN)
  return { x: clamp(b.x, MARGIN, r.w - w - MARGIN), y: clamp(b.y, r.top, r.h - h - MARGIN), w, h }
}

/** Pull one edge or corner by dx, dy; the opposite edges stay where they are. */
export function pullBox(b: Box, edge: Edge, dx: number, dy: number, r: Room): Box {
  let left = b.x, top = b.y, right = b.x + b.w, bottom = b.y + b.h
  if (edge.includes('w')) left = clamp(left + dx, MARGIN, right - MIN_W)
  if (edge.includes('e')) right = clamp(right + dx, left + MIN_W, Math.max(left + MIN_W, r.w - MARGIN))
  if (edge.includes('n')) top = clamp(top + dy, r.top, bottom - MIN_H)
  if (edge.includes('s')) bottom = clamp(bottom + dy, top + MIN_H, Math.max(top + MIN_H, r.h - MARGIN))
  return { x: left, y: top, w: right - left, h: bottom - top }
}
