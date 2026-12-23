// Brain Atlas layout: where each node sits in 3D. Pure and deterministic (a hash of the node id, no randomness),
// so a node keeps its place between visits and the tests can pin it.
// Axes are anatomical: x anterior (+) / posterior (−), y left (+) / right (−), z superior (+) / inferior (−).
import type { Atlas } from '../api'

export type V3 = [number, number, number]

// ── the shape ────────────────────────────────────────────────────────────────

/** A point of the unit ball pushed into the cerebrum: longer than high, flat below, with the temporal lobes hanging lower and a
 *  cleft between the halves along the top. */
export function cerebrum(q: V3): V3 {
  const r = Math.hypot(q[0], q[1], q[2])
  if (r < 1e-6) return [0, 0, 0.04]
  const x = q[0] / r, y = q[1] / r, z = q[2] / r, up = Math.max(0, Math.min(1, z * 3))
  const lobe = Math.exp(-(((x - 0.22) / 0.42) ** 2) - ((z + 0.62) / 0.34) ** 2) * Math.min(1, Math.abs(y) * 2.2)
  const cleft = 0.16 * Math.max(0, Math.min(1, z * 2.5)) * Math.exp(-((y / 0.08) ** 2))
  return [r * 1.54 * x * (1 - 0.07 * x * up * up * (3 - 2 * up)), r * 1.13 * y * (1 + 0.1 * lobe), r * (z * (z > 0 ? 1.18 : 0.68) - 0.3 * lobe - cleft) + 0.04]
}
const egg = (c: V3, r: V3) => (q: V3): V3 => [c[0] + q[0] * r[0], c[1] + q[1] * r[1], c[2] + q[2] * r[2]]
export const cerebellum = egg([-0.94, 0, -0.8], [0.66, 0.78, 0.4])
const stem = egg([-0.36, 0, -1.02], [0.2, 0.2, 0.5])

/** The six regions: a middle in the unit ball of the part each belongs to. The four lobes share the cerebrum, and each owns the points
 *  nearest its middle; `pull` widens the parietal lobe, which holds the most. Because the shape is fixed, a region that gains notes
 *  gets denser instead of growing over its neighbours and off the screen. */
const LOBES: Record<string, { at: V3; pull: number; shape: (q: V3) => V3; shared: boolean }> = {
  frontal: { at: [0.6, 0, 0.14], pull: 0, shape: cerebrum, shared: true },
  parietal: { at: [-0.16, 0, 0.5], pull: 0.1, shape: cerebrum, shared: true },
  temporal: { at: [0.1, 0.56, -0.5], pull: 0, shape: cerebrum, shared: true },
  occipital: { at: [-0.74, 0, 0.02], pull: 0, shape: cerebrum, shared: true },
  cerebellum: { at: [0, 0, 0], pull: 0, shape: cerebellum, shared: false },
  stem: { at: [0, 0, 0], pull: 0, shape: stem, shared: false },
}
const SHARED = Object.keys(LOBES).filter((k) => LOBES[k].shared)

/** Region centres in model space, roughly where each lobe sits in a left lateral view of a brain. */
export const CENTRES: Record<string, V3> = Object.fromEntries(Object.entries(LOBES).map(([k, l]) => [k, l.shape(l.at)]))

/** The two lobes that share a point of the cerebrum's unit ball, nearest first, and how much of the second shows (0 to 0.5). */
export function lobesAt(q: V3): { a: string; b: string; mix: number } {
  const d = SHARED.map((k) => {
    // the right temporal lobe mirrors the left, so the far side is coloured like a brain and not like the frontal lobe
    const c = LOBES[k].at, y = k === 'temporal' ? Math.abs(q[1]) - c[1] : q[1] - c[1]
    return { k, d: (q[0] - c[0]) ** 2 + y * y + (q[2] - c[2]) ** 2 - LOBES[k].pull }
  }).sort((m, n) => m.d - n.d)
  return { a: d[0].k, b: d[1].k, mix: 0.5 * Math.max(0, 1 - (d[1].d - d[0].d) / 0.16) }
}

