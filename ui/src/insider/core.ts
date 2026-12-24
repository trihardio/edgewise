// The neural core's layout maths (NeuralCore.tsx draws with it), kept apart so the tests can import it.

/** How many strings a desk-to-asset link draws: grows with its events, flattens past ~60 so the core stays legible. */
export const strands = (n: number): number => (n <= 0 ? 0 : Math.round(Math.min(60, 3 + 10 * Math.log2(1 + n))))

/** Vertical slot of item i of n, in a box of height h with the given padding. */
export const slot = (i: number, n: number, h: number, pad = 28): number => (n <= 1 ? h / 2 : pad + (i * (h - 2 * pad)) / (n - 1))

/** The same slot as a CSS top, for the labels beside the canvas. */
export const slotCss = (i: number, n: number, pad = 28): string => (n <= 1 ? '50%' : `calc(${pad}px + ${i} * (100% - ${2 * pad}px) / ${n - 1})`)

/** A small deterministic spread, so the same link draws the same fan on every repaint. */
export const jitter = (i: number, k: number) => Math.sin(i * 12.9898 + k * 78.233) * 0.5

/** How far a string leans at a moment, -1 to 1: two slow waves that never line up, so the bundle breathes and does not swing. */
export const sway = (s: number, k: number, link: number) => (Math.sin(s * 0.55 + k * 0.21 + link * 1.7) + Math.sin(s * 0.31 - k * 0.13 + link)) / 2

export function bez(t: number, a: number, b: number, c: number, d: number): number {
  const u = 1 - t
  return u * u * u * a + 3 * u * u * t * b + 3 * u * t * t * c + t * t * t * d
}
