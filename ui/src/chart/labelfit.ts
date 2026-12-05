// Where a chart label goes so it stays on what it names. No imports: the Node test runner loads it as is.

/** x for a label `w` px wide so it stays on the visible part of its box or line [L, R] (pane 0..W). While enough of the
 * box shows, the text slides along it instead of being cut at the pane edge (SMC's "Discount" read "ount", an extended
 * FVG box "VG"); once too little shows, x is left alone and the text scrolls off with its box. */
export function fitX(x: number, align: CanvasTextAlign, w: number, L: number, R: number, W: number, pad = 4): number {
  const lo = Math.max(L, 0) + pad, hi = Math.min(R, W) - pad
  if (hi - lo < w) return x
  const left = align === 'center' ? x - w / 2 : align === 'right' || align === 'end' ? x - w : x
  return left < lo ? x + (lo - left) : left + w > hi ? x - (left + w - hi) : x
}