/** Colour slot each region wears (atlas.css --atlas-N): the app's own inks since 2026-12-24, plus grey for the brain stem, which
 *  only routes (the reference's stem is grey too). Regions that touch differ by at least 11 (OKLab × 100) in normal vision and 9
 *  for red-green colour blindness, and every region also carries its name, so colour is never the only key. */
export const SLOT: Record<string, number> = { frontal: 2, parietal: 1, temporal: 3, occipital: 4, cerebellum: 5, stem: 6 }

/** FNV-1a, 32 bit, then murmur3's finaliser → [0, 1). Without the finaliser, ids that differ only in their last
 *  character (D-001 … D-009) land on nearly equal values and line up instead of scattering. `salt` gives independent
 *  streams for the same id. */
export function hash01(s: string, salt = 0): number {
  let h = 0x811c9dc5 ^ Math.imul(salt + 1, 0x9e3779b1)
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) }
  h ^= h >>> 16; h = Math.imul(h, 0x85ebca6b); h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35); h ^= h >>> 16
  return (h >>> 0) / 4294967296
}

/** A uniform direction on the unit sphere from the id. */
function direction(id: string): V3 {
  const u = hash01(id, 1) * 2 - 1, t = hash01(id, 2) * Math.PI * 2, s = Math.sqrt(1 - u * u)
  return [s * Math.cos(t), s * Math.sin(t), u]
}

/** How far one can go from a lobe's middle along `d` before leaving the ball or entering another lobe. */
function reach(region: string, d: V3): number {
  const l = LOBES[region]
  if (!l.shared) return 1
  let lo = 0, hi = 2
  for (let n = 0; n < 14; n++) {
    const m = (lo + hi) / 2, q: V3 = [l.at[0] + d[0] * m, l.at[1] + d[1] * m, l.at[2] + d[2] * m]
    // the mirrored temporal lobe holds no points: only the left one, facing the viewer, does
    if (Math.hypot(...q) < 0.97 && lobesAt(q).a === region) lo = m; else hi = m
  }
  return lo
}

/** Positions for every node. Inside its lobe the most linked node sits at the centre and the rest fill outward at even volume (distance
 *  ∝ cube root of rank), so hubs read as the core of each cluster. The outer 7% stays empty: a valley between lobes. */
export function layout(atlas: Pick<Atlas, 'nodes' | 'regions'>): V3[] {
  const out: V3[] = new Array(atlas.nodes.length)
  const byRegion = new Map<string, number[]>()
  atlas.nodes.forEach((n, i) => { const l = byRegion.get(n.region) ?? []; l.push(i); byRegion.set(n.region, l) })
  for (const [key, idx] of byRegion) {
    const region = key in LOBES ? key : 'stem', l = LOBES[region]
    idx.sort((a, b) => atlas.nodes[b].links - atlas.nodes[a].links || (atlas.nodes[a].id < atlas.nodes[b].id ? -1 : 1))
    idx.forEach((i, rank) => {
      const id = atlas.nodes[i].id, d = direction(id)
      const rad = 0.93 * reach(region, d) * Math.cbrt(rank / idx.length) * (0.88 + 0.12 * hash01(id, 3))
      out[i] = l.shape([l.at[0] + d[0] * rad, l.at[1] + d[1] * rad, l.at[2] + d[2] * rad])
    })
  }
  return out
}

// ── the glass: the brain's surface as a skin, its folds as lines, and sparks along them ──────────────────────────

export interface Skin { p: V3; n: V3; a: string; b: string; mix: number }

