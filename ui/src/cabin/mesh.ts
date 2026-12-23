// Low-polygon models with small painted textures, in the manner of a PlayStation 1 game (Rassam, 2026-12-24, after Megabonk).
// The maths and the kit the people, their tools and the cabin are built with. Units: feet at y 0, a person about 2.4 tall.
export type Mat = number[]
type V3 = number[]
export const I: Mat = [1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]
export const mul = (a: Mat, b: Mat): Mat => { const o = Array(16).fill(0); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; return o }
export const T = (x: number, y: number, z: number): Mat => [1,0,0,0, 0,1,0,0, 0,0,1,0, x,y,z,1]
export const X = (a: number): Mat => { const c = Math.cos(a), s = Math.sin(a); return [1,0,0,0, 0,c,s,0, 0,-s,c,0, 0,0,0,1] }
export const Y = (a: number): Mat => { const c = Math.cos(a), s = Math.sin(a); return [c,0,-s,0, 0,1,0,0, s,0,c,0, 0,0,0,1] }
export const Z = (a: number): Mat => { const c = Math.cos(a), s = Math.sin(a); return [c,s,0,0, -s,c,0,0, 0,0,1,0, 0,0,0,1] }
export const G = (k: number): Mat => [k,0,0,0, 0,k,0,0, 0,0,k,0, 0,0,0,1]
export const all = (...m: Mat[]) => m.reduce(mul, I)
export const app = (m: Mat, p: V3, w = 1) => [0, 1, 2].map((r) => m[r] * p[0] + m[4 + r] * p[1] + m[8 + r] * p[2] + m[12 + r] * w)
export const sub = (a: V3, b: V3) => a.map((v, i) => v - b[i]), len = (a: V3) => Math.hypot(...a), cross = (a: V3, b: V3) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
export const hex = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255)
export const shade = (h: string, k: number) => '#' + hex(h).map((v) => Math.round(Math.max(0, Math.min(1, v * k)) * 255).toString(16).padStart(2, '0')).join('')
/** How a surface is painted (studio.ts). SNOW, SCREEN and FIRE move. */
export const CLOTH = 1, METAL = 2, SKIN = 3, WOOD = 4, GLOW = 5, FACE = 6, HAIR = 7, STONE = 8, SNOW = 9, SCREEN = 10, FIRE = 11
export const STRIDE = 20 // numbers to a corner

export class Kit {
  v: number[] = []
  bone = 0 // which joint what comes next hangs on (moves.ts)
  private m: Mat = I
  private part = 0
  private face = 0; // the semicolon stays: "0 in (…" is an expression
  in(m: Mat, f: () => void) { const was = this.m; this.m = mul(was, m); f(); this.m = was; return this }
  quad(p: V3[], mid: V3, col: V3, kind: number) { // p: 3 or 4 corners, local
    const a = sub(p[1], p[0]), b = sub(p[p.length - 1], p[0]); let n = cross(a, b); const l = len(n) || 1; n = n.map((v) => v / l)
    const c = p.reduce((s, q) => s.map((v, i) => v + q[i] / p.length), [0, 0, 0]); if (n[0]*(c[0]-mid[0]) + n[1]*(c[1]-mid[1]) + n[2]*(c[2]-mid[2]) < 0) n = n.map((v) => -v)
    const w = Math.max(len(a), p[3] ? len(sub(p[2], p[3])) : 0), h = Math.max(len(b), p[3] ? len(sub(p[2], p[1])) : 0), uv = p.length === 4 ? [[0, 0], [w, 0], [w, h], [0, h]] : [[0, 0], [w, 0], [0, h]]
    this.face++; const N = app(this.m, n, 0)
    for (const i of p.length === 4 ? [0, 1, 2, 0, 2, 3] : [0, 1, 2]) this.v.push(...app(this.m, p[i]), ...N, ...uv[i], w, h, ...p[i], ...col, kind, this.part, this.face % 97, this.bone)
  }
  /** One flat panel facing front, w by h, its middle here. */
  pane(w: number, h: number, color: string, kind = CLOTH) { this.part++; this.quad([[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]], [0, 0, -1], hex(color), kind); return this }
  /** A tube through rings [y, rx, rz, x, z] with `n` flat sides, one of them facing front. */
  loft(rings: number[][], n: number, color: string, kind = CLOTH, cap = true) {
    this.part++; const col = hex(color), ring = ([y, rx, rz = rx, ox = 0, oz = 0]: number[]): V3[] => Array.from({ length: n }, (_, i) => { const a = ((i + 0.5) / n) * Math.PI * 2, k = n === 4 ? Math.SQRT2 : 1; return [ox + Math.sin(a) * rx * k, y, oz + Math.cos(a) * rz * k] })
    const R = rings.map(ring)
    for (let j = 0; j + 1 < R.length; j++) { const mid = [((rings[j][3] ?? 0) + (rings[j + 1][3] ?? 0)) / 2, (rings[j][0] + rings[j + 1][0]) / 2, ((rings[j][4] ?? 0) + (rings[j + 1][4] ?? 0)) / 2]; for (let i = 0; i < n; i++) { const k = (i + 1) % n; this.quad([R[j][i], R[j][k], R[j + 1][k], R[j + 1][i]], mid, col, kind) } }
    if (cap) for (const [r, s] of [[R[0], rings[0]], [R[R.length - 1], rings[rings.length - 1]]] as [V3[], number[]][]) { const y0 = rings[0][0], y1 = rings[rings.length - 1][0], mid = [0, (y0 + y1) / 2, 0]; if (n === 4) this.quad(r, mid, col, kind); else { const c = [s[3] ?? 0, s[0], s[4] ?? 0]; for (let i = 0; i < n; i++) this.quad([r[i], r[(i + 1) % n], c], mid, col, kind) } }
    return this
  }
  box(w: number, h: number, d: number, color: string, kind = CLOTH, top = 1, topd = top) { return this.loft([[-h / 2, w / 2, d / 2], [h / 2, (w / 2) * top, (d / 2) * topd]], 4, color, kind) }
  ball(r: number, color: string, kind = CLOTH, n = 6, sy = 1) { return this.loft([[-r * sy, r * 0.42], [-r * 0.5 * sy, r * 0.9], [r * 0.25 * sy, r], [r * 0.8 * sy, r * 0.62], [r * sy, r * 0.18]], n, color, kind) }
  /** A ring facing front. */
  hoop(r: number, t: number, color: string, kind = METAL, n = 8, from = 0, to = 1) { for (let i = 0; i < n; i++) { const a = (from + (to - from) * ((i + 0.5) / n)) * Math.PI * 2, L = 2 * r * Math.tan((Math.PI * (to - from)) / n) + t * 0.5; this.in(all(Z(-a), T(0, r, 0)), () => this.box(L, t, t, color, kind)) } return this }
}
