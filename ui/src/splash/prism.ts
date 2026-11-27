// Startup splash scene: `Lemma_` is typed, the cursor flies off to become a beam of light, and the beam crosses a
// turning glass prism and opens into a spectrum. Everything is one grid of characters, and a frame depends only on the
// elapsed time, so the worker (splash.worker.ts) can draw it at any frame rate and the tests can read it as text.
// The prism, the camera move and the lighting come from the baked study in ui/assets/splash/render_prism.py: its
// 128x42 field is sampled here on a finer grid, in the same coordinates, which is why its numbers appear unchanged.
export const COLS = 150
export const ROWS = 49
export const CELL = 0.62 // cell width / cell height, the Desk's mono proportion
export const ART_START = 420 // the word is typed by now; the cursor leaves and the prism film starts
export const ART_MS = 2100
export const FADE_AT = 2600 // the whole splash fades to the app from here
export const DURATION = 2800
export const BACKGROUND = '#09090f'
export const RAMP = ' .,:;-~=+!*ox%&#@' // glyphs by brightness
export const WORD = 'Lemma'
export const MID = (ROWS - 1) / 2 // the word's row, the middle of the grid
export const WORD_COL = (COLS - WORD.length - 1) / 2 // `Lemma_` is centred: 72 columns on each side
export const CURSOR_COL = WORD_COL + WORD.length
const TYPE_AT = 40, TYPE_MS = 50, SETTLE_MS = 90 // letter i shows at TYPE_AT + i * TYPE_MS and flickers for SETTLE_MS
const IVORY = [255, 241, 235]
const SPECTRUM = [[255, 63, 87], [255, 139, 57], [255, 213, 97], [117, 229, 144], [70, 204, 230], [103, 134, 255], [166, 106, 255]]

type V3 = [number, number, number]
type P2 = [number, number]
const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
const unit = (a: V3): V3 => { const n = Math.hypot(a[0], a[1], a[2]); return [a[0] / n, a[1] / n, a[2] / n] }
const clamp = (x: number) => (x < 0 ? 0 : x > 1 ? 1 : x)
const smooth = (x: number) => { const t = clamp(x); return t * t * (3 - 2 * t) }
/** A repeatable pseudo-random number in [0, 1) from up to three integers. */
function hash(a: number, b = 0, c = 0): number {
  let h = (Math.imul(a | 0, 374761393) + Math.imul(b | 0, 668265263) + Math.imul(c | 0, 1442695041)) | 0
  h = Math.imul(h ^ (h >>> 13), 1274126177)
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296
}
/** Smooth 1D noise in [0, 1]. */
function noise(x: number): number {
  const i = Math.floor(x), f = x - i
  return hash(i, 7) + (hash(i + 1, 7) - hash(i, 7)) * f * f * (3 - 2 * f)
}

// A triangular glass billet, extruded along z, with two bevel rings at each polished end.
const SECTION = [[-1.62, -1.10], [1.62, -1.10], [0, 1.65]]
const RINGS = [[-0.90, 0.91], [-0.76, 1], [0.76, 1], [0.90, 0.91]]
const VERTS: V3[] = RINGS.flatMap(([z, s]) => SECTION.map(([x, y]): V3 => [x * s, y * s, z]))
const FACES: number[][] = [[0, 1, 2], [9, 10, 11]]
for (let ring = 0; ring < 3; ring++) for (let i = 0; i < 3; i++) {
  const a = ring * 3 + i, b = ring * 3 + ((i + 1) % 3)
  FACES.push([a, b, b + 3, a + 3])
}
const CENTERS: V3[] = FACES.map((f) => [0, 1, 2].map((k) => f.reduce((s, i) => s + VERTS[i][k], 0) / f.length) as V3)
const NORMALS: V3[] = FACES.map((f, i) => {
  const n = unit(cross(sub(VERTS[f[1]], VERTS[f[0]]), sub(VERTS[f[2]], VERTS[f[0]])))
  return dot(n, CENTERS[i]) < 0 ? [-n[0], -n[1], -n[2]] : n // outward
})
const KEY_LIGHT = unit([-0.55, 0.83, 0.52])
// The beam lies in the prism's middle plane: it climbs to the left face, crosses the glass, and leaves the right face.
const onFace = (y: number, side: -1 | 1): V3 => [(side * 1.62 * (1.65 - y)) / 2.75, y, 0]
const SOURCE: V3 = [-6.2, -0.72, 0], ENTRY = onFace(0.10, -1), EXIT = onFace(0.24, 1)

