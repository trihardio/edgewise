// Startup splash timeline: `Lemma_`, then the underscore becomes a beam that crosses an ASCII prism and splits into
// three rays. A fixed character grid; every glyph has its own on/off time in ms, so a frame depends only on elapsed time.
export const COLS = 26
export const ROWS = 11
export const FADE_AT = 800 // the whole splash fades from here
export const DURATION = 900

export const INK = {
  ivory: '#FFF1EB', // wordmark, beam, middle ray, exit point
  rose: '#F3A2AD', // upper ray
  coral: '#FF5C6C', // lower ray
  edge: '#958B89', // prism outline: ivory at 55% on the ground, so the beam stays the brightest thing
  slate: '#737A87', // sparse interior texture
} as const

export type Glyph = {
  row: number; col: number; ch: string; ink: keyof typeof INK
  on: number; off: number
  rin: number; rout: number // fade-in and fade-out ramps in ms; 0 is a hard switch
  glow?: boolean
}

const BEAM = 5 // the middle row: wordmark, beam and middle ray all sit on it
const WORD = 'Lemma_'
const WORD_COL = (COLS - WORD.length) / 2 // 10: the line is centred on the grid
const CURSOR = WORD_COL + WORD.length - 1 // 15: the underscore
const TOP = 2 // prism rows 2..8: at row TOP+k the faces are '/' at col 10-k and '\' at col 11+k
const ENTRY = 7 // left face on the beam row
const EXIT = 14 // right face on the beam row, where the rays start

function build(): Glyph[] {
  const out: Glyph[] = []
  const put = (row: number, col: number, ch: string, ink: Glyph['ink'], on: number, more: Partial<Glyph> = {}) =>
    out.push({ row, col, ch, ink, on, off: Infinity, rin: 30, rout: 0, ...more })

  // 0-180: the word alone. 180-212: the letters fade while the underscore holds.
  for (let i = 0; i < WORD.length - 1; i++) put(BEAM, WORD_COL + i, WORD[i], 'ivory', 0, { off: 212, rin: 0, rout: 32 })
  put(BEAM, CURSOR, '_', 'ivory', 0, { off: 215, rin: 0 })

  // 215-280: the underscore turns into '=', the line stretches left, then its right end follows it.
  // Columns 0-6 stay lit as the incoming beam.
  for (let c = 0; c <= CURSOR; c++) {
    put(BEAM, c, '=', 'ivory', 215 + ((CURSOR - c) / CURSOR) * 50, { off: c < ENTRY ? Infinity : 232 + ((CURSOR - c) / 9) * 48, rin: 8 })
  }

  // 280-360: the outline, from the beam row outwards, then the base from both corners to the middle.
  for (let k = 0; k <= 6; k++) {
    const on = 280 + Math.abs(k - 3) * 18
    put(TOP + k, 10 - k, '/', 'edge', on)
    put(TOP + k, 11 + k, '\\', 'edge', on, TOP + k === BEAM ? { off: 425 } : {})
  }
  for (let c = 5; c <= 16; c++) put(TOP + 6, c, '=', 'edge', 334 + Math.min(c - 5, 16 - c) * 4)

  // 360-400: a little interior texture.
  const dots: [number, number, string][] = [
    [3, 11, '.'], [4, 9, ':'], [4, 12, '.'], [6, 8, '.'], [6, 11, ':'], [6, 13, '.'], [7, 7, ':'], [7, 10, '.'], [7, 12, '.'], [7, 14, ':'],
  ]
  dots.forEach(([row, col, ch], i) => put(row, col, ch, 'slate', 360 + i * 4))

  // 340-415: the beam crosses the prism. 425: it reaches the right face, the one bright point.
  for (let c = ENTRY + 1; c < EXIT; c++) put(BEAM, c, '=', 'ivory', 340 + ((c - ENTRY - 1) / 5) * 75, { rin: 12 })
  put(BEAM, EXIT, '+', 'ivory', 425, { off: 455, rin: 0, glow: true })
  put(BEAM, EXIT, '*', 'ivory', 455, { rin: 0, glow: true })

  // 430-610: three rays from the exit point, one after another, each growing to its tip over 110 ms.
  // The angled rays step two columns per row, which keeps the lower one clear of the prism's right face.
  const ray = (start: number, ink: Glyph['ink'], cells: [number, number, string][]) =>
    cells.forEach(([row, col, ch], i) => put(row, col, ch, ink, start + (i / (cells.length - 1)) * 110, { rin: 16 }))
  const level: [number, number, string][] = []
  for (let c = EXIT + 1; c <= 22; c++) level.push([BEAM, c, '='])
  level.push([BEAM, 24, '.'])
  const slope = (dir: 1 | -1, ch: string): [number, number, string][] =>
    [1, 2, 3, 4, 5].map((n) => [BEAM + dir * n, EXIT + 1 + n * 2, n === 5 ? '.' : ch])
  ray(430, 'ivory', level)
  ray(465, 'rose', slope(-1, '/'))
  ray(500, 'coral', slope(1, '\\'))
  return out
}

export const GLYPHS = build()

/** Opacity of one glyph at `t` ms, 0 when it is not on screen. */
export function alphaAt(g: Glyph, t: number): number {
  if (t < g.on || t >= g.off) return 0
  const a = g.rin ? Math.min(1, (t - g.on) / g.rin) : 1
  return g.rout ? a * Math.min(1, (g.off - t) / g.rout) : a
}

/** The same opacity curve as keyframes over the whole run, for `element.animate` (Splash.tsx). */
export function keyframes(g: Glyph): { opacity: number; offset: number }[] {
  const at = (ms: number, opacity: number) => ({ opacity, offset: ms / DURATION })
  const k = g.on > 0 ? [at(0, 0), at(g.on, 0), at(g.on + g.rin, 1)] : [at(0, 1)]
  if (g.off < DURATION) k.push(at(g.off - g.rout, 1), at(g.off, 0))
  k.push(at(DURATION, g.off < DURATION ? 0 : 1))
  return k
}

/** The frame at `t` ms as text rows, for tests and for reading the picture in a terminal. */
export function frameText(t: number): string[] {
  const rows = Array.from({ length: ROWS }, () => new Array<string>(COLS).fill(' '))
  for (const g of GLYPHS) if (alphaAt(g, t) > 0) rows[g.row][g.col] = g.ch
  return rows.map((r) => r.join(''))
}
