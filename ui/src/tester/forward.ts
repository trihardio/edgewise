// Where the forward-test brief's marks go, in percent. Kept apart from ForwardBrief.tsx so node can test it.

/** Bars around a shared zero line: each bar's top and height, and the zero line's own position from the top. */
export function barLayout(rs: (number | null)[]): { zero: number; bars: ({ top: number; height: number; down: boolean } | null)[] } {
  const up = Math.max(0, ...rs.map((r) => r ?? 0)), dn = Math.max(0, ...rs.map((r) => -(r ?? 0)))
  const span = up + dn || 1
  const zero = (100 * up) / span
  return {
    zero,
    bars: rs.map((r) => {
      if (r === null) return null
      const height = (100 * Math.abs(r)) / span
      return { top: r >= 0 ? zero - height : zero, height, down: r < 0 }
    }),
  }
}

/** The R range a trade's strip covers: every mark fits, with a little room so none sits on the edge. */
export function stripRange(marks: (number | null)[]): [number, number] {
  const known = marks.filter((m): m is number => m !== null && Number.isFinite(m))
  const lo = Math.min(-1, ...known), hi = Math.max(1, ...known)
  const pad = (hi - lo) * 0.04
  return [lo - pad, hi + pad]
}

export const stripAt = ([lo, hi]: [number, number], r: number) => (100 * (r - lo)) / (hi - lo)