/** Zero along the grooves of the surface: level lines of a rolling height, so they wind side by side and never cross. */
const fold = ([x, y, z]: V3) => Math.sin(
  5 * x + 3.3 * Math.sin(6.2 * x + 3.1 * z + 0.4) + 3.1 * Math.sin(6.8 * z - 4.2 * x + 1.3 + 2 * y) + 2.7 * Math.sin(7.4 * x + 5.2 * y + 0.9) + 2.3 * Math.sin(9.1 * z + 5.3 * x + 2.2))

/** The unit sphere around the viewer's axis: `a` from the near pole (0) to the far one (1), `b` once around. */
const ball = (a: number, b: number): V3 => { const s = Math.sin(a * Math.PI), t = b * Math.PI * 2; return [s * Math.cos(t), Math.cos(a * Math.PI), s * Math.sin(t)] }

/** A surface point with its outward direction, from two short steps along the sphere. */
function skin(shape: (q: V3) => V3, q: V3, region?: string): Skin {
  const t: V3 = Math.abs(q[1]) < 0.9 ? [q[2], 0, -q[0]] : [0, q[2], -q[1]], e = 0.012
  const u: V3 = [q[1] * t[2] - q[2] * t[1], q[2] * t[0] - q[0] * t[2], q[0] * t[1] - q[1] * t[0]]
  const step = (d: V3): V3 => { const v: V3 = [q[0] + d[0] * e, q[1] + d[1] * e, q[2] + d[2] * e], r = Math.hypot(...v); return shape([v[0] / r, v[1] / r, v[2] / r]) }
  const p = shape(q), m = step(t), k = step(u), f = [m[0] - p[0], m[1] - p[1], m[2] - p[2]], g = [k[0] - p[0], k[1] - p[1], k[2] - p[2]]
  let n: V3 = [f[1] * g[2] - f[2] * g[1], f[2] * g[0] - f[0] * g[2], f[0] * g[1] - f[1] * g[0]]
  const r = Math.hypot(...n) || 1, sign = n[0] * q[0] + n[1] * q[1] + n[2] * q[2] < 0 ? -1 : 1
  n = [n[0] / r * sign, n[1] / r * sign, n[2] / r * sign]
  return region ? { p, n, a: region, b: region, mix: 0 } : { p, n, ...lobesAt(q) }
}

/** The folds as short lines (marching squares over the sphere), then the cerebellum's fine level stripes and the stem's fibres. */
export function folds(): [Skin, Skin][] {
  const A = 100, B = 210, out: [Skin, Skin][] = []
  const v = Array.from({ length: A + 1 }, (_, a) => Array.from({ length: B + 1 }, (_, b) => fold(ball(a / A, b / B))))
  for (let a = 1; a < A - 1; a++) for (let b = 0; b < B; b++) {
    const c = [[a, b], [a + 1, b], [a + 1, b + 1], [a, b + 1]], cut: Skin[] = []
    c.forEach(([m, n], k) => {
      const [q, r] = c[(k + 1) % 4], from = v[m][n], to = v[q][r]
      if (from * to < 0) { const e = from / (from - to); cut.push(skin(cerebrum, ball((m + (q - m) * e) / A, (n + (r - n) * e) / B))) }
    })
    for (let k = 0; k + 1 < cut.length; k += 2) out.push([cut[k], cut[k + 1]])
  }
  const curve = (n: number, f: (u: number) => Skin) => { let last = f(0); for (let k = 1; k <= n; k++) { const next = f(k / n); out.push([last, next]); last = next } }
  for (let k = 0; k < 15; k++) {
    const z = (k + 0.5) / 7.5 - 1
    curve(56, (u) => { const w = z + 0.05 * Math.sin(u * 25.13 + k), r = Math.sqrt(Math.max(0, 1 - w * w)), t = u * Math.PI * 2; return skin(cerebellum, [r * Math.cos(t), r * Math.sin(t), w], 'cerebellum') })
  }
  for (let k = 0; k < 18; k++) {
    const t = (k / 18) * Math.PI * 2, n: V3 = [Math.cos(t), Math.sin(t), 0]
    curve(12, (u) => { const r = 0.27 - 0.13 * u + 0.05 * Math.exp(-(((u - 0.3) / 0.16) ** 2)); return { p: [-0.22 - 0.3 * u * u + n[0] * r, n[1] * r, -0.42 - 1.14 * u], n, a: 'stem', b: 'stem', mix: 0 } })
  }
  return out
}