// The study's 128x42 coordinates of each column and row centre.
const U = Float32Array.from({ length: COLS }, (_, c) => ((c + 0.5) * 128) / COLS)
const V = Float32Array.from({ length: ROWS }, (_, r) => ((r + 0.5) * 42) / ROWS)
const acc = new Float32Array(COLS * ROWS * 3) // light per cell, 0-255 and above, before it becomes a glyph

function camera(yaw: number, pitch: number, distance: number, roll: number) {
  const a = (yaw * Math.PI) / 180, b = (pitch * Math.PI) / 180, k = (roll * Math.PI) / 180
  const eye: V3 = [distance * Math.sin(a) * Math.cos(b), distance * Math.sin(b), distance * Math.cos(a) * Math.cos(b)]
  const forward = unit([-eye[0], -eye[1], -eye[2]])
  const r0 = unit(cross(forward, [0, 1, 0])), u0 = cross(r0, forward)
  const right = r0.map((x, i) => x * Math.cos(k) + u0[i] * Math.sin(k)) as V3
  const up = u0.map((x, i) => x * Math.cos(k) - r0[i] * Math.sin(k)) as V3
  const project = (p: V3): P2 => {
    const d = sub(p, eye), scale = 79 / dot(d, forward)
    return [49 + scale * dot(d, right), 22 - scale * (7 / 11) * dot(d, up)]
  }
  return { eye, project }
}
type Camera = ReturnType<typeof camera>

function glass(cam: Camera, t: number) {
  const pts = VERTS.map(cam.project)
  const far = (i: number) => Math.hypot(...sub(CENTERS[i], cam.eye))
  // Painter's order with the back faces included: they tint the glass seen through the front.
  for (const fi of FACES.map((_, i) => i).sort((i, j) => far(j) - far(i))) {
    const n = NORMALS[fi], poly = FACES[fi].map((i) => pts[i]), m = poly.length
    const facing = dot(n, unit(sub(cam.eye, CENTERS[fi])))
    const diffuse = Math.max(0, dot(n, KEY_LIGHT)), side = 1 - Math.abs(facing)
    const cap = Math.abs(n[2]) > 0.9 // the triangular ends stay smoked, the long facets catch the light
    const tr = (cap ? 22 : 38) + diffuse * 95, tg = (cap ? 48 : 77) + diffuse * 103, tb = (cap ? 73 : 100) + diffuse * 101
    const keep = cap ? 0.34 : 0.24, add = cap ? 0.68 : 0.95
    const us = poly.map((p) => p[0]), vs = poly.map((p) => p[1])
    const c0 = Math.max(0, Math.floor((Math.min(...us) * COLS) / 128 - 0.5)), c1 = Math.min(COLS - 1, Math.ceil((Math.max(...us) * COLS) / 128))
    const r0 = Math.max(0, Math.floor((Math.min(...vs) * ROWS) / 42 - 0.5)), r1 = Math.min(ROWS - 1, Math.ceil((Math.max(...vs) * ROWS) / 42))
    for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) {
      const u = U[c], v = V[r]
      let lo = Infinity, hi = -Infinity, edge = Infinity
      for (let k = 0; k < m; k++) {
        const p = poly[k], q = poly[(k + 1) % m], sx = q[0] - p[0], sy = q[1] - p[1], gx = u - p[0], gy = v - p[1]
        const cr = gy * sx - gx * sy
        if (cr < lo) lo = cr
        if (cr > hi) hi = cr
        const along = clamp((gx * sx + gy * sy) / Math.max(sx * sx + sy * sy, 1e-8))
        const d = Math.hypot(gx - along * sx, gy - along * sy)
        if (d < edge) edge = d
      }
      if (lo < 0 && hi > 0) continue // outside this face
      // A broad studio reflection that slides across the glass, and a narrow glint along every edge.
      const strip = Math.exp(-((((u - 0.5) * 0.70 + (v - 0.5) - 41 - 25 * t - facing * 13) / 5.8) ** 2))
      const rim = Math.exp(-((edge / 0.65) ** 2)), i = (r * COLS + c) * 3
      acc[i] = acc[i] * keep + (tr + strip * 100 + side * 30) * add + rim * 87
      acc[i + 1] = acc[i + 1] * keep + (tg + strip * 122 + side * 22) * add + rim * 112
      acc[i + 2] = acc[i + 2] * keep + (tb + strip * 134 + side * 40) * add + rim * 130
    }
  }
}

