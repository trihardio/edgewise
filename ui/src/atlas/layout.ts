// Brain Atlas layout: where each node sits in 3D. Pure and deterministic (a hash of the node id, no randomness),
// so a node keeps its place between visits and the tests can pin it.
// Axes are anatomical: x anterior (+) / posterior (−), y left (+) / right (−), z superior (+) / inferior (−).
import type { Atlas } from '../api'

export type V3 = [number, number, number]

/** Region centres, roughly where each lobe sits in a left lateral view of a brain. */
export const CENTRES: Record<string, V3> = {
  frontal: [0.95, 0.05, 0.35],
  parietal: [-0.15, 0.05, 0.8],
  temporal: [0.25, 0.95, -0.35],
  occipital: [-1.1, 0.05, 0.15],
  cerebellum: [-0.8, 0.05, -0.8],
  stem: [-0.15, 0.05, -1.1],
}
/** Colour slot each region wears (atlas.css --atlas-N). Five hues from the dataviz dark steps plus grey for the brain
 *  stem, which only routes (the reference's stem is grey too). No six hues pass every pair (validator, 2026-11-25), so
 *  the three weak pairs (orange–yellow, orange–magenta, magenta–aqua) sit on clusters far apart and on legend rows
 *  that do not touch; every neighbouring pair, in space and in the legend, passes CVD ≥ 8 and normal vision ≥ 15. */
export const SLOT: Record<string, number> = { frontal: 2, parietal: 1, temporal: 3, occipital: 4, cerebellum: 5, stem: 6 }

/** The outline the dust sketches: an ellipsoid around all six regions. */
export const HULL = { c: [-0.08, 0.3, -0.12] as V3, r: [1.75, 1.3, 1.45] as V3 }

/** FNV-1a, 32 bit, then murmur3's finaliser → [0, 1). Without the finaliser, ids that differ only in their last
 *  character (D-001 … D-009) land on nearly equal values and line up instead of scattering. `salt` gives independent
 *  streams for the same id. */
export function hash01(s: string, salt = 0): number {
  let h = 0x811c9dc5 ^ Math.imul(salt + 1, 0x9e3779b1)
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) }
  h ^= h >>> 16; h = Math.imul(h, 0x85ebca6b); h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35); h ^= h >>> 16
  return (h >>> 0) / 4294967296
}

/** Ball radius of a region: volume grows with its node count. */
export const regionRadius = (n: number) => Math.min(0.8, Math.max(0.14, 0.11 * Math.cbrt(Math.max(n, 1))))

/** A uniform direction on the unit sphere from the id. */
function direction(id: string): V3 {
  const u = hash01(id, 1) * 2 - 1, t = hash01(id, 2) * Math.PI * 2, s = Math.sqrt(1 - u * u)
  return [s * Math.cos(t), s * Math.sin(t), u]
}

/** Positions for every node. Inside its region's ball, the most linked nodes sit nearest the centre and the rest fill
 *  outward at even volume (radius ∝ cube root of rank), so hubs read as the core of each cluster. */
export function layout(atlas: Pick<Atlas, 'nodes' | 'regions'>): V3[] {
  const out: V3[] = new Array(atlas.nodes.length)
  const byRegion = new Map<string, number[]>()
  atlas.nodes.forEach((n, i) => { const l = byRegion.get(n.region) ?? []; l.push(i); byRegion.set(n.region, l) })
  for (const [region, idx] of byRegion) {
    const c = CENTRES[region] ?? [0, 0, 0], r = regionRadius(idx.length)
    idx.sort((a, b) => atlas.nodes[b].links - atlas.nodes[a].links || (atlas.nodes[a].id < atlas.nodes[b].id ? -1 : 1))
    idx.forEach((i, rank) => {
      const id = atlas.nodes[i].id
      const rad = r * Math.cbrt((rank + 0.5) / idx.length) * (0.9 + 0.1 * hash01(id, 3))
      const d = direction(id)
      out[i] = [c[0] + d[0] * rad, c[1] + d[1] * rad * 0.85, c[2] + d[2] * rad]
    })
  }
  return out
}

/** Points near the hull surface, the faint outline of the brain. */
export function dust(n: number): V3[] {
  const pts: V3[] = []
  for (let i = 0; i < n; i++) {
    const d = direction(`dust-${i}`), k = 0.9 + 0.14 * hash01(`dust-${i}`, 4)
    pts.push([HULL.c[0] + d[0] * HULL.r[0] * k, HULL.c[1] + d[1] * HULL.r[1] * k, HULL.c[2] + d[2] * HULL.r[2] * k])
  }
  return pts
}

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