/** The surface as triangles, three points each, for the soft glow of its edge. */
export function membrane(): Skin[] {
  const A = 40, B = 72, out: Skin[] = []
  for (const [shape, region] of [[cerebrum, undefined], [cerebellum, 'cerebellum']] as const) {
    const grid = Array.from({ length: A + 1 }, (_, a) => Array.from({ length: B + 1 }, (_, b) => skin(shape, ball(a / A, b / B), region)))
    for (let a = 0; a < A; a++) for (let b = 0; b < B; b++) out.push(grid[a][b], grid[a + 1][b], grid[a + 1][b + 1], grid[a][b], grid[a + 1][b + 1], grid[a][b + 1])
  }
  return out
}

/** Sparks that lie along the folds, brighter and dimmer, the faint outline of the brain. */
export function dust(n: number, lines = folds()): Skin[] {
  return Array.from({ length: n }, (_, i) => {
    const [a, b] = lines[Math.floor(hash01(`dust-${i}`, 1) * lines.length)], u = hash01(`dust-${i}`, 2)
    return { ...a, p: [0, 1, 2].map((k) => a.p[k] + (b.p[k] - a.p[k]) * u) as V3 }
  })
}

/** The two middle points of the curve that a link follows. Links between the same two regions bend through the same place, so they
 *  gather into tracts, as the fibres of a brain do; both ends stay exactly on their points. */
export function tract(p: V3, q: V3, a: string, b: string, seed: number): [V3, V3] {
  const ca = CENTRES[a] ?? CENTRES.stem, cb = CENTRES[b] ?? CENTRES.stem, core: V3 = [-0.2, 0.1, -0.12]
  const pull = a === b ? 0.5 : 0.82, one: V3 = [0, 0, 0], two: V3 = [0, 0, 0]
  for (let k = 0; k < 3; k++) {
    const loose = (((seed * (k + 1) * 7.31) % 1) - 0.5) * 0.16
    const ga = a === b ? ca[k] : (ca[k] * 0.7 + cb[k] * 0.3) * 0.68 + core[k] * 0.32
    const gb = a === b ? ca[k] : (cb[k] * 0.7 + ca[k] * 0.3) * 0.68 + core[k] * 0.32
    one[k] = p[k] + (ga + loose - p[k]) * pull; two[k] = q[k] + (gb + loose - q[k]) * pull
  }
  return [one, two]
}

// ── the camera ───────────────────────────────────────────────────────────────

export interface Cam { yaw: number; pitch: number; zoom: number }
export const HOME: Cam = { yaw: -0.35, pitch: 0.18, zoom: 1 }
const D = 5 // camera distance in model units: enough perspective to read depth, not enough to distort clusters

/** Model point → screen x, y, depth (larger is nearer) and perspective scale. The camera looks at the left side of
 *  the brain (+y towards the viewer), anterior to the screen's left as in the reference atlas. */
export function project(p: V3, cam: Cam, cx: number, cy: number, S: number): [number, number, number, number] {
  const sy = Math.sin(cam.yaw), cyw = Math.cos(cam.yaw), sp = Math.sin(cam.pitch), cp = Math.cos(cam.pitch)
  const x1 = p[0] * cyw - p[1] * sy, y1 = p[0] * sy + p[1] * cyw // yaw about the superior axis
  const y2 = y1 * cp - p[2] * sp, z2 = y1 * sp + p[2] * cp // pitch about the screen's horizontal axis
  const k = D / (D - y2)
  return [cx - S * x1 * k, cy - S * z2 * k, y2, k]
}