/** Adds a soft line of light from a to b. `flare` widens it along its length (the spectrum bands). */
function light(a: P2, b: P2, color: number[], reveal: number, width: number, flare = 0, band = 0, t = 0) {
  const dx = b[0] - a[0], dy = b[1] - a[1], len2 = Math.max(dx * dx + dy * dy, 1e-8), len = Math.sqrt(len2)
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
    const gx = U[c] - a[0], gy = V[r] - a[1], raw = (gx * dx + gy * dy) / len2
    if (flare && raw > 1) continue
    const along = clamp(raw), px = gx - along * dx, py = gy - along * dy, radius = width + flare * along
    const q = (px * px + py * py) / (radius * radius)
    if (q > 6) continue
    let k = Math.exp(-1.45 * q) * clamp((reveal - along) * 22)
    if (k <= 0) continue
    if (flare) {
      // Each band ends in streaks of uneven length, and a second pulse of light runs down it once it has opened.
      const across = (gx * dy - gy * dx) / len
      k *= 1 - smooth((along - 0.52 - 0.26 * noise(across * 0.8 + band * 17.3)) / 0.24)
      k *= 1 + 0.58 * Math.exp(-(((along - (t - 0.70) * 4.6) / 0.12) ** 2))
    }
    const i = (r * COLS + c) * 3
    acc[i] += k * color[0]; acc[i + 1] += k * color[1]; acc[i + 2] += k * color[2]
  }
}

/** Fills `acc` with the prism film at t in [0, 1]. Returns how far the glass has appeared, 0-1. */
function scene(t: number, ms: number): number {
  acc.fill(0)
  // Rise over the incoming beam, bank past the exit facet, then ease back to the wide fan.
  const orbit = smooth(t / 0.70), settle = smooth((t - 0.68) / 0.32), crest = Math.sin(Math.PI * orbit)
  const cam = camera(62 - 94 * orbit + 15 * settle, 11 + 15 * crest - 6 * orbit + 2 * settle, 7.0 - 1.55 * orbit + 0.24 * settle, -7 * crest + 2.5 * Math.sin(Math.PI * settle))
  glass(cam, t)
  const appear = smooth((t - 0.055) / 0.33)
  for (let i = 0; i < acc.length; i++) acc[i] *= appear

  const source = cam.project(SOURCE), entry = cam.project(ENTRY), exit = cam.project(EXIT)
  light(source, entry, [255, 232, 221], smooth(t / 0.31), 0.95)
  light(entry, exit, [235, 196, 180], smooth((t - 0.27) / 0.17), 0.50)
  // The fan turns with the glass. Its bands stay joined at the exit and spread from red (up) to violet (down).
  const spread = 0.28 + 0.72 * smooth((t - 0.43) / 0.34)
  SPECTRUM.forEach((color, i) => {
    const end = cam.project([10, EXIT[1] + (0.11 - 0.11 * i) * 8.94 * spread, -0.08 * i])
    light(exit, end, color, smooth((t - 0.41 - i * 0.006) / 0.25), 0.51, 3.0, i, t)
  })
  const glow = smooth((t - 0.36) / 0.14), twinkle = 0.75 + 0.25 * Math.sin(ms / 90)
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
    const du = U[c] - exit[0], dv = V[r] - exit[1]
    // The exit point: a small hot spot with a faint four-point star.
    const k = glow * (Math.exp(-Math.hypot(du, dv) / 1.1) + 0.22 * twinkle * (Math.exp(-Math.abs(du) / 2.6 - (dv / 0.45) ** 2) + Math.exp(-Math.abs(dv) / 1.6 - (du / 0.45) ** 2)))
    const i = (r * COLS + c) * 3
    acc[i] += k * 235; acc[i + 1] += k * 205; acc[i + 2] += k * 183
  }
  // A few lit flecks leave the spectrum and drift on.
  for (let n = 0; n < 34; n++) {
    const u = hash(n, 73), lift = hash(n, 74), z = hash(n, 75)
    const p = cam.project([1.4 + 5.2 * u + t * 0.48, 0.45 - 0.7 * u + (lift * 1.9 - (n % 2) * 1.5) + t * 0.19, z - 0.5])
    const c = Math.floor((p[0] * COLS) / 128), r = Math.floor((p[1] * ROWS) / 42)
    if (c < 0 || c >= COLS || r < 0 || r >= ROWS) continue
    const k = 0.34 * smooth((t - 0.59 - u * 0.20) / 0.14) * (0.55 + 0.45 * hash(n, Math.floor(ms / 80))), i = (r * COLS + c) * 3
    const color = SPECTRUM[n % 7]
    acc[i] += k * color[0]; acc[i + 1] += k * color[1]; acc[i + 2] += k * color[2]
  }
  // The terminal cursor is pulled back to the light source before the beam crosses the glass.
  const cu = U[CURSOR_COL], cv = V[MID], pull = 1 - smooth(t / 0.24)
  if (pull > 0) {
    const h = smooth(t / 0.18), tl = smooth((t - 0.065) / 0.17)
    light([cu + (source[0] - cu) * tl, cv + (source[1] - cv) * tl], [cu + (source[0] - cu) * h, cv + (source[1] - cv) * h], [232 * pull, 222 * pull, 215 * pull], 2, 0.58)
  }
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
    const k = smooth(U[c] / 9) * smooth((127 - U[c]) / 4), i = (r * COLS + c) * 3 // soft left and right edges
    acc[i] *= k; acc[i + 1] *= k; acc[i + 2] *= k
  }
  return appear
}

export type Frame = { code: Uint8Array; level: Uint8Array; rgb: Uint8ClampedArray }
const out: Frame = { code: new Uint8Array(COLS * ROWS), level: new Uint8Array(COLS * ROWS), rgb: new Uint8ClampedArray(COLS * ROWS * 3) }
const SCRAMBLE = '#%&@$*+=x?<>'

/** The frame at `ms`: per cell a character code (0 = empty), its brightness level 1-16 and its colour.
 *  Every call reuses the same arrays. */
export function frame(ms: number): Frame {
  const { code, level, rgb } = out
  code.fill(0); level.fill(0)
  if (ms >= ART_START) {
    const t = clamp((ms - ART_START) / ART_MS), appear = scene(t, ms)
    const leave = smooth((ms - (FADE_AT - 140)) / (DURATION - 60 - (FADE_AT - 140))) // glyphs drop out before the fade ends
    for (let n = 0; n < code.length; n++) {
      const r = Math.min(255, acc[n * 3]), g = Math.min(255, acc[n * 3 + 1]), b = Math.min(255, acc[n * 3 + 2])
      const lum = (0.72 * (0.213 * r + 0.715 * g + 0.072 * b) + 0.28 * Math.max(r, g, b)) / 255
      if (lum <= 0.045 || hash(n, 91) < leave) continue
      let k = Math.max(1, Math.min(16, Math.floor(lum ** 0.77 * 16)))
      // While the glass is still appearing, some of its cells show a stray glyph, like text being decoded.
      if (appear < 1 && hash(n, Math.floor(ms / 45)) > appear + 0.35) k = 1 + Math.floor(hash(n, Math.floor(ms / 45), 3) * 9)
      // Coloured cells shimmer by one step now and then.
      else if (Math.max(r, g, b) - Math.min(r, g, b) > 70 && hash(n, Math.floor(ms / 70), 5) < 0.22) k = Math.max(1, Math.min(16, k + (hash(n, Math.floor(ms / 70), 6) < 0.5 ? -1 : 1)))
      code[n] = RAMP.charCodeAt(k); level[n] = k
      rgb[n * 3] = r; rgb[n * 3 + 1] = g; rgb[n * 3 + 2] = b
    }
  }
  // The word: each letter is typed behind the cursor, flickers through a few symbols, then settles.
  // When the film starts, the letters break up from the cursor's side while the cursor leaves.
  const put = (col: number, ch: number, k: number, dim: number) => {
    const n = MID * COLS + col
    code[n] = ch; level[n] = k
    rgb[n * 3] = IVORY[0] * dim; rgb[n * 3 + 1] = IVORY[1] * dim; rgb[n * 3 + 2] = IVORY[2] * dim
  }
  let typed = 0
  for (let i = 0; i < WORD.length; i++) {
    const since = ms - (TYPE_AT + i * TYPE_MS)
    if (since < 0) break
    typed++
    const gone = (ms - (ART_START + (WORD.length - 1 - i) * 28)) / 130
    if (gone >= 1) continue
    if (gone > 0) put(WORD_COL + i, RAMP.charCodeAt(1 + Math.floor((1 - gone) * 12 * (0.6 + 0.4 * hash(i, Math.floor(ms / 30))))), 6, 1 - gone)
    else if (since < SETTLE_MS) put(WORD_COL + i, SCRAMBLE.charCodeAt(Math.floor(hash(i, Math.floor(ms / 22)) * SCRAMBLE.length)), 9, 0.72)
    else put(WORD_COL + i, WORD.charCodeAt(i), 12, 1)
  }
  if (ms < ART_START + 60) put(WORD_COL + typed, 95, 8, 1) // the cursor, `_`
  return out
}

/** The frame at `ms` as text rows, for tests and for reading the picture in a terminal. */
export function frameText(ms: number): string[] {
  const { code } = frame(ms)
  return Array.from({ length: ROWS }, (_, r) => Array.from({ length: COLS }, (_, c) => (code[r * COLS + c] ? String.fromCharCode(code[r * COLS + c]) : ' ')).join(''))
}
